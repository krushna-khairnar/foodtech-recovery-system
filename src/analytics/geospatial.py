import folium
from folium import plugins
import pandas as pd
import numpy as np

# Bangalore coordinates for different areas
BANGALORE_COORDS = {
    'Koramangala': [12.9352, 77.6245],
    'Indiranagar': [12.9784, 77.6408],
    'Whitefield': [12.9698, 77.7499],
    'Electronic City': [12.8456, 77.6603],
    'Marathahalli': [12.9591, 77.7011],
    'HSR Layout': [12.9116, 77.6473],
    'BTM Layout': [12.9165, 77.6101],
    'Jayanagar': [12.9250, 77.5838],
    'Malleshwaram': [13.0035, 77.5727],
    'Rajajinagar': [12.9917, 77.5526],
    'Yelahanka': [13.1007, 77.5963],
    'Hebbal': [13.0358, 77.5970]
}

class GeospatialAnalyzer:
    def __init__(self):
        self.bangalore_center = [12.9716, 77.5946]
    
    def create_sla_heatmap(self, deliveries_df):
        """Create heatmap showing SLA compliance by zone"""
        
        # Calculate SLA by zone
        zone_stats = deliveries_df.groupby('zone').agg({
            'sla_met': lambda x: (x.sum() / len(x) * 100),
            'delivery_id': 'count',
            'delivery_duration_mins': 'mean'
        }).reset_index()
        
        zone_stats.columns = ['zone', 'sla_compliance', 'delivery_count', 'avg_time']
        
        # Create map
        m = folium.Map(
            location=self.bangalore_center,
            zoom_start=11,
            tiles='OpenStreetMap'
        )
        
        # Add markers for each zone
        for idx, row in zone_stats.iterrows():
            zone = row['zone']
            if zone in BANGALORE_COORDS:
                coords = BANGALORE_COORDS[zone]
                sla = row['sla_compliance']
                
                # Color based on SLA compliance
                if sla >= 85:
                    color = 'green'
                    icon = 'ok-sign'
                elif sla >= 70:
                    color = 'orange'
                    icon = 'warning-sign'
                else:
                    color = 'red'
                    icon = 'remove-sign'
                
                # Create popup content
                popup_html = f"""
                <div style="font-family: Arial; font-size: 12px;">
                    <h4 style="margin: 0; color: #2c3e50;">{zone}</h4>
                    <hr style="margin: 5px 0;">
                    <b>SLA Compliance:</b> {sla:.1f}%<br/>
                    <b>Total Deliveries:</b> {row['delivery_count']:,.0f}<br/>
                    <b>Avg Delivery Time:</b> {row['avg_time']:.0f} min<br/>
                    <hr style="margin: 5px 0;">
                    <b>Status:</b> <span style="color: {color};">{"✓ Good" if sla >= 85 else "⚠ Needs Attention" if sla >= 70 else "✗ Critical"}</span>
                </div>
                """
                
                folium.Marker(
                    location=coords,
                    popup=folium.Popup(popup_html, max_width=250),
                    tooltip=f"{zone}: {sla:.1f}% SLA",
                    icon=folium.Icon(color=color, icon=icon, prefix='glyphicon')
                ).add_to(m)
                
                # Add circle to show intensity
                folium.Circle(
                    location=coords,
                    radius=sla * 50,  # Radius based on SLA
                    color=color,
                    fill=True,
                    fillColor=color,
                    fillOpacity=0.2,
                    popup=f"{zone}: {sla:.1f}%"
                ).add_to(m)
        
        # Add legend
        legend_html = '''
        <div style="position: fixed; 
                    bottom: 50px; right: 50px; width: 180px; height: 120px; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:14px; padding: 10px">
        <h4 style="margin: 0 0 10px 0;">SLA Compliance</h4>
        <p style="margin: 5px 0;"><span style="color: green;">●</span> ≥ 85% - Good</p>
        <p style="margin: 5px 0;"><span style="color: orange;">●</span> 70-84% - Warning</p>
        <p style="margin: 5px 0;"><span style="color: red;">●</span> < 70% - Critical</p>
        </div>
        '''
        m.get_root().html.add_child(folium.Element(legend_html))
        
        return m
    
    def create_order_density_heatmap(self, orders_df, restaurants_df):
        """Create heatmap showing order density"""
        
        # Merge orders with restaurant locations
        orders_with_location = orders_df.merge(
            restaurants_df[['restaurant_id', 'area']], 
            on='restaurant_id', 
            how='left'
        )
        
        # Count orders by area
        area_orders = orders_with_location['area'].value_counts().reset_index()
        area_orders.columns = ['area', 'order_count']
        
        # Create map
        m = folium.Map(
            location=self.bangalore_center,
            zoom_start=11,
            tiles='OpenStreetMap'
        )
        
        # Prepare heat data
        heat_data = []
        max_orders = area_orders['order_count'].max()
        
        for idx, row in area_orders.iterrows():
            area = row['area']
            if area in BANGALORE_COORDS:
                coords = BANGALORE_COORDS[area]
                # Normalize intensity (0-1)
                intensity = row['order_count'] / max_orders
                heat_data.append([coords[0], coords[1], intensity])
                
                # Add marker
                folium.CircleMarker(
                    location=coords,
                    radius=10 + (intensity * 20),
                    popup=f"{area}: {row['order_count']:,} orders",
                    color='red',
                    fill=True,
                    fillColor='red',
                    fillOpacity=0.6
                ).add_to(m)
        
        # Add heatmap layer
        if heat_data:
            plugins.HeatMap(heat_data, min_opacity=0.3, radius=25, blur=35).add_to(m)
        
        return m
    
    def create_restaurant_distribution_map(self, restaurants_df):
        """Create map showing restaurant distribution"""
        
        # Group restaurants by area
        area_counts = restaurants_df['area'].value_counts().reset_index()
        area_counts.columns = ['area', 'count']
        
        # Create map
        m = folium.Map(
            location=self.bangalore_center,
            zoom_start=11,
            tiles='CartoDB positron'
        )
        
        # Add markers
        for idx, row in area_counts.iterrows():
            area = row['area']
            if area in BANGALORE_COORDS:
                coords = BANGALORE_COORDS[area]
                count = row['count']
                
                # Get restaurants in this area
                area_restaurants = restaurants_df[restaurants_df['area'] == area]
                avg_rating = area_restaurants['avg_rating'].mean()
                
                popup_html = f"""
                <div style="font-family: Arial; font-size: 12px;">
                    <h4 style="margin: 0; color: #2c3e50;">{area}</h4>
                    <hr style="margin: 5px 0;">
                    <b>Total Restaurants:</b> {count}<br/>
                    <b>Avg Rating:</b> {avg_rating:.2f} ⭐<br/>
                    <b>Top Cuisines:</b> {', '.join(area_restaurants['cuisine_type'].value_counts().head(3).index.tolist())}
                </div>
                """
                
                folium.Marker(
                    location=coords,
                    popup=folium.Popup(popup_html, max_width=250),
                    tooltip=f"{area}: {count} restaurants",
                    icon=folium.Icon(color='blue', icon='cutlery', prefix='glyphicon')
                ).add_to(m)
        
        return m