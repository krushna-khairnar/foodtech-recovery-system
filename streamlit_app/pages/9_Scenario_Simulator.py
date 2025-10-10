# streamlit_app/pages/9_Scenario_Simulator.py
import streamlit as st

st.title("🎯 What-If Scenario Simulator")

discount = st.slider("Campaign Discount %", 0, 50, 20)
target_segment = st.selectbox("Target Segment", ['At-Risk', 'Champions', 'All'])
budget = st.number_input("Budget (₹)", 50000, 1000000, 200000)

# Calculate projected impact
projected_conversions = calculate_conversions(discount, target_segment, budget)
projected_roi = calculate_roi(discount, budget, projected_conversions)

st.metric("Projected Conversions", f"{projected_conversions:,}")
st.metric("Projected ROI", f"{projected_roi:.1f}%")
st.metric("Expected Revenue", f"₹{projected_conversions * 450:,.0f}")