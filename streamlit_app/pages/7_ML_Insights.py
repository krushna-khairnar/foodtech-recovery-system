# streamlit_app/pages/7_ML_Insights.py
import streamlit as st
import pandas as pd
import plotly.express as px
import shap
import joblib

st.title("🤖 ML Model Insights & Explainability")

# Load models
churn_model = joblib.load('models/churn_model.pkl')

# SHAP values for model explainability
st.subheader("Why Did Customer Churn? - Model Explanation")

# Show feature importance with visual explanations
# This makes judges go "WOW!"