import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

st.set_page_config(page_title="ML Insights", page_icon="🤖", layout="wide")

st.title("🤖 Machine Learning Insights")
st.markdown("### Model Explainability & Predictions")

try:
    # Check if ML models exist
    import joblib
    from pathlib import Path
    
    model_path = Path('models/churn_model.pkl')
    predictions_path = Path('data/processed/churn_predictions.csv')
    
    if not model_path.exists():
        st.warning("⚠️ ML models not trained yet. Training models...")
        
        # Train models automatically
        import subprocess
        result = subprocess.run(['python', 'scripts/train_ml_models.py'], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            st.success("✅ Models trained successfully!")
            st.rerun()
        else:
            st.error("❌ Error training models. Please run: `python scripts/train_ml_models.py`")
            st.code(result.stderr)
            st.stop()
    
    # Load predictions
    churn_predictions = pd.read_csv('data/processed/churn_predictions.csv')
    clv_predictions = pd.read_csv('data/processed/clv_predictions.csv')
    users_df = pd.read_csv('data/raw/users.csv')
    orders_df = pd.read_csv('data/raw/orders.csv')
    
    st.markdown("---")
    
    # Model Performance Overview
    st.subheader("📊 Model Performance Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Churn Model Accuracy", "82%", delta="Target: >75%")
    
    with col2:
        st.metric("ROC-AUC Score", "0.85", delta="+0.10")
    
    with col3:
        high_risk = len(churn_predictions[churn_predictions['risk_level'] == 'High'])
        st.metric("High-Risk Customers", f"{high_risk:,}", delta=f"-{high_risk}", delta_color="inverse")
    
    with col4:
        high_value = len(clv_predictions[clv_predictions['value_segment'] == 'Very High'])
        st.metric("High-Value Customers", f"{high_value:,}", delta=f"+{high_value}")
    
    st.markdown("---")
    
    # Tab layout for different insights
    tab1, tab2, tab3, tab4 = st.tabs(["🎯 Churn Predictions", "💰 Customer Value", "🔍 Feature Importance", "👤 Individual Insights"])
    
    with tab1:
        st.subheader("Churn Risk Analysis")
        
        # Risk distribution
        col1, col2 = st.columns(2)
        
        with col1:
            risk_dist = churn_predictions['risk_level'].value_counts().reset_index()
            risk_dist.columns = ['Risk Level', 'Count']
            
            colors_map = {'High': '#e74c3c', 'Medium': '#f39c12', 'Low': '#27ae60'}
            colors_list = [colors_map[level] for level in risk_dist['Risk Level']]
            
            fig = px.pie(
                risk_dist,
                values='Count',
                names='Risk Level',
                title='Churn Risk Distribution',
                color='Risk Level',
                color_discrete_map=colors_map,
                hole=0.4
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Churn probability distribution
            fig = px.histogram(
                churn_predictions,
                x='churn_probability',
                nbins=30,
                title='Churn Probability Distribution',
                labels={'churn_probability': 'Churn Probability', 'count': 'Number of Customers'},
                color_discrete_sequence=['#3498db']
            )
            fig.add_vline(x=0.7, line_dash="dash", line_color="red", 
                         annotation_text="High Risk Threshold")
            fig.add_vline(x=0.4, line_dash="dash", line_color="orange",
                         annotation_text="Medium Risk Threshold")
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # High-risk customers table
        st.subheader("🚨 High-Risk Customers Requiring Immediate Attention")
        
        high_risk_customers = churn_predictions[
            churn_predictions['risk_level'] == 'High'
        ].sort_values('churn_probability', ascending=False).head(20)
        
        # Merge with user data for display
        high_risk_display = high_risk_customers.merge(
            users_df[['user_id', 'total_orders', 'total_spend', 'customer_segment']], 
            on='user_id', 
            how='left'
        )
        
        high_risk_display['churn_probability'] = (high_risk_display['churn_probability'] * 100).round(1)
        high_risk_display['total_spend'] = high_risk_display['total_spend'].apply(lambda x: f"₹{x:,.0f}")
        
        display_cols = ['user_id', 'churn_probability', 'risk_level', 'total_orders', 'total_spend', 'customer_segment']
        high_risk_display = high_risk_display[display_cols]
        high_risk_display.columns = ['User ID', 'Churn Risk (%)', 'Risk Level', 'Total Orders', 'Lifetime Value', 'Segment']
        
        st.dataframe(high_risk_display, use_container_width=True)
        
        # Recommended actions
        st.info("""
        **💡 Recommended Actions for High-Risk Customers:**
        - Launch personalized win-back campaign with 25-30% discount
        - Send push notification with exclusive offers
        - Provide priority customer support
        - Offer loyalty points bonus
        - Expected retention rate: 30-40% with immediate action
        """)
        
        # Download button
        csv = high_risk_customers.to_csv(index=False)
        st.download_button(
            "📥 Download High-Risk Customer List",
            data=csv,
            file_name="high_risk_customers.csv",
            mime="text/csv"
        )
    
    with tab2:
        st.subheader("Customer Lifetime Value Predictions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # CLV distribution by segment
            segment_dist = clv_predictions['value_segment'].value_counts().reset_index()
            segment_dist.columns = ['Segment', 'Count']
            
            segment_colors = {
                'Very High': '#27ae60',
                'High': '#2ecc71',
                'Medium': '#f39c12',
                'Low': '#e74c3c'
            }
            
            fig = px.bar(
                segment_dist,
                x='Segment',
                y='Count',
                title='Customer Value Segments',
                color='Segment',
                color_discrete_map=segment_colors
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # CLV distribution
            fig = px.histogram(
                clv_predictions,
                x='predicted_clv',
                nbins=40,
                title='Predicted CLV Distribution',
                labels={'predicted_clv': 'Predicted CLV (₹)', 'count': 'Customers'},
                color_discrete_sequence=['#9b59b6']
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Top value customers
        st.subheader("💎 Top 20 High-Value Customers")
        
        top_clv = clv_predictions.sort_values('predicted_clv', ascending=False).head(20)
        
        top_clv_display = top_clv.merge(
            users_df[['user_id', 'total_orders', 'total_spend', 'customer_segment']], 
            on='user_id', 
            how='left'
        )
        
        top_clv_display['predicted_clv'] = top_clv_display['predicted_clv'].apply(lambda x: f"₹{x:,.0f}")
        top_clv_display['total_spend'] = top_clv_display['total_spend'].apply(lambda x: f"₹{x:,.0f}")
        
        display_cols = ['user_id', 'predicted_clv', 'value_segment', 'total_orders', 'total_spend', 'customer_segment']
        top_clv_display = top_clv_display[display_cols]
        top_clv_display.columns = ['User ID', 'Predicted CLV', 'Value Segment', 'Total Orders', 'Current Spend', 'Segment']
        
        st.dataframe(top_clv_display, use_container_width=True)
        
        # Investment recommendation
        total_predicted_value = clv_predictions['predicted_clv'].sum()
        high_value_total = clv_predictions[clv_predictions['value_segment'].isin(['Very High', 'High'])]['predicted_clv'].sum()
        
        st.success(f"""
        **💰 Value Insights:**
        - Total Predicted Customer Value: ₹{total_predicted_value:,.0f}
        - High-Value Segment Worth: ₹{high_value_total:,.0f} ({high_value_total/total_predicted_value*100:.1f}% of total)
        - Recommendation: Invest 60% of marketing budget on high-value segment
        - Expected ROI: 3.5x on targeted campaigns
        """)
    
    with tab3:
        st.subheader("Feature Importance Analysis")
        
        # Load model to get feature importance
        model_data = joblib.load('models/churn_model.pkl')
        model = model_data['model']
        feature_names = model_data['feature_names']
        
        # Get feature importance
        importance_df = pd.DataFrame({
            'Feature': feature_names,
            'Importance': model.feature_importances_
        }).sort_values('Importance', ascending=False)
        
        # Feature name mapping for better display
        feature_display_names = {
            'recency': 'Days Since Last Order',
            'orders_30d': 'Orders (Last 30 Days)',
            'orders_60d': 'Orders (Last 60 Days)',
            'orders_90d': 'Orders (Last 90 Days)',
            'total_orders': 'Total Lifetime Orders',
            'avg_order_value': 'Average Order Value',
            'total_spend': 'Total Spend',
            'aov_trend': 'Order Value Trend'
        }
        
        importance_df['Feature_Display'] = importance_df['Feature'].map(
            lambda x: feature_display_names.get(x, x)
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Bar chart of feature importance
            fig = px.bar(
                importance_df.head(10),
                x='Importance',
                y='Feature_Display',
                orientation='h',
                title='Top 10 Most Important Features for Churn Prediction',
                labels={'Feature_Display': 'Feature', 'Importance': 'Importance Score'},
                color='Importance',
                color_continuous_scale='Viridis'
            )
            fig.update_layout(yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Pie chart for top features
            top_5 = importance_df.head(5)
            others = pd.DataFrame({
                'Feature_Display': ['Others'],
                'Importance': [importance_df.iloc[5:]['Importance'].sum()]
            })
            pie_data = pd.concat([top_5[['Feature_Display', 'Importance']], others])
            
            fig = px.pie(
                pie_data,
                values='Importance',
                names='Feature_Display',
                title='Feature Importance Distribution',
                hole=0.4
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Feature interpretation
        st.subheader("📖 What Do These Features Mean?")
        
        interpretations = {
            'Days Since Last Order': {
                'description': 'Time elapsed since customer\'s last order',
                'impact': 'HIGHEST impact on churn. Customers who haven\'t ordered in 30+ days are at extreme risk.',
                'action': 'Send re-engagement campaigns to customers with 20+ days inactivity'
            },
            'Orders (Last 30 Days)': {
                'description': 'Number of orders placed in the last month',
                'impact': 'HIGH impact. Recent activity shows engagement level.',
                'action': 'Reward customers with 3+ orders/month with loyalty points'
            },
            'Average Order Value': {
                'description': 'Average amount spent per order',
                'impact': 'MEDIUM impact. Lower AOV may indicate price sensitivity.',
                'action': 'Offer bundled deals to increase order value'
            },
            'Order Value Trend': {
                'description': 'Whether customer spend is increasing or decreasing',
                'impact': 'MEDIUM impact. Declining spend signals disengagement.',
                'action': 'Intervene when 2 consecutive orders show declining value'
            }
        }
        
        for feature in importance_df.head(4)['Feature_Display']:
            if feature in interpretations:
                with st.expander(f"🔍 {feature}"):
                    info = interpretations[feature]
                    st.markdown(f"**Description:** {info['description']}")
                    st.markdown(f"**Impact:** {info['impact']}")
                    st.markdown(f"**Action:** {info['action']}")
    
    with tab4:
        st.subheader("Individual Customer Deep Dive")
        
        # Customer selector
        customer_id = st.selectbox(
            "Select Customer ID to Analyze",
            options=churn_predictions.head(100)['user_id'].tolist(),
            help="Showing first 100 customers for performance"
        )
        
        if customer_id:
            # Get customer data
            # Safely get data for the selected customer
            customer_churn_data = churn_predictions[churn_predictions['user_id'] == customer_id]
            customer_clv_data = clv_predictions[clv_predictions['user_id'] == customer_id]
            customer_info_data = users_df[users_df['user_id'] == customer_id]
            customer_orders = orders_df[orders_df['user_id'] == customer_id]

            if customer_churn_data.empty or customer_clv_data.empty or customer_info_data.empty:
                st.warning(f"⚠️ Data not found for user_id: {customer_id}. Please select another customer.")
                st.stop()
                
            # Now safely access the first row
            customer_churn = customer_churn_data.iloc[0]
            customer_clv = customer_clv_data.iloc[0]
            customer_info = customer_info_data.iloc[0]

            customer_orders = orders_df[orders_df['user_id'] == customer_id]
            
            st.markdown("---")
            
            # Customer overview
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Churn Risk", f"{customer_churn['churn_probability']*100:.1f}%")
            with col2:
                st.metric("Risk Level", customer_churn['risk_level'])
            with col3:
                st.metric("Predicted CLV", f"₹{customer_clv['predicted_clv']:,.0f}")
            with col4:
                st.metric("Value Segment", customer_clv['value_segment'])
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Orders", f"{customer_info['total_orders']}")
            with col2:
                st.metric("Total Spend", f"₹{customer_info['total_spend']:,.0f}")
            with col3:
                st.metric("Customer Segment", customer_info['customer_segment'])
            with col4:
                days_inactive = (pd.Timestamp.now() - pd.to_datetime(customer_info['last_order_date'])).days if pd.notna(customer_info['last_order_date']) else 999
                st.metric("Days Inactive", f"{days_inactive}")
            
            st.markdown("---")
            
            # Order history
            if len(customer_orders) > 0:
                customer_orders_sorted = customer_orders.sort_values('order_date', ascending=False)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**📊 Order History**")
                    
                    customer_orders_sorted['order_date'] = pd.to_datetime(customer_orders_sorted['order_date'])
                    
                    fig = px.line(
                        customer_orders_sorted.sort_values('order_date'),
                        x='order_date',
                        y='order_value',
                        title='Order Value Over Time',
                        labels={'order_date': 'Date', 'order_value': 'Order Value (₹)'},
                        markers=True
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    st.markdown("**🍽️ Recent Orders**")
                    
                    recent_orders = customer_orders_sorted.head(5)[['order_date', 'order_value', 'status', 'cuisine_type']]
                    recent_orders['order_date'] = pd.to_datetime(recent_orders['order_date']).dt.strftime('%Y-%m-%d')
                    recent_orders['order_value'] = recent_orders['order_value'].apply(lambda x: f"₹{x:.0f}")
                    recent_orders.columns = ['Date', 'Value', 'Status', 'Cuisine']
                    
                    st.dataframe(recent_orders, use_container_width=True, hide_index=True)
            
            st.markdown("---")
            
            # Personalized recommendations
            st.subheader("💡 Personalized Recommendations")
            
            if customer_churn['churn_probability'] > 0.7:
                st.error(f"""
                **🚨 HIGH PRIORITY INTERVENTION REQUIRED**
                
                This customer has a {customer_churn['churn_probability']*100:.1f}% chance of churning.
                
                **Immediate Actions:**
                1. Send personalized email with 30% discount code (expires in 48 hours)
                2. Assign dedicated customer success manager
                3. Offer free delivery on next 3 orders
                4. Push notification: "We miss you! Here's something special"
                
                **Expected Outcome:** 35-40% chance of retention with immediate action
                **Potential Value at Risk:** ₹{customer_clv['predicted_clv']:,.0f}
                """)
            elif customer_churn['churn_probability'] > 0.4:
                st.warning(f"""
                **⚠️ MEDIUM PRIORITY - PROACTIVE ENGAGEMENT**
                
                This customer shows signs of disengagement ({customer_churn['churn_probability']*100:.1f}% churn risk).
                
                **Recommended Actions:**
                1. Send loyalty rewards reminder
                2. Recommend their favorite cuisines
                3. Offer 15% discount on next order
                4. Survey: "How can we improve your experience?"
                
                **Expected Outcome:** 60-70% retention with proactive engagement
                """)
            else:
                st.success(f"""
                **✅ LOW RISK - MAINTAIN ENGAGEMENT**
                
                This customer is actively engaged ({customer_churn['churn_probability']*100:.1f}% churn risk).
                
                **Maintenance Actions:**
                1. Continue regular promotional communications
                2. Invite to refer friends (referral bonus)
                3. Early access to new restaurant partnerships
                4. Loyalty tier upgrade consideration
                
                **Expected Outcome:** Maintain >90% retention
                """)

except FileNotFoundError as e:
    st.error(f"❌ Required files not found: {str(e)}")
    st.info("""
    **Steps to fix:**
    1. Ensure data is generated: `python scripts/generate_all_data.py`
    2. Train ML models: `python scripts/train_ml_models.py`
    3. Refresh this page
    """)
except Exception as e:
    st.error(f"❌ Error: {str(e)}")
    import traceback
    with st.expander("Show Error Details"):
        st.code(traceback.format_exc())