import streamlit as st
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

st.set_page_config(
    page_title="Food-Tech Recovery Platform",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🍽️ Food-Tech Recovery Analytics Platform")
st.markdown("### Data-Driven Crisis Recovery Dashboard")

st.markdown("""
---
## Welcome to the Recovery Analytics Platform

This platform provides comprehensive insights to help our food-tech startup recover from the June 2025 crisis.

### 📊 Available Modules:

**1. Customer Analytics**
- RFM Segmentation
- Customer Lifetime Value
- Churn Prediction

**2. Order Patterns**
- Temporal Analysis
- Phase Comparison (Pre-Crisis vs Crisis vs Recovery)
- Recovery Trajectory

**3. Delivery Performance**
- SLA Compliance Tracking
- Zone-wise Performance
- Delay Analysis

**4. Campaign Intelligence**
- Campaign ROI Analysis
- Segment-wise Performance
- Recommendations

**5. Sentiment Analysis**
- Review Sentiment Tracking
- Topic Analysis
- Sentiment Trends

---

### 🚀 Quick Start:
1. Use the sidebar to navigate between modules
2. Each module provides interactive visualizations
3. Download insights as needed

### 📈 Current Status:
""")

import pandas as pd
from src.analytics.metrics import calculate_recovery_rate

try:
    orders_df = pd.read_csv('data/raw/orders.csv')
    recovery_metrics = calculate_recovery_rate(orders_df)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Baseline Orders/Day", f"{recovery_metrics['baseline_daily_orders']:.0f}")
    with col2:
        st.metric("Crisis Orders/Day", f"{recovery_metrics['crisis_daily_orders']:.0f}")
    with col3:
        st.metric("Current Orders/Day", f"{recovery_metrics['current_daily_orders']:.0f}")
    with col4:
        st.metric("Recovery Rate", f"{recovery_metrics['recovery_rate']:.1f}%")
    
except Exception as e:
    st.warning("⚠️ Data not loaded yet. Please run data generation scripts first.")
    st.code("""
# Run these commands:
python scripts/setup_database.py
python scripts/generate_all_data.py
python scripts/load_data.py
    """)

st.markdown("---")

# Add this before the final st.info() in app.py

st.markdown("---")
st.subheader("🆕 New Features")

col1, col2 = st.columns(2)

with col1:
    st.info("""
    **📄 Automated Reports**
    Generate comprehensive PDF reports with:
    - Executive summaries
    - KPI dashboards
    - Strategic recommendations
    - Ready for stakeholder distribution
    """)

with col2:
    st.success("""
    **🗺️ Geospatial Analytics**
    Interactive maps showing:
    - SLA compliance by zone
    - Order density heatmaps
    - Restaurant distribution
    - Location-based insights
    """)

st.info("💡 **Tip**: Select a module from the sidebar to get started!")