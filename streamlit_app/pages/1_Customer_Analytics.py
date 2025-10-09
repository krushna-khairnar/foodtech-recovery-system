import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.analytics.customer_segmentation import calculate_rfm, get_segment_summary

st.set_page_config(page_title="Customer Analytics", page_icon="👥", layout="wide")

st.title("👥 Customer Analytics")
st.markdown("### RFM Segmentation & Customer Insights")

try:
    orders_df = pd.read_csv('data/raw/orders.csv')
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
    
    st.markdown("---")
    
    rfm_df = calculate_rfm(orders_df)
    segment_summary = get_segment_summary(rfm_df)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Customers", f"{len(rfm_df):,}")
    with col2:
        champions = len(rfm_df[rfm_df['segment'] == 'Champions'])
        st.metric("Champions", f"{champions:,}")
    with col3:
        at_risk = len(rfm_df[rfm_df['segment'] == 'At-Risk'])
        st.metric("At-Risk", f"{at_risk:,}", delta=f"-{at_risk}", delta_color="inverse")
    with col4:
        avg_monetary = rfm_df['monetary'].mean()
        st.metric("Avg Customer Value", f"₹{avg_monetary:,.0f}")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Customer Segments Distribution")
        
        fig = px.pie(
            segment_summary,
            values='customer_count',
            names='segment',
            title='Customer Distribution by Segment',
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Revenue by Segment")
        
        fig = px.bar(
            segment_summary.sort_values('total_monetary', ascending=False),
            x='segment',
            y='total_monetary',
            title='Total Revenue by Customer Segment',
            color='total_monetary',
            color_continuous_scale='Blues'
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.subheader("Segment Details")
    
    display_summary = segment_summary.copy()
    display_summary['avg_monetary'] = display_summary['avg_monetary'].apply(lambda x: f"₹{x:,.2f}")
    display_summary['total_monetary'] = display_summary['total_monetary'].apply(lambda x: f"₹{x:,.2f}")
    display_summary.columns = ['Segment', 'Customers', 'Avg Value', 'Total Value', 'Avg Orders', 'Avg Recency (days)']
    
    st.dataframe(display_summary, use_container_width=True)
    
    st.markdown("---")
    st.subheader("RFM Score Distribution")
    
    fig = px.scatter(
        rfm_df,
        x='frequency',
        y='monetary',
        color='segment',
        size='recency',
        title='Customer Segmentation: Frequency vs Monetary Value',
        labels={'frequency': 'Order Frequency', 'monetary': 'Total Spend (₹)'},
        hover_data=['recency']
    )
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.subheader("📥 Download Customer Segments")
    
    csv = rfm_df.to_csv(index=False)
    st.download_button(
        label="Download RFM Analysis",
        data=csv,
        file_name="customer_rfm_segments.csv",
        mime="text/csv"
    )

except FileNotFoundError:
    st.error("❌ Data files not found. Please run the data generation scripts first.")
    st.code("""
python scripts/generate_all_data.py
    """)
except Exception as e:
    st.error(f"❌ Error: {str(e)}")