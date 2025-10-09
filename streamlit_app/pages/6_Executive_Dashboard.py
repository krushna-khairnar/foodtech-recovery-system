import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.analytics.metrics import calculate_recovery_rate, calculate_retention_metrics

st.set_page_config(page_title="Executive Dashboard", page_icon="📈", layout="wide")

st.title("📈 Executive Dashboard")
st.markdown("### Recovery Command Center")

try:
    orders_df = pd.read_csv('data/raw/orders.csv')
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
    users_df = pd.read_csv('data/raw/users.csv')
    deliveries_df = pd.read_csv('data/raw/deliveries.csv')
    reviews_df = pd.read_csv('data/raw/reviews.csv')
    
    recovery_metrics = calculate_recovery_rate(orders_df)
    retention_metrics = calculate_retention_metrics(orders_df)
    
    st.markdown("---")
    st.subheader("🎯 North Star Metrics")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        current_orders = recovery_metrics['current_daily_orders']
        baseline_orders = recovery_metrics['baseline_daily_orders']
        delta_orders = current_orders - baseline_orders
        st.metric(
            "Daily Orders", 
            f"{current_orders:.0f}",
            delta=f"{delta_orders:.0f}"
        )
    
    with col2:
        st.metric(
            "Recovery Rate",
            f"{recovery_metrics['recovery_rate']:.1f}%",
            delta=f"{recovery_metrics['recovery_rate']:.1f}%"
        )
    
    with col3:
        completed_orders = orders_df[orders_df['status'] == 'completed']
        total_revenue = completed_orders['order_value'].sum()
        st.metric(
            "Total Revenue",
            f"₹{total_revenue/1000000:.1f}M"
        )
    
    with col4:
        sla_rate = (deliveries_df['sla_met'].sum() / len(deliveries_df) * 100)
        st.metric(
            "SLA Compliance",
            f"{sla_rate:.1f}%",
            delta=f"{sla_rate - 85:.1f}%"
        )
    
    with col5:
        avg_sentiment = reviews_df['sentiment_score'].mean()
        st.metric(
            "Sentiment Score",
            f"{avg_sentiment:.2f}",
            delta=f"{avg_sentiment:.2f}"
        )
    
    st.markdown("---")
    st.subheader("📊 Recovery Trajectory")
    
    daily_metrics = orders_df.groupby('order_date').agg({
        'order_id': 'count',
        'user_id': 'nunique'
    }).reset_index()
    daily_metrics.columns = ['date', 'orders', 'dau']
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=daily_metrics['date'],
        y=daily_metrics['orders'],
        mode='lines',
        name='Daily Orders',
        line=dict(color='blue', width=2)
    ))
    
    fig.add_hline(
        y=recovery_metrics['baseline_daily_orders'],
        line_dash="dash",
        line_color="green",
        annotation_text="Pre-Crisis Baseline"
    )
    
    fig.add_vrect(
        x0="2025-06-01", x1="2025-06-30",
        fillcolor="red", opacity=0.1,
        layer="below", line_width=0,
        annotation_text="Crisis Period"
    )
    
    fig.update_layout(
        title='Order Volume Recovery Trajectory',
        xaxis_title='Date',
        yaxis_title='Daily Orders',
        hovermode='x unified',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("📦 Order Metrics")
        
        total_orders = len(orders_df)
        completed = len(orders_df[orders_df['status'] == 'completed'])
        cancelled = len(orders_df[orders_df['status'] == 'cancelled'])
        completion_rate = (completed / total_orders * 100) if total_orders > 0 else 0
        
        st.metric("Total Orders", f"{total_orders:,}")
        st.metric("Completion Rate", f"{completion_rate:.1f}%")
        st.metric("Cancellation Rate", f"{(cancelled/total_orders*100):.1f}%")
    
    with col2:
        st.subheader("👥 Customer Metrics")
        
        total_customers = len(users_df)
        active_customers = retention_metrics['total_customers']
        retention_rate = retention_metrics['retention_rate']
        
        st.metric("Total Customers", f"{total_customers:,}")
        st.metric("Active Customers", f"{active_customers:,}")
        st.metric("Retention Rate", f"{retention_rate:.1f}%")
    
    with col3:
        st.subheader("💰 Revenue Metrics")
        
        avg_order_value = completed_orders['order_value'].mean()
        revenue_per_customer = total_revenue / active_customers if active_customers > 0 else 0
        
        st.metric("Avg Order Value", f"₹{avg_order_value:.0f}")
        st.metric("Revenue/Customer", f"₹{revenue_per_customer:.0f}")
        st.metric("Total Revenue", f"₹{total_revenue/1000000:.2f}M")
    
    st.markdown("---")
    st.subheader("🎯 Key Insights & Recommendations")
    
    insights = []
    
    if recovery_metrics['recovery_rate'] < 50:
        insights.append({
            'type': '⚠️ Risk',
            'message': 'Recovery rate below 50%. Accelerate win-back campaigns.',
            'priority': 'High'
        })
    elif recovery_metrics['recovery_rate'] >= 70:
        insights.append({
            'type': '✅ Positive',
            'message': 'Strong recovery trajectory! Focus on retention.',
            'priority': 'Medium'
        })
    
    if sla_rate < 80:
        insights.append({
            'type': '⚠️ Risk',
            'message': f'SLA compliance at {sla_rate:.1f}%. Improve delivery operations.',
            'priority': 'High'
        })
    
    if avg_sentiment < 0:
        insights.append({
            'type': '⚠️ Risk',
            'message': 'Negative sentiment detected. Enhance customer service.',
            'priority': 'High'
        })
    elif avg_sentiment > 0.3:
        insights.append({
            'type': '✅ Positive',
            'message': 'Positive sentiment trending up. Maintain momentum.',
            'priority': 'Low'
        })
    
    if retention_rate < 50:
        insights.append({
            'type': '⚠️ Risk',
            'message': 'Low retention rate. Launch loyalty programs.',
            'priority': 'High'
        })
    
    for insight in insights:
        if insight['priority'] == 'High':
            st.error(f"{insight['type']} **{insight['priority']} Priority**: {insight['message']}")
        elif insight['priority'] == 'Medium':
            st.warning(f"{insight['type']} **{insight['priority']} Priority**: {insight['message']}")
        else:
            st.success(f"{insight['type']} **{insight['priority']} Priority**: {insight['message']}")
    
    st.markdown("---")
    st.subheader("📅 Recovery Timeline")
    
    timeline_data = {
        'Phase': ['Pre-Crisis', 'Crisis', 'Early Recovery', 'Current'],
        'Period': ['Jan-May 2025', 'June 2025', 'July-Aug 2025', 'Sep-Oct 2025'],
        'Daily Orders': [
            recovery_metrics['baseline_daily_orders'],
            recovery_metrics['crisis_daily_orders'],
            recovery_metrics['baseline_daily_orders'] * 0.5,
            recovery_metrics['current_daily_orders']
        ],
        'Status': ['Healthy', 'Critical', 'Recovering', 'Improving']
    }
    
    timeline_df = pd.DataFrame(timeline_data)
    
    fig = px.bar(
        timeline_df,
        x='Phase',
        y='Daily Orders',
        color='Status',
        title='Recovery Timeline: Daily Orders by Phase',
        text='Daily Orders',
        color_discrete_map={
            'Healthy': 'green',
            'Critical': 'red',
            'Recovering': 'orange',
            'Improving': 'blue'
        }
    )
    fig.update_traces(texttemplate='%{text:.0f}', textposition='outside')
    st.plotly_chart(fig, use_container_width=True)

except FileNotFoundError:
    st.error("❌ Data files not found. Please run the data generation scripts first.")
except Exception as e:
    st.error(f"❌ Error: {str(e)}")