import streamlit as st
import pandas as pd
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from streamlit_folium import folium_static
from src.analytics.geospatial import GeospatialAnalyzer

st.set_page_config(page_title="Geospatial Analytics", page_icon="🗺️", layout="wide")

st.title("🗺️ Geospatial Analytics")
st.markdown("### Interactive Maps for Location-Based Insights")

try:
    # Load data
    deliveries_df = pd.read_csv('data/raw/deliveries.csv')
    orders_df = pd.read_csv('data/raw/orders.csv')
    restaurants_df = pd.read_csv('data/raw/restaurants.csv')
    
    st.markdown("---")
    
    # Initialize geospatial analyzer
    geo_analyzer = GeospatialAnalyzer()
    
    # Map type selector
    map_type = st.selectbox(
        "Select Map Type",
        ["SLA Compliance Heatmap", "Order Density Map", "Restaurant Distribution Map"]
    )
    
    st.markdown("---")
    
    if map_type == "SLA Compliance Heatmap":
        st.subheader("🚚 SLA Compliance by Zone")
        st.markdown("""
        This map shows delivery performance across Bangalore zones:
        - 🟢 **Green**: SLA ≥ 85% (Good performance)
        - 🟠 **Orange**: SLA 70-84% (Needs attention)
        - 🔴 **Red**: SLA < 70% (Critical - immediate action required)
        
        **Circle size** represents SLA compliance rate. Click markers for detailed statistics.
        """)
        
        # Show zone statistics table
        with st.expander("📊 View Zone Statistics Table"):
            zone_stats = deliveries_df.groupby('zone').agg({
                'sla_met': lambda x: (x.sum() / len(x) * 100),
                'delivery_id': 'count',
                'delivery_duration_mins': 'mean',
                'delivery_rating': 'mean'
            }).reset_index()
            
            zone_stats.columns = ['Zone', 'SLA Compliance %', 'Total Deliveries', 'Avg Time (min)', 'Avg Rating']
            zone_stats = zone_stats.sort_values('SLA Compliance %', ascending=False)
            
            # Style the dataframe
            def color_sla(val):
                """Color-code SLA % values with high-contrast shades."""
                if val >= 85:
                    return 'background-color: #28a745; color: white;'   # Dark green
                elif val >= 70:
                    return 'background-color: #ffc107; color: black;'   # Amber/yellow
                else:
                    return 'background-color: #dc3545; color: white;'   # Dark red

            styled_df = zone_stats.style.applymap(color_sla, subset=['SLA Compliance %'])
            st.markdown(styled_df.to_html(escape=False, index=False), unsafe_allow_html=True)


        
        # Generate map
        with st.spinner("Generating SLA compliance map..."):
            sla_map = geo_analyzer.create_sla_heatmap(deliveries_df)
            folium_static(sla_map, width=1200, height=600)
        
        # Key insights
        st.markdown("---")
        st.subheader("🔍 Key Insights")
        
        zone_stats = deliveries_df.groupby('zone').agg({
            'sla_met': lambda x: (x.sum() / len(x) * 100)
        }).reset_index()
        zone_stats.columns = ['zone', 'sla_compliance']
        
        worst_zone = zone_stats.loc[zone_stats['sla_compliance'].idxmin()]
        best_zone = zone_stats.loc[zone_stats['sla_compliance'].idxmax()]
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.error(f"""
            **🚨 Critical Zone**  
            {worst_zone['zone']}  
            SLA: {worst_zone['sla_compliance']:.1f}%  
            **Action:** Immediate optimization needed
            """)
        
        with col2:
            st.success(f"""
            **✅ Best Performing Zone**  
            {best_zone['zone']}  
            SLA: {best_zone['sla_compliance']:.1f}%  
            **Action:** Replicate best practices
            """)
        
        with col3:
            critical_zones = len(zone_stats[zone_stats['sla_compliance'] < 70])
            st.warning(f"""
            **⚠️ Zones Needing Attention**  
            {critical_zones} zones below 70%  
            **Action:** Deploy additional resources
            """)
    
    elif map_type == "Order Density Map":
        st.subheader("📦 Order Density Heatmap")
        st.markdown("""
        This map visualizes order concentration across Bangalore:
        - **Red intensity** shows high-demand areas
        - **Circle size** represents order volume
        - Helps identify expansion opportunities and resource allocation
        """)
        
        # Show area statistics
        with st.expander("📊 View Area Order Statistics"):
            orders_with_area = orders_df.merge(
                restaurants_df[['restaurant_id', 'area']], 
                on='restaurant_id', 
                how='left'
            )
            
            area_stats = orders_with_area.groupby('area').agg({
                'order_id': 'count',
                'order_value': 'sum'
            }).reset_index()
            area_stats.columns = ['Area', 'Total Orders', 'Total Revenue (₹)']
            area_stats = area_stats.sort_values('Total Orders', ascending=False)
            area_stats['Total Revenue (₹)'] = area_stats['Total Revenue (₹)'].apply(lambda x: f"₹{x:,.0f}")
            
            st.dataframe(area_stats, use_container_width=True)
        
        # Generate map
        with st.spinner("Generating order density map..."):
            density_map = geo_analyzer.create_order_density_heatmap(orders_df, restaurants_df)
            folium_static(density_map, width=1200, height=600)
        
        # Insights
        st.markdown("---")
        st.subheader("🔍 Market Insights")
        
        orders_with_area = orders_df.merge(
            restaurants_df[['restaurant_id', 'area']], 
            on='restaurant_id', 
            how='left'
        )
        area_orders = orders_with_area['area'].value_counts()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info(f"""
            **🏆 Highest Demand Zone**  
            {area_orders.index[0]}  
            Orders: {area_orders.iloc[0]:,}  
            Market Share: {(area_orders.iloc[0] / area_orders.sum() * 100):.1f}%
            """)
        
        with col2:
            st.warning(f"""
            **📈 Growth Opportunity**  
            {area_orders.index[-1]}  
            Orders: {area_orders.iloc[-1]:,}  
            **Action:** Expand restaurant partnerships
            """)
    
    elif map_type == "Restaurant Distribution Map":
        st.subheader("🍽️ Restaurant Partner Distribution")
        st.markdown("""
        This map shows restaurant partner locations:
        - 🔵 **Blue markers** indicate restaurant clusters
        - View restaurant count, ratings, and popular cuisines per area
        - Identify areas with low restaurant coverage
        """)
        
        # Show restaurant statistics
        with st.expander("📊 View Restaurant Statistics by Area"):
            rest_stats = restaurants_df.groupby('area').agg({
                'restaurant_id': 'count',
                'avg_rating': 'mean',
                'total_orders': 'sum'
            }).reset_index()
            rest_stats.columns = ['Area', 'Restaurant Count', 'Avg Rating', 'Total Orders']
            rest_stats = rest_stats.sort_values('Restaurant Count', ascending=False)
            rest_stats['Avg Rating'] = rest_stats['Avg Rating'].apply(lambda x: f"{x:.2f} ⭐")
            
            st.dataframe(rest_stats, use_container_width=True)
        
        # Generate map
        with st.spinner("Generating restaurant distribution map..."):
            restaurant_map = geo_analyzer.create_restaurant_distribution_map(restaurants_df)
            folium_static(restaurant_map, width=1200, height=600)
        
        # Insights
        st.markdown("---")
        st.subheader("🔍 Partnership Insights")
        
        area_rest_count = restaurants_df['area'].value_counts()
        area_ratings = restaurants_df.groupby('area')['avg_rating'].mean().sort_values(ascending=False)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.success(f"""
            **🏆 Most Restaurants**  
            {area_rest_count.index[0]}  
            Partners: {area_rest_count.iloc[0]}  
            Coverage: Strong
            """)
        
        with col2:
            st.info(f"""
            **⭐ Highest Rated Area**  
            {area_ratings.index[0]}  
            Avg Rating: {area_ratings.iloc[0]:.2f}  
            Quality: Premium
            """)
        
        with col3:
            underserved = area_rest_count.index[-1]
            st.warning(f"""
            **📍 Expansion Opportunity**  
            {underserved}  
            Partners: {area_rest_count.iloc[-1]}  
            **Action:** Onboard 5+ restaurants
            """)
    
    st.markdown("---")
    
    # Download insights
    st.subheader("📥 Export Geospatial Data")
    
    col1, col2 = st.columns(2)
    
    with col1:
        zone_stats = deliveries_df.groupby('zone').agg({
            'sla_met': lambda x: (x.sum() / len(x) * 100),
            'delivery_id': 'count',
            'delivery_duration_mins': 'mean'
        }).reset_index()
        
        csv = zone_stats.to_csv(index=False)
        st.download_button(
            "Download Zone Performance Data",
            data=csv,
            file_name="zone_performance.csv",
            mime="text/csv"
        )
    
    with col2:
        area_stats = restaurants_df.groupby('area').agg({
            'restaurant_id': 'count',
            'avg_rating': 'mean'
        }).reset_index()
        
        csv2 = area_stats.to_csv(index=False)
        st.download_button(
            "Download Area Restaurant Data",
            data=csv2,
            file_name="area_restaurants.csv",
            mime="text/csv"
        )

except FileNotFoundError:
    st.error("❌ Data files not found. Please run the data generation scripts first.")
except Exception as e:
    st.error(f"❌ Error: {str(e)}")
    import traceback
    st.code(traceback.format_exc())