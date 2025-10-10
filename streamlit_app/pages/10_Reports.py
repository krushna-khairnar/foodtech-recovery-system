import streamlit as st
import pandas as pd
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.reports.executive_report import ExecutiveReportGenerator
from src.analytics.customer_segmentation import calculate_rfm
from datetime import datetime

st.set_page_config(page_title="Report Generation", page_icon="📄", layout="wide")

st.title("📄 Automated Report Generation")
st.markdown("### Generate comprehensive executive reports")

try:
    # Load data
    orders_df = pd.read_csv('data/raw/orders.csv')
    users_df = pd.read_csv('data/raw/users.csv')
    deliveries_df = pd.read_csv('data/raw/deliveries.csv')
    reviews_df = pd.read_csv('data/raw/reviews.csv')
    
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
    
    st.markdown("---")
    
    # Report configuration
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📋 Report Configuration")
        
        report_type = st.selectbox(
            "Report Type",
            ["Executive Summary", "Detailed Analytics", "Quick Overview"]
        )
        
        include_rfm = st.checkbox("Include Customer Segmentation", value=True)
        include_reco = st.checkbox("Include Recommendations", value=True)
        
        st.info("💡 Report will include latest metrics and KPIs")
    
    with col2:
        st.subheader("📊 Report Preview")
        
        st.metric("Report Pages", "4-6 pages")
        st.metric("Data Points", "50+")
        st.metric("Format", "PDF")
        st.metric("Generation Time", "~5 seconds")
    
    st.markdown("---")
    
    # Generate Report Button
    if st.button("🚀 Generate Executive Report", type="primary", use_container_width=True):
        with st.spinner("Generating comprehensive report..."):
            
            # Calculate RFM if needed
            rfm_df = None
            if include_rfm:
                rfm_df = calculate_rfm(orders_df)
            
            # Initialize report generator
            generator = ExecutiveReportGenerator()
            
            # Create metrics data
            metrics_data = generator.create_metrics_data(
                orders_df, users_df, deliveries_df, reviews_df, rfm_df
            )
            
            # Generate PDF
            pdf_buffer = generator.generate_report(metrics_data)
            
            st.success("✅ Report generated successfully!")
            
            # Download button
            st.download_button(
                label="📥 Download Executive Report (PDF)",
                data=pdf_buffer,
                file_name=f"recovery_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
            
            st.balloons()
    
    st.markdown("---")
    
    # Report contents preview
    st.subheader("📖 Report Contents")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **Page 1: Executive Summary**
        - Report metadata
        - Key highlights
        - Status overview
        """)
    
    with col2:
        st.markdown("""
        **Page 2: KPI Dashboard**
        - Recovery metrics
        - SLA compliance
        - Sentiment analysis
        - Customer metrics
        """)
    
    with col3:
        st.markdown("""
        **Page 3: Customer Analytics**
        - Segment breakdown
        - Churn analysis
        - Value distribution
        """)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **Page 4: Recommendations**
        - Priority actions
        - Expected impact
        - Implementation timeline
        """)
    
    with col2:
        st.markdown("""
        **Additional Sections**
        - Delivery performance
        - Campaign effectiveness
        - Financial metrics
        """)
    
    with col3:
        st.markdown("""
        **Appendix**
        - Methodology
        - Data sources
        - Disclaimers
        """)
    
    st.markdown("---")
    
    # Sample metrics display
    st.subheader("📈 Current Metrics Snapshot")
    
    from src.analytics.metrics import calculate_recovery_rate
    
    recovery = calculate_recovery_rate(orders_df)
    sla_rate = (deliveries_df['sla_met'].sum() / len(deliveries_df) * 100) if len(deliveries_df) > 0 else 0
    sentiment = reviews_df['sentiment_score'].mean() if len(reviews_df) > 0 else 0
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Recovery Rate", f"{recovery['recovery_rate']:.1f}%")
        st.metric("Current Orders/Day", f"{recovery['current_daily_orders']:.0f}")
    
    with col2:
        st.metric("SLA Compliance", f"{sla_rate:.1f}%")
        st.metric("Total Deliveries", f"{len(deliveries_df):,}")
    
    with col3:
        st.metric("Sentiment Score", f"{sentiment:.2f}")
        st.metric("Total Reviews", f"{len(reviews_df):,}")
    
    with col4:
        st.metric("Active Customers", f"{len(users_df[users_df['total_orders'] > 0]):,}")
        st.metric("Total Orders", f"{len(orders_df):,}")
    
    st.info("💡 These metrics will be included in your generated report with detailed analysis and visualizations.")

except FileNotFoundError:
    st.error("❌ Data files not found. Please run the data generation scripts first.")
except Exception as e:
    st.error(f"❌ Error: {str(e)}")
    import traceback
    st.code(traceback.format_exc())