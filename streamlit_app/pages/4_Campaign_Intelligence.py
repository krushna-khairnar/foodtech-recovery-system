import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

st.set_page_config(page_title="Campaign Intelligence", page_icon="📢", layout="wide")

st.title("📢 Campaign Intelligence")
st.markdown("### Campaign Performance & ROI Analysis")

try:
    campaigns_df = pd.read_csv('data/raw/campaigns.csv')
    orders_df = pd.read_csv('data/raw/orders.csv')
    
    campaigns_df['start_date'] = pd.to_datetime(campaigns_df['start_date'])
    campaigns_df['end_date'] = pd.to_datetime(campaigns_df['end_date'])
    
    campaign_orders = orders_df[orders_df['campaign_id'].notna()].copy()
    
    campaign_stats = []
    for idx, campaign in campaigns_df.iterrows():
        camp_orders = campaign_orders[campaign_orders['campaign_id'] == campaign['campaign_id']]
        completed = camp_orders[camp_orders['status'] == 'completed']
        
        conversions = len(completed)
        revenue = completed['order_value'].sum() if len(completed) > 0 else 0
        roi = ((revenue - campaign['budget']) / campaign['budget'] * 100) if campaign['budget'] > 0 else 0
        conversion_rate = (conversions / campaign['reach'] * 100) if campaign['reach'] > 0 else 0
        
        campaign_stats.append({
            **campaign.to_dict(),
            'conversions': conversions,
            'revenue': revenue,
            'roi': roi,
            'conversion_rate': conversion_rate
        })
    
    campaigns_analysis = pd.DataFrame(campaign_stats)
    
    st.markdown("---")
    
    total_campaigns = len(campaigns_df)
    total_budget = campaigns_df['budget'].sum()
    total_revenue = campaigns_analysis['revenue'].sum()
    avg_roi = campaigns_analysis['roi'].mean()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Campaigns", total_campaigns)
    with col2:
        st.metric("Total Budget", f"₹{total_budget:,.0f}")
    with col3:
        st.metric("Total Revenue", f"₹{total_revenue:,.0f}")
    with col4:
        st.metric("Avg ROI", f"{avg_roi:.1f}%", 
                 delta=f"{avg_roi:.1f}%",
                 delta_color="normal" if avg_roi > 0 else "inverse")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Campaign ROI Comparison")
        
        fig = px.bar(
            campaigns_analysis.sort_values('roi', ascending=False).head(10),
            x='campaign_name',
            y='roi',
            title='Top 10 Campaigns by ROI',
            color='roi',
            color_continuous_scale='RdYlGn',
            labels={'campaign_name': 'Campaign', 'roi': 'ROI (%)'}
        )
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Revenue vs Budget")
        
        fig = px.scatter(
            campaigns_analysis,
            x='budget',
            y='revenue',
            size='conversions',
            color='campaign_type',
            hover_data=['campaign_name', 'roi'],
            title='Campaign Performance: Budget vs Revenue',
            labels={'budget': 'Budget (₹)', 'revenue': 'Revenue (₹)'}
        )
        fig.add_trace(go.Scatter(
            x=[0, campaigns_analysis['budget'].max()],
            y=[0, campaigns_analysis['budget'].max()],
            mode='lines',
            name='Break-even',
            line=dict(dash='dash', color='gray')
        ))
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Campaign Type Performance")
        
        type_performance = campaigns_analysis.groupby('campaign_type').agg({
            'conversions': 'sum',
            'revenue': 'sum',
            'budget': 'sum'
        }).reset_index()
        type_performance['roi'] = ((type_performance['revenue'] - type_performance['budget']) / 
                                   type_performance['budget'] * 100)
        
        fig = px.bar(
            type_performance,
            x='campaign_type',
            y='conversions',
            title='Conversions by Campaign Type',
            color='roi',
            color_continuous_scale='Viridis'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Conversion Rate by Segment")
        
        segment_performance = campaigns_analysis.groupby('target_segment').agg({
            'conversion_rate': 'mean',
            'conversions': 'sum'
        }).reset_index()
        
        fig = px.bar(
            segment_performance.sort_values('conversion_rate', ascending=False),
            x='target_segment',
            y='conversion_rate',
            title='Avg Conversion Rate by Target Segment',
            color='conversions',
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.subheader("Campaign Details")
    
    display_campaigns = campaigns_analysis[[
        'campaign_name', 'campaign_type', 'target_segment', 
        'budget', 'reach', 'conversions', 'conversion_rate', 'revenue', 'roi'
    ]].copy()
    
    display_campaigns['budget'] = display_campaigns['budget'].apply(lambda x: f"₹{x:,.0f}")
    display_campaigns['revenue'] = display_campaigns['revenue'].apply(lambda x: f"₹{x:,.0f}")
    display_campaigns['conversion_rate'] = display_campaigns['conversion_rate'].apply(lambda x: f"{x:.2f}%")
    display_campaigns['roi'] = display_campaigns['roi'].apply(lambda x: f"{x:.1f}%")
    
    display_campaigns.columns = ['Campaign', 'Type', 'Segment', 'Budget', 'Reach', 'Conversions', 'Conv. Rate', 'Revenue', 'ROI']
    
    st.dataframe(display_campaigns, use_container_width=True)
    
    st.markdown("---")
    st.subheader("📥 Download Campaign Analysis")
    
    csv = campaigns_analysis.to_csv(index=False)
    st.download_button(
        label="Download Campaign Data",
        data=csv,
        file_name="campaign_analysis.csv",
        mime="text/csv"
    )

except FileNotFoundError:
    st.error("❌ Data files not found. Please run the data generation scripts first.")
except Exception as e:
    st.error(f"❌ Error: {str(e)}")