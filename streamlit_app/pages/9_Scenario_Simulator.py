import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

st.set_page_config(page_title="Scenario Simulator", page_icon="🎯", layout="wide")

st.title("🎯 What-If Scenario Simulator")
st.markdown("### Test Different Strategies & Predict Outcomes")

st.info("""
**How This Works:**  
Adjust the parameters below to simulate different business scenarios. The simulator uses ML models and historical data 
to predict the impact of your decisions on key metrics like revenue, customer retention, and ROI.
""")

try:
    # Load data
    users_df = pd.read_csv('data/raw/users.csv')
    orders_df = pd.read_csv('data/raw/orders.csv')
    churn_predictions = pd.read_csv('data/processed/churn_predictions.csv')
    clv_predictions = pd.read_csv('data/processed/clv_predictions.csv')
    
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
    
    # Calculate baseline metrics
    baseline_daily_orders = len(orders_df[orders_df['order_date'] >= '2025-09-01']) / 30
    baseline_aov = orders_df[orders_df['status'] == 'completed']['order_value'].mean()
    baseline_revenue = orders_df[orders_df['status'] == 'completed']['order_value'].sum()
    baseline_sla = 75.0
    
    st.markdown("---")
    
    # Tabs for different scenarios
    tab1, tab2, tab3, tab4 = st.tabs(["📢 Campaign Simulator", "💰 Pricing Strategy", "🚚 Operations Optimization", "📊 Growth Projections"])
    
    with tab1:
        st.subheader("Campaign Impact Simulator")
        st.markdown("Simulate the impact of a marketing campaign on customer acquisition and retention.")
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown("### Campaign Parameters")
            
            campaign_type = st.selectbox(
                "Campaign Type",
                ["Win-back Campaign", "Loyalty Program", "First Order Discount", "Referral Program", "Flash Sale"]
            )
            
            target_segment = st.selectbox(
                "Target Segment",
                ["All Customers", "Champions", "Loyal", "At-Risk", "Lost", "New Users"]
            )
            
            discount_pct = st.slider(
                "Discount Percentage",
                min_value=0,
                max_value=50,
                value=20,
                step=5,
                help="Percentage discount offered in the campaign"
            )
            
            campaign_budget = st.number_input(
                "Campaign Budget (₹)",
                min_value=50000,
                max_value=2000000,
                value=200000,
                step=50000,
                help="Total budget for the campaign"
            )
            
            campaign_duration = st.slider(
                "Campaign Duration (days)",
                min_value=3,
                max_value=30,
                value=7,
                help="How long the campaign will run"
            )
            
            channel = st.multiselect(
                "Marketing Channels",
                ["Email", "Push Notification", "SMS", "In-App Banner", "Social Media"],
                default=["Email", "Push Notification"]
            )
            
            simulate_button = st.button("🚀 Run Simulation", type="primary", use_container_width=True)
        
        with col2:
            st.markdown("### Predicted Impact")

            if simulate_button or 'campaign_simulated' not in st.session_state:
                # Determine target audience size
                if target_segment == "All Customers":
                    target_size = len(users_df)
                elif target_segment == "At-Risk":
                    target_size = len(churn_predictions[churn_predictions['risk_level'] == 'High'])
                elif target_segment == "Champions":
                    target_size = int(len(users_df) * 0.15)
                elif target_segment == "Lost":
                    target_size = int(len(users_df) * 0.20)
                elif target_segment == "Loyal":
                    target_size = int(len(users_df) * 0.25)
                else:
                    target_size = int(len(users_df) * 0.10)
                
                reach_rate = 0.4 + (len(channel) * 0.1)
                reach = int(target_size * reach_rate)
                
                base_conversion = {
                    "Win-back Campaign": 0.15,
                    "Loyalty Program": 0.25,
                    "First Order Discount": 0.35,
                    "Referral Program": 0.20,
                    "Flash Sale": 0.40
                }[campaign_type]
                
                conversion_boost = (discount_pct / 50) * 0.15
                conversion_rate = min(base_conversion + conversion_boost, 0.70)
                
                conversions = int(reach * conversion_rate)
                
                avg_order_value_discounted = baseline_aov * (1 - discount_pct / 100)
                
                total_revenue = conversions * avg_order_value_discounted * campaign_duration / 7
                
                cost_per_reach = campaign_budget / reach if reach > 0 else 0
                total_cost = campaign_budget
                
                discount_cost = conversions * baseline_aov * (discount_pct / 100) * campaign_duration / 7
                total_cost_with_discount = total_cost + discount_cost
                
                net_revenue = total_revenue - total_cost_with_discount
                roi = (net_revenue / total_cost_with_discount * 100) if total_cost_with_discount > 0 else 0
                
                if campaign_type == "Win-back Campaign":
                    retention_impact = conversions * 0.30
                elif campaign_type == "Loyalty Program":
                    retention_impact = conversions * 0.60
                else:
                    retention_impact = conversions * 0.40
                
                st.session_state['campaign_simulated'] = True
                st.session_state['campaign_results'] = {
                    'reach': reach,
                    'conversions': conversions,
                    'conversion_rate': conversion_rate * 100,
                    'total_revenue': total_revenue,
                    'total_cost': total_cost_with_discount,
                    'net_revenue': net_revenue,
                    'roi': roi,
                    'retention_impact': retention_impact,
                    'avg_order_value': avg_order_value_discounted,
                    'target_size': target_size
                }
            
            if 'campaign_simulated' in st.session_state:
                results = st.session_state['campaign_results']
                
                metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
                
                with metric_col1:
                    st.metric("Reach", f"{results['reach']:,}")
                
                with metric_col2:
                    st.metric("Conversions", f"{results['conversions']:,}", 
                             delta=f"{results['conversion_rate']:.1f}% conv rate")
                
                with metric_col3:
                    st.metric("Total Revenue", f"₹{results['total_revenue']:,.0f}")
                
                with metric_col4:
                    roi_color = "normal" if results['roi'] > 0 else "inverse"
                    st.metric("ROI", f"{results['roi']:.1f}%", delta=f"₹{results['net_revenue']:,.0f}", delta_color=roi_color)
                
                st.markdown("---")
                
                st.markdown("#### 📊 Campaign Breakdown")
                
                breakdown_col1, breakdown_col2 = st.columns(2)
                
                with breakdown_col1:
                    st.markdown("**Cost Analysis**")
                    cost_data = pd.DataFrame({
                        'Component': ['Campaign Budget', 'Discount Cost', 'Total Cost'],
                        'Amount': [
                            results['total_cost'] - (results['conversions'] * baseline_aov * (discount_pct / 100) * campaign_duration / 7),
                            results['conversions'] * baseline_aov * (discount_pct / 100) * campaign_duration / 7,
                            results['total_cost']
                        ]
                    })
                    cost_data['Amount'] = cost_data['Amount'].apply(lambda x: f"₹{x:,.0f}")
                    st.dataframe(cost_data, use_container_width=True, hide_index=True)
                
                with breakdown_col2:
                    st.markdown("**Revenue Projection**")
                    revenue_data = pd.DataFrame({
                        'Metric': ['Gross Revenue', 'Total Cost', 'Net Revenue', 'ROI %'],
                        'Value': [
                            f"₹{results['total_revenue']:,.0f}",
                            f"₹{results['total_cost']:,.0f}",
                            f"₹{results['net_revenue']:,.0f}",
                            f"{results['roi']:.1f}%"
                        ]
                    })
                    st.dataframe(revenue_data, use_container_width=True, hide_index=True)
                
                st.markdown("---")
                
                st.markdown("#### 📈 Campaign Funnel")
                
                funnel_data = pd.DataFrame({
                    'Stage': ['Target Audience', 'Reached', 'Converted', 'Retained'],
                    'Count': [
                        results['target_size'],
                        results['reach'],
                        results['conversions'],
                        int(results['retention_impact'])
                    ]
                })
                
                fig = go.Figure(go.Funnel(
                    y=funnel_data['Stage'],
                    x=funnel_data['Count'],
                    textposition="inside",
                    textinfo="value+percent initial",
                    marker={"color": ["#3498db", "#2ecc71", "#f39c12", "#e74c3c"]},
                ))
                
                fig.update_layout(title="Campaign Conversion Funnel", height=400)
                st.plotly_chart(fig, use_container_width=True)
                
                st.markdown("---")
                
                if results['roi'] > 200:
                    st.success(f"""
                    **✅ HIGHLY RECOMMENDED**
                    
                    This campaign shows excellent ROI of {results['roi']:.1f}%. 
                    
                    **Next Steps:**
                    - Launch immediately
                    - Consider increasing budget by 50%
                    - A/B test different messaging
                    - Scale to other segments after validation
                    """)
                elif results['roi'] > 100:
                    st.info(f"""
                    **💡 GOOD POTENTIAL**
                    
                    Campaign ROI of {results['roi']:.1f}% is positive and worthwhile.
                    
                    **Optimization Suggestions:**
                    - Test higher discount to improve conversion
                    - Add more channels to increase reach
                    - Extend duration to maximize impact
                    """)
                elif results['roi'] > 0:
                    st.warning(f"""
                    **⚠️ MARGINAL ROI**
                    
                    Campaign ROI of {results['roi']:.1f}% is low but positive.
                    
                    **Consider:**
                    - Reduce discount percentage to improve margins
                    - Target smaller, high-value segment
                    - Lower campaign budget
                    """)
                else:
                    st.error(f"""
                    **❌ NOT RECOMMENDED**
                    
                    Negative ROI of {results['roi']:.1f}% - campaign will lose money.
                    
                    **Recommendations:**
                    - Significantly reduce discount
                    - Choose different target segment
                    - Lower campaign budget
                    - Consider alternative campaign type
                    """)
    
    with tab2:
        st.subheader("Pricing Strategy Simulator")
        st.markdown("Analyze the impact of pricing changes on order volume and revenue.")
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown("### Pricing Parameters")
            
            price_change = st.slider(
                "Price Change (%)",
                min_value=-50,
                max_value=50,
                value=0,
                step=5,
                help="Positive = price increase, Negative = price decrease"
            )
            
            delivery_fee_change = st.slider(
                "Delivery Fee Change (₹)",
                min_value=-50,
                max_value=50,
                value=0,
                step=5,
                help="Change in delivery fee"
            )
            
            surge_pricing = st.checkbox("Enable Surge Pricing (Peak Hours)", value=False)
            
            min_order_value = st.number_input(
                "Minimum Order Value (₹)",
                min_value=0,
                max_value=500,
                value=99,
                step=10,
                help="Minimum order value for free delivery"
            )
            
            pricing_button = st.button("📊 Calculate Impact", type="primary", use_container_width=True)
        
        with col2:
            st.markdown("### Predicted Impact")
            
            if pricing_button or 'pricing_simulated' not in st.session_state:
                elasticity = -1.3
                
                if price_change != 0:
                    volume_change_pct = elasticity * price_change
                else:
                    volume_change_pct = 0
                
                if delivery_fee_change != 0:
                    delivery_elasticity = -0.8
                    volume_change_from_delivery = delivery_elasticity * (delivery_fee_change / 30) * 100
                    volume_change_pct += volume_change_from_delivery
                
                if surge_pricing:
                    surge_volume_impact = -5
                    surge_revenue_boost = 15
                else:
                    surge_volume_impact = 0
                    surge_revenue_boost = 0
                
                total_volume_change = volume_change_pct + surge_volume_impact
                
                new_daily_orders = baseline_daily_orders * (1 + total_volume_change / 100)
                new_aov = baseline_aov * (1 + price_change / 100)
                
                baseline_monthly_revenue = baseline_daily_orders * baseline_aov * 30
                new_monthly_revenue = new_daily_orders * new_aov * 30 * (1 + surge_revenue_boost / 100)
                
                revenue_change = new_monthly_revenue - baseline_monthly_revenue
                revenue_change_pct = (revenue_change / baseline_monthly_revenue * 100) if baseline_monthly_revenue > 0 else 0
                
                if price_change > 20:
                    satisfaction_impact = "Significant Negative Impact"
                    satisfaction_color = "🔴"
                elif price_change > 10:
                    satisfaction_impact = "Moderate Negative Impact"
                    satisfaction_color = "🟠"
                elif price_change > 0:
                    satisfaction_impact = "Minor Negative Impact"
                    satisfaction_color = "🟡"
                elif price_change < -10:
                    satisfaction_impact = "Positive Impact"
                    satisfaction_color = "🟢"
                else:
                    satisfaction_impact = "Neutral"
                    satisfaction_color = "⚪"
                
                st.session_state['pricing_simulated'] = True
                st.session_state['pricing_results'] = {
                    'new_daily_orders': new_daily_orders,
                    'new_aov': new_aov,
                    'new_monthly_revenue': new_monthly_revenue,
                    'revenue_change': revenue_change,
                    'revenue_change_pct': revenue_change_pct,
                    'volume_change_pct': total_volume_change,
                    'satisfaction_impact': satisfaction_impact,
                    'satisfaction_color': satisfaction_color
                }
            
            if 'pricing_simulated' in st.session_state:
                results = st.session_state['pricing_results']
                
                metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
                
                with metric_col1:
                    st.metric(
                        "Daily Orders",
                        f"{results['new_daily_orders']:.0f}",
                        delta=f"{results['volume_change_pct']:.1f}%"
                    )
                
                with metric_col2:
                    st.metric(
                        "Avg Order Value",
                        f"₹{results['new_aov']:.0f}",
                        delta=f"{price_change}%"
                    )
                
                with metric_col3:
                    st.metric(
                        "Monthly Revenue",
                        f"₹{results['new_monthly_revenue']/1000:.0f}K",
                        delta=f"₹{results['revenue_change']/1000:.0f}K"
                    )
                
                with metric_col4:
                    st.metric(
                        "Revenue Change",
                        f"{results['revenue_change_pct']:.1f}%"
                    )
                
                st.markdown("---")
                
                st.markdown("#### 📊 Comparison")
                
                comparison_data = pd.DataFrame({
                    'Metric': ['Daily Orders', 'Avg Order Value', 'Daily Revenue'],
                    'Current': [
                        baseline_daily_orders,
                        baseline_aov,
                        baseline_daily_orders * baseline_aov
                    ],
                    'Projected': [
                        results['new_daily_orders'],
                        results['new_aov'],
                        results['new_daily_orders'] * results['new_aov']
                    ]
                })
                
                fig = go.Figure(data=[
                    go.Bar(name='Current', x=comparison_data['Metric'], y=comparison_data['Current'], marker_color='#3498db'),
                    go.Bar(name='Projected', x=comparison_data['Metric'], y=comparison_data['Projected'], marker_color='#2ecc71')
                ])
                
                fig.update_layout(barmode='group', title='Current vs Projected Metrics', height=400)
                st.plotly_chart(fig, use_container_width=True)
                
                st.markdown("---")
                
                st.markdown("#### 😊 Customer Satisfaction Impact")
                st.markdown(f"{results['satisfaction_color']} **{results['satisfaction_impact']}**")
                
                if price_change > 15:
                    st.warning("""
                    **⚠️ Warning:** Price increase above 15% may lead to:
                    - Increased customer churn
                    - Negative reviews
                    - Switch to competitors
                    - Consider gradual price changes instead
                    """)
                
                st.markdown("---")
                st.markdown("#### 💡 Recommendations")
                
                if results['revenue_change_pct'] > 10:
                    st.success(f"""
                    **✅ STRONG POSITIVE IMPACT**
                    
                    Revenue projected to increase by {results['revenue_change_pct']:.1f}%.
                    
                    **Implementation Plan:**
                    - Roll out gradually over 2-3 weeks
                    - Monitor customer feedback closely
                    - Prepare retention campaigns for at-risk customers
                    - Communicate value additions to justify price
                    """)
                elif results['revenue_change_pct'] > 0:
                    st.info(f"""
                    **💡 POSITIVE IMPACT**
                    
                    Moderate revenue increase of {results['revenue_change_pct']:.1f}%.
                    
                    **Suggestions:**
                    - A/B test with 20% of users first
                    - Bundle with loyalty rewards
                    - Offer grandfathered pricing to long-term customers
                    """)
                elif results['revenue_change_pct'] > -5:
                    st.warning(f"""
                    **⚠️ MINOR NEGATIVE IMPACT**
                    
                    Small revenue decline of {results['revenue_change_pct']:.1f}%.
                    
                    **Consider:**
                    - Reduce price change magnitude
                    - Focus on value-added services
                    - Improve service quality to justify pricing
                    """)
                else:
                    st.error(f"""
                    **❌ SIGNIFICANT NEGATIVE IMPACT**
                    
                    Revenue projected to drop by {results['revenue_change_pct']:.1f}%.
                    
                    **Not Recommended:**
                    - This pricing strategy will hurt the business
                    - Consider alternative approaches
                    - Focus on increasing order frequency instead
                    """)
    
    with tab3:
        st.subheader("Operations Optimization Simulator")
        st.markdown("Simulate operational improvements and their impact on SLA and customer satisfaction.")
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown("### Operational Parameters")
            
            delivery_partners = st.slider(
                "Additional Delivery Partners (%)",
                min_value=0,
                max_value=100,
                value=20,
                step=10,
                help="Percentage increase in delivery fleet"
            )
            
            partner_training = st.checkbox("Implement Partner Training Program", value=False)
            
            restaurant_optimization = st.slider(
                "Restaurant Prep Time Reduction (%)",
                min_value=0,
                max_value=50,
                value=15,
                step=5,
                help="Expected reduction in food preparation time"
            )
            
            route_optimization = st.checkbox("Deploy AI Route Optimization", value=False)
            
            problem_zones = st.multiselect(
                "Focus on Problem Zones",
                ["Whitefield", "Electronic City", "Marathahalli", "Yelahanka"],
                default=["Whitefield", "Electronic City"]
            )
            
            investment = st.number_input(
                "Monthly Investment (₹)",
                min_value=100000,
                max_value=5000000,
                value=500000,
                step=100000,
                help="Investment in operational improvements"
            )
            
            ops_button = st.button("⚙️ Simulate Impact", type="primary", use_container_width=True)
        
        with col2:
            st.markdown("### Projected Improvements")
            
            if ops_button or 'ops_simulated' not in st.session_state:
                sla_improvement = 0
                
                if delivery_partners > 0:
                    sla_improvement += (delivery_partners / 100) * 8
                
                if partner_training:
                    sla_improvement += 3
                
                if restaurant_optimization > 0:
                    sla_improvement += (restaurant_optimization / 100) * 10
                
                if route_optimization:
                    sla_improvement += 5
                
                sla_improvement += len(problem_zones) * 1.5
                
                new_sla = min(baseline_sla + sla_improvement, 92)
                
                satisfaction_improvement = sla_improvement * 0.8
                
                order_volume_increase = sla_improvement * 0.3
                
                cost_reduction = (delivery_partners / 100) * 5 + (restaurant_optimization / 100) * 3
                if route_optimization:
                    cost_reduction += 8
                
                monthly_orders = baseline_daily_orders * 30
                additional_orders = monthly_orders * (order_volume_increase / 100)
                additional_revenue = additional_orders * baseline_aov
                
                cost_per_delivery = 40
                monthly_cost_savings = monthly_orders * cost_per_delivery * (cost_reduction / 100)
                
                total_monthly_benefit = additional_revenue + monthly_cost_savings
                monthly_roi = ((total_monthly_benefit - investment) / investment * 100) if investment > 0 else 0
                
                payback_months = investment / total_monthly_benefit if total_monthly_benefit > 0 else 999
                
                st.session_state['ops_simulated'] = True
                st.session_state['ops_results'] = {
                    'new_sla': new_sla,
                    'sla_improvement': sla_improvement,
                    'satisfaction_improvement': satisfaction_improvement,
                    'order_volume_increase': order_volume_increase,
                    'cost_reduction': cost_reduction,
                    'additional_revenue': additional_revenue,
                    'cost_savings': monthly_cost_savings,
                    'total_benefit': total_monthly_benefit,
                    'monthly_roi': monthly_roi,
                    'payback_months': payback_months
                }
            
            if 'ops_simulated' in st.session_state:
                results = st.session_state['ops_results']
                
                metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
                
                with metric_col1:
                    st.metric(
                        "New SLA Rate",
                        f"{results['new_sla']:.1f}%",
                        delta=f"+{results['sla_improvement']:.1f}%"
                    )
                
                with metric_col2:
                    st.metric(
                        "Order Volume",
                        f"+{results['order_volume_increase']:.1f}%",
                        delta="More orders"
                    )
                
                with metric_col3:
                    st.metric(
                        "Cost Reduction",
                        f"{results['cost_reduction']:.1f}%",
                        delta="Per delivery"
                    )
                
                with metric_col4:
                    st.metric(
                        "Monthly ROI",
                        f"{results['monthly_roi']:.0f}%",
                        delta=f"₹{results['total_benefit']:,.0f}"
                    )
                
                st.markdown("---")
                
                st.markdown("#### 💰 Financial Impact")
                
                breakdown_col1, breakdown_col2 = st.columns(2)
                
                with breakdown_col1:
                    st.markdown("**Revenue Impact**")
                    revenue_breakdown = pd.DataFrame({
                        'Source': ['Additional Orders', 'Cost Savings', 'Total Monthly Benefit'],
                        'Amount': [
                            f"₹{results['additional_revenue']:,.0f}",
                            f"₹{results['cost_savings']:,.0f}",
                            f"₹{results['total_benefit']:,.0f}"
                        ]
                    })
                    st.dataframe(revenue_breakdown, use_container_width=True, hide_index=True)
                
                with breakdown_col2:
                    st.markdown("**Investment Analysis**")
                    investment_data = pd.DataFrame({
                        'Metric': ['Monthly Investment', 'Monthly Benefit', 'Net Gain', 'Payback Period'],
                        'Value': [
                            f"₹{investment:,.0f}",
                            f"₹{results['total_benefit']:,.0f}",
                            f"₹{results['total_benefit'] - investment:,.0f}",
                            f"{results['payback_months']:.1f} months"
                        ]
                    })
                    st.dataframe(investment_data, use_container_width=True, hide_index=True)
                
                st.markdown("---")
                
                st.markdown("#### 📈 SLA Improvement Timeline")
                
                months = ['Current', 'Month 1', 'Month 2', 'Month 3', 'Month 6', 'Target']
                sla_progress = [
                    baseline_sla,
                    baseline_sla + (results['sla_improvement'] * 0.3),
                    baseline_sla + (results['sla_improvement'] * 0.5),
                    baseline_sla + (results['sla_improvement'] * 0.7),
                    baseline_sla + (results['sla_improvement'] * 0.9),
                    results['new_sla']
                ]
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=months,
                    y=sla_progress,
                    mode='lines+markers',
                    name='SLA Rate',
                    line=dict(color='#2ecc71', width=3),
                    marker=dict(size=10)
                ))
                fig.add_hline(y=85, line_dash="dash", line_color="orange", annotation_text="Target: 85%")
                fig.update_layout(
                    title='Projected SLA Improvement Over Time',
                    xaxis_title='Timeline',
                    yaxis_title='SLA Compliance (%)',
                    height=400,
                    yaxis=dict(range=[60, 95])
                )
                st.plotly_chart(fig, use_container_width=True)
                
                st.markdown("---")
                
                if results['monthly_roi'] > 100:
                    st.success(f"""
                    **✅ HIGHLY RECOMMENDED INVESTMENT**
                    
                    ROI of {results['monthly_roi']:.0f}% with payback in {results['payback_months']:.1f} months.
                    
                    **Implementation Roadmap:**
                    - **Week 1-2:** Onboard additional delivery partners
                    - **Week 3-4:** Deploy training program
                    - **Month 2:** Implement restaurant optimizations
                    - **Month 3:** Roll out AI route optimization
                    
                    **Expected Outcomes:**
                    - SLA improvement to {results['new_sla']:.1f}%
                    - {results['order_volume_increase']:.1f}% increase in orders
                    - ₹{results['total_benefit']:,.0f} monthly benefit
                    """)
                elif results['monthly_roi'] > 50:
                    st.info(f"""
                    **💡 GOOD INVESTMENT**
                    
                    Positive ROI of {results['monthly_roi']:.0f}% with {results['payback_months']:.1f} month payback.
                    
                    **Suggestions:**
                    - Prioritize highest-impact initiatives first
                    - Phase implementation to reduce upfront cost
                    - Monitor progress monthly and adjust
                    """)
                elif results['monthly_roi'] > 0:
                    st.warning(f"""
                    **⚠️ MARGINAL INVESTMENT**
                    
                    ROI of {results['monthly_roi']:.0f}% is positive but low.
                    
                    **Consider:**
                    - Reduce investment amount
                    - Focus on 1-2 high-impact initiatives
                    - Extend timeline for better economics
                    """)
                else:
                    st.error(f"""
                    **❌ NOT RECOMMENDED**
                    
                    Negative ROI - investment exceeds benefits.
                    
                    **Alternatives:**
                    - Reduce investment significantly
                    - Focus on free/low-cost improvements first
                    - Revisit after achieving baseline improvements
                    """)
    
    with tab4:
        st.subheader("Growth Projection Simulator")
        st.markdown("Project future growth based on different strategic scenarios.")
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown("### Growth Parameters")
            
            growth_strategy = st.selectbox(
                "Primary Growth Strategy",
                ["Aggressive Expansion", "Steady Growth", "Conservative Recovery", "Market Domination"]
            )
            
            marketing_spend = st.slider(
                "Monthly Marketing Spend (₹)",
                min_value=500000,
                max_value=10000000,
                value=2000000,
                step=500000
            )
            
            new_restaurant_partners = st.slider(
                "New Restaurant Partnerships/Month",
                min_value=5,
                max_value=100,
                value=25,
                step=5
            )
            
            service_expansion = st.multiselect(
                "Service Expansions",
                ["Cloud Kitchens", "Grocery Delivery", "Premium Dining", "Subscription Plans"],
                default=["Cloud Kitchens"]
            )
            
            competitor_intensity = st.select_slider(
                "Competitive Intensity",
                options=["Low", "Medium", "High", "Very High"],
                value="Medium"
            )
            
            projection_months = st.slider(
                "Projection Period (months)",
                min_value=3,
                max_value=24,
                value=12,
                step=3
            )
            
            growth_button = st.button("🚀 Project Growth", type="primary", use_container_width=True)
        
        with col2:
            st.markdown("### Growth Projections")
            
            if growth_button or 'growth_simulated' not in st.session_state:
                strategy_growth_rates = {
                    "Aggressive Expansion": 0.12,
                    "Steady Growth": 0.06,
                    "Conservative Recovery": 0.03,
                    "Market Domination": 0.15
                }
                
                base_growth_rate = strategy_growth_rates[growth_strategy]
                
                marketing_boost = np.log1p(marketing_spend / 1000000) * 0.02
                
                partner_boost = (new_restaurant_partners / 50) * 0.03
                
                expansion_boost = len(service_expansion) * 0.02
                
                competition_impact = {
                    "Low": 0,
                    "Medium": -0.01,
                    "High": -0.03,
                    "Very High": -0.05
                }[competitor_intensity]
                
                total_growth_rate = base_growth_rate + marketing_boost + partner_boost + expansion_boost + competition_impact
                total_growth_rate = max(total_growth_rate, 0.01)
                
                current_monthly_orders = baseline_daily_orders * 30
                current_monthly_revenue = baseline_aov * current_monthly_orders
                current_customers = len(users_df[users_df['total_orders'] > 0])
                
                months = list(range(projection_months + 1))
                projected_orders = []
                projected_revenue = []
                projected_customers = []
                
                for month in months:
                    growth_factor = (1 + total_growth_rate) ** month
                    projected_orders.append(current_monthly_orders * growth_factor)
                    projected_revenue.append(current_monthly_revenue * growth_factor)
                    projected_customers.append(current_customers * growth_factor)
                
                final_orders = projected_orders[-1]
                final_revenue = projected_revenue[-1]
                final_customers = projected_customers[-1]
                
                total_revenue_period = sum(projected_revenue)
                total_investment = marketing_spend * projection_months
                net_profit = total_revenue_period * 0.15 - total_investment
                
                st.session_state['growth_simulated'] = True
                st.session_state['growth_results'] = {
                    'months': months,
                    'projected_orders': projected_orders,
                    'projected_revenue': projected_revenue,
                    'projected_customers': projected_customers,
                    'growth_rate': total_growth_rate * 100,
                    'final_orders': final_orders,
                    'final_revenue': final_revenue,
                    'final_customers': final_customers,
                    'total_revenue': total_revenue_period,
                    'total_investment': total_investment,
                    'net_profit': net_profit
                }
            
            if 'growth_simulated' in st.session_state:
                results = st.session_state['growth_results']
                
                current_monthly_orders = baseline_daily_orders * 30
                current_monthly_revenue = baseline_aov * current_monthly_orders
                
                metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
                
                with metric_col1:
                    st.metric(
                        f"Orders (Month {projection_months})",
                        f"{results['final_orders']:,.0f}",
                        delta=f"+{(results['final_orders'] - current_monthly_orders)/current_monthly_orders*100:.0f}%"
                    )
                
                with metric_col2:
                    st.metric(
                        f"Revenue (Month {projection_months})",
                        f"₹{results['final_revenue']/1000000:.1f}M",
                        delta=f"+{(results['final_revenue'] - current_monthly_revenue)/current_monthly_revenue*100:.0f}%"
                    )
                
                with metric_col3:
                    st.metric(
                        "Monthly Growth Rate",
                        f"{results['growth_rate']:.1f}%"
                    )
                
                with metric_col4:
                    st.metric(
                        "Net Profit",
                        f"₹{results['net_profit']/1000000:.1f}M"
                    )
                
                st.markdown("---")
                
                st.markdown("#### 📈 Growth Trajectory")
                
                fig = go.Figure()
                
                fig.add_trace(go.Scatter(
                    x=results['months'],
                    y=results['projected_orders'],
                    mode='lines+markers',
                    name='Monthly Orders',
                    line=dict(color='#3498db', width=3)
                ))
                
                fig.add_trace(go.Scatter(
                    x=results['months'],
                    y=[r/1000 for r in results['projected_revenue']],
                    mode='lines+markers',
                    name='Monthly Revenue (₹K)',
                    line=dict(color='#2ecc71', width=3),
                    yaxis='y2'
                ))
                
                fig.update_layout(
                    title=f'{projection_months}-Month Growth Projection',
                    xaxis_title='Month',
                    yaxis_title='Monthly Orders',
                    yaxis2=dict(
                        title='Monthly Revenue (₹K)',
                        overlaying='y',
                        side='right'
                    ),
                    height=450,
                    hovermode='x unified'
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                st.markdown("---")
                
                st.markdown("#### 🎯 Projected Milestones")
                
                milestones_data = []
                for month in [3, 6, 12, 18, 24]:
                    if month <= projection_months:
                        idx = month
                        milestones_data.append({
                            'Milestone': f'Month {month}',
                            'Orders': f"{results['projected_orders'][idx]:,.0f}",
                            'Revenue': f"₹{results['projected_revenue'][idx]/1000000:.1f}M",
                            'Customers': f"{results['projected_customers'][idx]:,.0f}"
                        })
                
                if milestones_data:
                    milestones_df = pd.DataFrame(milestones_data)
                    st.dataframe(milestones_df, use_container_width=True, hide_index=True)
                
                st.markdown("---")
                
                st.markdown("#### 💰 Financial Summary")
                
                financial_col1, financial_col2 = st.columns(2)
                
                with financial_col1:
                    st.markdown("**Period Totals**")
                    totals_data = pd.DataFrame({
                        'Metric': [
                            'Total Revenue',
                            'Total Investment',
                            'Gross Profit (15% margin)',
                            'Net Profit',
                            'ROI'
                        ],
                        'Value': [
                            f"₹{results['total_revenue']/1000000:.1f}M",
                            f"₹{results['total_investment']/1000000:.1f}M",
                            f"₹{results['total_revenue'] * 0.15/1000000:.1f}M",
                            f"₹{results['net_profit']/1000000:.1f}M",
                            f"{(results['net_profit']/results['total_investment']*100):.0f}%"
                        ]
                    })
                    st.dataframe(totals_data, use_container_width=True, hide_index=True)
                
                with financial_col2:
                    st.markdown("**Key Metrics**")
                    
                    cagr = ((results['final_revenue'] / current_monthly_revenue) ** (1/projection_months) - 1) * 100
                    current_customers = len(users_df[users_df['total_orders'] > 0])
                    
                    metrics_data = pd.DataFrame({
                        'Metric': [
                            'Monthly Growth Rate',
                            'CAGR (Annualized)',
                            'Customer Growth',
                            'Market Penetration',
                            'Avg Order Value'
                        ],
                        'Value': [
                            f"{results['growth_rate']:.1f}%",
                            f"{cagr * 12:.1f}%",
                            f"{((results['final_customers'] - current_customers)/current_customers*100):.0f}%",
                            f"{(results['final_customers']/1000000*100):.2f}% of 10M market",
                            f"₹{baseline_aov:.0f}"
                        ]
                    })
                    st.dataframe(metrics_data, use_container_width=True, hide_index=True)
                
                st.markdown("---")
                
                st.markdown("#### 🎯 Strategic Insights")
                
                if results['growth_rate'] > 10:
                    st.success(f"""
                    **🚀 HYPER-GROWTH TRAJECTORY**
                    
                    {results['growth_rate']:.1f}% monthly growth rate indicates aggressive expansion.
                    
                    **Key Focus Areas:**
                    - **Infrastructure:** Scale delivery fleet by {projection_months * 10}% to handle {results['final_orders']:,.0f} monthly orders
                    - **Partnerships:** Onboard {new_restaurant_partners * projection_months:,.0f} restaurant partners
                    - **Technology:** Invest in automation to manage scale
                    - **Capital:** Will need ₹{results['total_investment']/1000000:.0f}M+ in funding
                    
                    **Risks:**
                    - Operational complexity at scale
                    - Quality control challenges
                    - Increased competition response
                    - Cash flow management critical
                    
                    **Opportunities:**
                    - Market leadership position
                    - Strong network effects
                    - Negotiating power with partners
                    - Premium service tiers
                    """)
                elif results['growth_rate'] > 5:
                    st.info(f"""
                    **📈 HEALTHY GROWTH**
                    
                    {results['growth_rate']:.1f}% monthly growth is sustainable and profitable.
                    
                    **Recommendations:**
                    - Focus on unit economics and profitability
                    - Build strong retention programs
                    - Expand geographically to new zones
                    - Introduce premium services
                    
                    **Timeline to Key Milestones:**
                    - 100K monthly orders: ~{int(np.log(100000/current_monthly_orders) / np.log(1 + results['growth_rate']/100))} months
                    - 2x revenue: ~{int(np.log(2) / np.log(1 + results['growth_rate']/100))} months
                    - Break-even: Month {int(results['total_investment']/(results['total_revenue']/projection_months * 0.15)) if results['total_revenue'] > 0 else 999}
                    """)
                elif results['growth_rate'] > 2:
                    st.warning(f"""
                    **⚠️ SLOW GROWTH**
                    
                    {results['growth_rate']:.1f}% growth may not be sufficient for recovery.
                    
                    **Action Items:**
                    - Increase marketing spend by 50%
                    - Launch aggressive customer acquisition campaigns
                    - Consider promotions and discounts
                    - Expand service offerings faster
                    - Analyze competitive positioning
                    
                    **Risk:** May take {int(np.log(2) / np.log(1 + results['growth_rate']/100))} months to double revenue
                    """)
                else:
                    st.error(f"""
                    **🔴 CRITICAL: INSUFFICIENT GROWTH**
                    
                    {results['growth_rate']:.1f}% growth rate is too low for recovery.
                    
                    **Immediate Actions Required:**
                    - Revisit growth strategy fundamentally
                    - Significantly increase marketing investment
                    - Launch disruptive promotional campaigns
                    - Consider strategic partnerships or M&A
                    - Pivot service model if necessary
                    """)
                
                st.markdown("---")
                
                st.markdown("#### 🔄 Compare Growth Scenarios")
                
                scenarios = {
                    'Conservative': 0.03,
                    'Current Plan': results['growth_rate'] / 100,
                    'Aggressive': 0.10,
                    'Hyper-Growth': 0.15
                }
                
                scenario_comparison = []
                for scenario_name, rate in scenarios.items():
                    final_revenue_scenario = current_monthly_revenue * ((1 + rate) ** projection_months)
                    total_revenue_scenario = sum([current_monthly_revenue * ((1 + rate) ** m) for m in range(projection_months + 1)])
                    net_profit_scenario = total_revenue_scenario * 0.15 - (marketing_spend * projection_months)
                    
                    scenario_comparison.append({
                        'Scenario': scenario_name,
                        'Growth Rate': f"{rate*100:.1f}%",
                        f'Final Revenue (M{projection_months})': f"₹{final_revenue_scenario/1000000:.1f}M",
                        'Total Revenue': f"₹{total_revenue_scenario/1000000:.1f}M",
                        'Net Profit': f"₹{net_profit_scenario/1000000:.1f}M"
                    })
                
                scenario_df = pd.DataFrame(scenario_comparison)
                
                def highlight_current(row):
                    if row['Scenario'] == 'Current Plan':
                        return ['background-color: #d4edda'] * len(row)
                    return [''] * len(row)
                
                styled_scenario = scenario_df.style.apply(highlight_current, axis=1)
                st.dataframe(styled_scenario, use_container_width=True, hide_index=True)
                
                st.markdown("---")
                
                st.markdown("#### 📥 Export Projections")
                
                export_data = pd.DataFrame({
                    'Month': results['months'],
                    'Projected_Orders': results['projected_orders'],
                    'Projected_Revenue': results['projected_revenue'],
                    'Projected_Customers': results['projected_customers']
                })
                
                csv = export_data.to_csv(index=False)
                st.download_button(
                    "Download Growth Projections (CSV)",
                    data=csv,
                    file_name=f"growth_projections_{projection_months}months.csv",
                    mime="text/csv"
                )

except FileNotFoundError as e:
    st.error(f"❌ Required files not found: {str(e)}")
    st.info("""
    **Steps to fix:**
    1. Generate data: `python scripts/generate_all_data.py`
    2. Train ML models: `python scripts/train_ml_models.py`
    3. Refresh this page
    """)
except Exception as e:
    st.error(f"❌ Error: {str(e)}")
    import traceback
    with st.expander("Show Error Details"):
        st.code(traceback.format_exc())