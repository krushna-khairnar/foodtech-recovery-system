import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.analytics.order_analysis import analyze_order_patterns, get_daily_metrics, get_cuisine_analysis

st.set_page_config(page_title="Order Patterns", page_icon="📊", layout="wide")

st.title("📊 Order Pattern Analysis")
st.markdown("### Track behavioral changes across crisis phases")

try:
    orders_df = pd.read_csv('data/raw/orders.csv')
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
    
    phase_analysis = analyze_order_patterns(orders_df)
    daily_metrics = get_daily_metrics(orders_df)
    cuisine_analysis = get_cuisine_analysis(orders_df)
    
    st.markdown("---")
    st.subheader("Phase Comparison")
    
    col1, col2, col3 = st.columns(3)
    
    phases = ['Pre-Crisis', 'Crisis', 'Recovery']
    for idx, phase in enumerate(phases):
        phase_data = phase_analysis[phase_analysis['phase'] == phase].iloc[0]
        
        with [col1, col2, col3][idx]:
            st.markdown(f"### {phase}")
            st.metric("Total Orders", f"{int(phase_data['total_orders']):,}")
            st.metric("Avg Order Value", f"₹{phase_data['avg_order_value']:.2f}")
            st.metric("Active Users", f"{int(phase_data['unique_users']):,}")
            st.metric("Cancellation Rate", f"{phase_data['cancellation_rate']:.1f}%")
    
    st.markdown("---")
    st.subheader("Daily Order Trends")
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=daily_metrics['date'],
        y=daily_metrics['total_orders'],
        mode='lines',
        name='Total Orders',
        line=dict(color='blue', width=2)
    ))
    
    fig.add_vrect(
        x0="2025-06-01", x1="2025-06-30",
        fillcolor="red", opacity=0.1,
        layer="below", line_width=0,
        annotation_text="Crisis Period", annotation_position="top left"
    )
    
    fig.update_layout(
        title='Daily Order Volume Trend',
        xaxis_title='Date',
        yaxis_title='Orders',
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Orders by Phase")
        
        fig = px.bar(
            phase_analysis,
            x='phase',
            y='total_orders',
            title='Total Orders by Phase',
            color='phase',
            color_discrete_map={'Pre-Crisis': 'green', 'Crisis': 'red', 'Recovery': 'orange'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Revenue by Phase")
        
        fig = px.bar(
            phase_analysis,
            x='phase',
            y='total_revenue',
            title='Total Revenue by Phase',
            color='phase',
            color_discrete_map={'Pre-Crisis': 'green', 'Crisis': 'red', 'Recovery': 'orange'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.subheader("Popular Cuisines")
    
    fig = px.bar(
        cuisine_analysis.head(10),
        x='cuisine_type',
        y='order_count',
        title='Top 10 Cuisines by Order Count',
        color='total_revenue',
        color_continuous_scale='Viridis'
    )
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.subheader("📥 Download Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        csv1 = phase_analysis.to_csv(index=False)
        st.download_button(
            label="Download Phase Analysis",
            data=csv1,
            file_name="phase_analysis.csv",
            mime="text/csv"
        )
    
    with col2:
        csv2 = daily_metrics.to_csv(index=False)
        st.download_button(
            label="Download Daily Metrics",
            data=csv2,
            file_name="daily_metrics.csv",
            mime="text/csv"
        )

except FileNotFoundError:
    st.error("❌ Data files not found. Please run the data generation scripts first.")
except Exception as e:
    st.error(f"❌ Error: {str(e)}")