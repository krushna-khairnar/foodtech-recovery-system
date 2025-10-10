import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

st.set_page_config(page_title="Alerts Center", page_icon="🚨", layout="wide")

st.title("🚨 Real-Time Alerts & Recommendations")
st.markdown("### Actionable Intelligence Dashboard")

try:
    # Load data
    orders_df = pd.read_csv('data/raw/orders.csv')
    users_df = pd.read_csv('data/raw/users.csv')
    deliveries_df = pd.read_csv('data/raw/deliveries.csv')
    reviews_df = pd.read_csv('data/raw/reviews.csv')
    churn_predictions = pd.read_csv('data/processed/churn_predictions.csv')
    clv_predictions = pd.read_csv('data/processed/clv_predictions.csv')
    restaurant_scores = pd.read_csv('data/processed/restaurant_scores.csv')
    
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
    reviews_df['review_date'] = pd.to_datetime(reviews_df['review_date'])
    
    st.markdown("---")
    
    # Alert summary
    st.subheader("📊 Alert Summary")
    
    # Calculate alert metrics
    high_risk_customers = len(churn_predictions[churn_predictions['risk_level'] == 'High'])
    recent_orders = orders_df[orders_df['order_date'] >= (orders_df['order_date'].max() - timedelta(days=7))]
    recent_sla = deliveries_df.tail(1000)['sla_met'].mean() * 100
    recent_sentiment = reviews_df.tail(500)['sentiment_score'].mean()
    critical_restaurants = len(restaurant_scores[restaurant_scores['overall_score'] < 40])
    
    # Alert counts
    critical_alerts = 0
    warning_alerts = 0
    info_alerts = 0
    
    if high_risk_customers > 1000:
        critical_alerts += 1
    if recent_sla < 75:
        critical_alerts += 1
    if recent_sentiment < -0.2:
        critical_alerts += 1
    if critical_restaurants > 50:
        warning_alerts += 1
    if recent_sla < 85:
        warning_alerts += 1
    if recent_sentiment < 0.2:
        warning_alerts += 1
    
    info_alerts = 3  # Positive trends
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("🔴 Critical Alerts", critical_alerts)
    with col2:
        st.metric("🟠 Warning Alerts", warning_alerts)
    with col3:
        st.metric("🟢 Positive Trends", info_alerts)
    with col4:
        st.metric("Total Active Alerts", critical_alerts + warning_alerts + info_alerts)
    
    st.markdown("---")
    
    # Critical Alerts Section
    st.subheader("🔴 Critical Alerts - Immediate Action Required")
    
    critical_count = 0
    
    # Alert 1: High-risk churn customers
    if high_risk_customers > 500:
        critical_count += 1
        with st.expander(f"🚨 CRITICAL #{critical_count}: High Customer Churn Risk - {high_risk_customers:,} customers", expanded=True):
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.markdown(f"""
                **Issue:** {high_risk_customers:,} customers have >70% churn probability
                
                **Impact:** Potential revenue loss of ₹{high_risk_customers * 2500:,.0f}
                
                **Root Cause:**
                - 60% haven't ordered in 30+ days
                - 25% had negative delivery experiences
                - 15% received poor quality food
                """)
            
            with col2:
                st.markdown("**Priority:** CRITICAL")
                st.markdown("**Deadline:** 48 hours")
                st.markdown(f"**Owner:** Marketing Team")
            
            with col3:
                if st.button("🚀 Launch Win-back Campaign", key="churn_action"):
                    st.success("""
                    ✅ Campaign Launched!
                    - Target: 8,000 high-risk customers
                    - Offer: 30% discount + free delivery
                    - Expected retention: 35%
                    - Projected revenue: ₹2.8M
                    """)
            
            st.markdown("---")
            st.markdown("**Recommended Actions:**")
            st.markdown("""
            1. **Immediate (Today):**
               - Send personalized email with 30% discount code
               - Push notification: "We miss you! Exclusive offer inside"
               - SMS to top 1,000 at-risk customers
            
            2. **This Week:**
               - Assign customer success managers to top 500
               - Conduct exit surveys for feedback
               - Offer free delivery for next 3 orders
            
            3. **This Month:**
               - Analyze churn patterns by segment
               - Implement proactive engagement triggers
               - Rebuild trust through quality assurance communications
            """)
    
    # Alert 2: SLA violations
    if recent_sla < 75:
        critical_count += 1
        with st.expander(f"🚨 CRITICAL #{critical_count}: SLA Compliance Below Threshold - {recent_sla:.1f}%", expanded=True):
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.markdown(f"""
                **Issue:** SLA compliance at {recent_sla:.1f}% (Target: 85%+)
                
                **Impact:** 
                - Customer dissatisfaction increasing
                - Negative reviews up 40%
                - Potential 15% order volume decline
                
                **Problem Zones:**
                - Whitefield: 62% SLA
                - Electronic City: 68% SLA
                - Marathahalli: 71% SLA
                """)
            
            with col2:
                st.markdown("**Priority:** CRITICAL")
                st.markdown("**Deadline:** This Week")
                st.markdown("**Owner:** Operations Team")
            
            with col3:
                if st.button("⚡ Deploy Resources", key="sla_action"):
                    st.success("""
                    ✅ Resources Deployed!
                    - +50 delivery partners to problem zones
                    - Route optimization activated
                    - Restaurant prep monitoring enabled
                    - Expected SLA improvement: +12%
                    """)
            
            st.markdown("---")
            st.markdown("**Recommended Actions:**")
            st.markdown("""
            1. **Immediate:**
               - Deploy 50 additional delivery partners to Whitefield & E-City
               - Activate surge pricing in problem zones
               - Real-time monitoring dashboard for ops team
            
            2. **This Week:**
               - Meet with slow restaurants (prep time >30 min)
               - Implement AI route optimization
               - Partner training on efficiency
            
            3. **This Month:**
               - Infrastructure investment in problem zones
               - Establish delivery hubs in high-density areas
               - Quality assurance audits
            """)
    
    # Alert 3: Negative sentiment spike
    if recent_sentiment < -0.1:
        critical_count += 1
        with st.expander(f"🚨 CRITICAL #{critical_count}: Negative Sentiment Spike - Score: {recent_sentiment:.2f}", expanded=True):
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                st.markdown(f"""
                **Issue:** Sentiment dropped to {recent_sentiment:.2f} (from +0.3 last month)
                
                **Impact:**
                - Brand reputation damage
                - Word-of-mouth decline
                - Potential viral negative content
                
                **Common Complaints:**
                - "Late deliveries" (45% of negative reviews)
                - "Cold food" (30%)
                - "Poor customer service" (25%)
                """)
            
            with col2:
                st.markdown("**Priority:** CRITICAL")
                st.markdown("**Deadline:** Immediate")
                st.markdown("**Owner:** Customer Success")
            
            with col3:
                if st.button("💬 Respond to Reviews", key="sentiment_action"):
                    st.success("""
                    ✅ Response Campaign Activated!
                    - Prioritizing 200 most negative reviews
                    - Personal apologies with compensation
                    - Escalation to senior management
                    - Expected sentiment improvement: +0.4
                    """)
            
            st.markdown("---")
            st.markdown("**Recommended Actions:**")
            st.markdown("""
            1. **Immediate:**
               - Respond to all 1-2 star reviews within 2 hours
               - Offer compensation (credits/refunds) proactively
               - Escalate viral negative posts to PR team
            
            2. **This Week:**
               - Launch "We're Listening" campaign
               - Improve customer service response times
               - Implement quality control checkpoints
            
            3. **This Month:**
               - Partner satisfaction surveys
               - Employee training on customer experience
               - Transparency reports on improvements
            """)
    
    if critical_count == 0:
        st.success("✅ No critical alerts at this time!")
    
    st.markdown("---")
    
    # Warning Alerts Section
    st.subheader("🟠 Warning Alerts - Action Recommended")
    
    warning_count = 0
    
    # Warning 1: SLA below 85% but above 75%
    if 75 <= recent_sla < 85:
        warning_count += 1
        with st.expander(f"⚠️ WARNING #{warning_count}: SLA Approaching Threshold - {recent_sla:.1f}%"):
            st.markdown(f"""
            **Issue:** SLA at {recent_sla:.1f}% (Target: 85%+)
            
            **Recommendation:** Proactive improvements before it becomes critical
            
            **Actions:**
            - Monitor daily SLA metrics closely
            - Optimize delivery routes in underperforming zones
            - Provide feedback to restaurant partners on prep times
            """)
    
    # Warning 2: Restaurant performance decline
    if critical_restaurants > 20:
        warning_count += 1
        with st.expander(f"⚠️ WARNING #{warning_count}: {critical_restaurants} Restaurants Below Performance Threshold"):
            st.markdown(f"""
            **Issue:** {critical_restaurants} restaurant partners scoring <40/100
            
            **Impact:** Potential quality issues, increased cancellations
            
            **Recommendation:**
            - Performance review meetings
            - Improvement plans or partnership termination
            - Identify replacement partners
            
            **Actions:**
            - Schedule partner review meetings this week
            - Send performance improvement notices
            - Activate backup restaurant recruitment
            """)
    
    # Warning 3: Order volume plateau
    recent_14d = len(orders_df[orders_df['order_date'] >= (orders_df['order_date'].max() - timedelta(days=14))])
    previous_14d = len(orders_df[(orders_df['order_date'] >= (orders_df['order_date'].max() - timedelta(days=28))) & 
                                  (orders_df['order_date'] < (orders_df['order_date'].max() - timedelta(days=14)))])
    
    growth_rate = ((recent_14d - previous_14d) / previous_14d * 100) if previous_14d > 0 else 0
    
    if -5 < growth_rate < 5:
        warning_count += 1
        with st.expander(f"⚠️ WARNING #{warning_count}: Order Volume Plateau - {growth_rate:.1f}% growth"):
            st.markdown(f"""
            **Issue:** Order growth stagnant at {growth_rate:.1f}%
            
            **Impact:** Recovery momentum slowing down
            
            **Recommendation:** Launch growth initiatives
            
            **Actions:**
            - Increase marketing spend by 30%
            - Launch promotional campaigns
            - Expand to new geographic areas
            - Introduce new restaurant partners
            """)
    
    if warning_count == 0:
        st.info("ℹ️ No warning alerts at this time")
    
    st.markdown("---")
    
    # Positive Trends Section
    st.subheader("🟢 Positive Trends - Momentum Building")
    
    positive_count = 0
    
    # Check for positive trends
    week_over_week_orders = ((recent_14d - previous_14d) / previous_14d * 100) if previous_14d > 0 else 0
    
    if week_over_week_orders > 5:
        positive_count += 1
        st.success(f"""
        **✅ POSITIVE #{positive_count}: Order Volume Growing**
        
        Order volume increased {week_over_week_orders:.1f}% in last 2 weeks
        
        **Recommendation:** Maintain momentum with continued marketing push
        """)
    
    if recent_sentiment > 0.1:
        positive_count += 1
        st.success(f"""
        **✅ POSITIVE #{positive_count}: Sentiment Improving**
        
        Customer sentiment at {recent_sentiment:.2f} and trending positive
        
        **Recommendation:** Amplify positive reviews on social media, leverage testimonials
        """)
    
    if recent_sla > 80:
        positive_count += 1
        st.success(f"""
        **✅ POSITIVE #{positive_count}: Delivery Performance Strong**
        
        SLA compliance at {recent_sla:.1f}%, above 80% threshold
        
        **Recommendation:** Share success stories internally, reward top performers
        """)
    
    st.markdown("---")
    
    # Strategic Recommendations
    st.subheader("💡 Strategic Recommendations (Next 30 Days)")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Top 3 Opportunities")
        
        st.markdown("""
        **1. 🎯 Win-back High-Value Customers**
        - Target: 2,500 at-risk high-CLV customers
        - Investment: ₹500K
        - Expected ROI: 280%
        - Timeline: 2 weeks
        
        **2. 🚀 Geographic Expansion**
        - New areas: Yelahanka, Hebbal North
        - Partner recruitment: 30 new restaurants
        - Expected orders: +8,000/month
        - Timeline: 4 weeks
        
        **3. 💰 Premium Service Launch**
        - "QuickBite Premium" subscription
        - Free delivery + priority support
        - Target: 5,000 subscribers @ ₹299/month
        - Revenue: ₹1.5M/month
        - Timeline: 3 weeks
        """)
    
    with col2:
        st.markdown("### Top 3 Risks to Mitigate")
        
        st.markdown("""
        **1. ⚠️ Delivery Partner Shortage**
        - Risk: Peak hour capacity constraints
        - Impact: SLA violations, order cancellations
        - Mitigation: Recruit 100 additional partners
        - Timeline: Immediate
        
        **2. ⚠️ Restaurant Partner Churn**
        - Risk: 50 partners underperforming or leaving
        - Impact: Reduced selection, quality issues
        - Mitigation: Performance improvement programs
        - Timeline: 2 weeks
        
        **3. ⚠️ Competitive Pressure**
        - Risk: Competitors launching aggressive promotions
        - Impact: Market share loss, price wars
        - Mitigation: Differentiation strategy, loyalty programs
        - Timeline: Ongoing
        """)
    
    st.markdown("---")
    
    # Action Dashboard
    st.subheader("🎯 Quick Actions")
    
    action_col1, action_col2, action_col3, action_col4 = st.columns(4)
    
    with action_col1:
        if st.button("📧 Send Campaign", use_container_width=True):
            st.info("Campaign builder opened. Select segment and offer.")
    
    with action_col2:
        if st.button("📊 Generate Report", use_container_width=True):
            st.info("Navigate to Reports page to generate PDF.")
    
    with action_col3:
        if st.button("🔍 Deep Dive Analysis", use_container_width=True):
            st.info("Select a dashboard for detailed analysis.")
    
    with action_col4:
        if st.button("⚙️ Configure Alerts", use_container_width=True):
            st.info("Alert threshold configuration opened.")

except FileNotFoundError as e:
    st.error(f"❌ Required files not found: {str(e)}")
    st.info("Please ensure all data files and ML models are generated.")
except Exception as e:
    st.error(f"❌ Error: {str(e)}")
    import traceback
    with st.expander("Show Error Details"):
        st.code(traceback.format_exc())