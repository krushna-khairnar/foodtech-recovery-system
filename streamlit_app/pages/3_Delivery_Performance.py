import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

st.set_page_config(page_title="Delivery Performance", page_icon="🚚", layout="wide")

st.title("🚚 Delivery Performance Analytics")
st.markdown("### SLA Monitoring & Zone Analysis")

try:
    deliveries_df = pd.read_csv('data/raw/deliveries.csv')
    orders_df = pd.read_csv('data/raw/orders.csv')
    
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
    deliveries_with_date = deliveries_df.merge(
        orders_df[['order_id', 'order_date']], 
        on='order_id', 
        how='left'
    )
    
    st.markdown("---")
    
    total_deliveries = len(deliveries_df)
    sla_met = len(deliveries_df[deliveries_df['sla_met'] == True])
    sla_rate = (sla_met / total_deliveries * 100) if total_deliveries > 0 else 0
    avg_delivery_time = deliveries_df['delivery_duration_mins'].mean()
    avg_promised_time = deliveries_df['promised_time'].mean()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Deliveries", f"{total_deliveries:,}")
    with col2:
        st.metric("SLA Compliance", f"{sla_rate:.1f}%", 
                 delta=f"{sla_rate - 85:.1f}%", 
                 delta_color="normal" if sla_rate >= 85 else "inverse")
    with col3:
        st.metric("Avg Delivery Time", f"{avg_delivery_time:.0f} min")
    with col4:
        avg_rating = deliveries_df['delivery_rating'].mean()
        st.metric("Avg Rating", f"{avg_rating:.2f}/5.0")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("SLA Compliance Over Time")
        
        deliveries_with_date['order_date'] = pd.to_datetime(deliveries_with_date['order_date'])
        daily_sla = deliveries_with_date.groupby('order_date').agg({
            'sla_met': lambda x: (x.sum() / len(x) * 100)
        }).reset_index()
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=daily_sla['order_date'],
            y=daily_sla['sla_met'],
            mode='lines',
            name='SLA Compliance',
            line=dict(color='blue', width=2)
        ))
        fig.add_hline(y=85, line_dash="dash", line_color="green", 
                     annotation_text="Target: 85%")
        fig.add_vrect(x0="2025-06-01", x1="2025-06-30",
                     fillcolor="red", opacity=0.1, layer="below", line_width=0)
        fig.update_layout(
            xaxis_title='Date',
            yaxis_title='SLA Compliance (%)',
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Delivery Time Distribution")
        
        fig = px.histogram(
            deliveries_df,
            x='delivery_duration_mins',
            nbins=30,
            title='Distribution of Delivery Times',
            color_discrete_sequence=['#636EFA']
        )
        fig.add_vline(x=avg_delivery_time, line_dash="dash", 
                     annotation_text=f"Avg: {avg_delivery_time:.0f}min")
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Zone-wise Performance")
        
        zone_stats = deliveries_df.groupby('zone').agg({
            'delivery_id': 'count',
            'sla_met': lambda x: (x.sum() / len(x) * 100),
            'delivery_duration_mins': 'mean',
            'delivery_rating': 'mean'
        }).round(2).reset_index()
        
        zone_stats.columns = ['Zone', 'Deliveries', 'SLA %', 'Avg Time', 'Avg Rating']
        zone_stats = zone_stats.sort_values('SLA %', ascending=True)
        
        fig = px.bar(
            zone_stats.head(10),
            x='Zone',
            y='SLA %',
            title='SLA Compliance by Zone (Bottom 10)',
            color='SLA %',
            color_continuous_scale='RdYlGn'
        )
        fig.add_hline(y=85, line_dash="dash", line_color="green")
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Delay Reasons")
        
        delays = deliveries_df[deliveries_df['sla_met'] == False]
        delay_reasons = delays['delay_reason'].value_counts().reset_index()
        delay_reasons.columns = ['Reason', 'Count']
        
        fig = px.pie(
            delay_reasons,
            values='Count',
            names='Reason',
            title='Distribution of Delay Reasons',
            hole=0.4
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.subheader("Zone Performance Details")
    
    display_zones = zone_stats.copy()
    st.dataframe(display_zones, use_container_width=True)
    
    st.markdown("---")
    st.subheader("📥 Download Data")
    
    csv = deliveries_df.to_csv(index=False)
    st.download_button(
        label="Download Delivery Data",
        data=csv,
        file_name="delivery_performance.csv",
        mime="text/csv"
    )

except FileNotFoundError:
    st.error("❌ Data files not found. Please run the data generation scripts first.")
except Exception as e:
    st.error(f"❌ Error: {str(e)}")