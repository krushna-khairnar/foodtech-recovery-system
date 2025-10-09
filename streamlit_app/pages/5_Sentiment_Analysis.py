import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import Counter
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

st.set_page_config(page_title="Sentiment Analysis", page_icon="💬", layout="wide")

st.title("💬 Sentiment Analysis")
st.markdown("### Customer Feedback & Review Insights")

try:
    reviews_df = pd.read_csv('data/raw/reviews.csv')
    reviews_df['review_date'] = pd.to_datetime(reviews_df['review_date'])
    
    st.markdown("---")
    
    total_reviews = len(reviews_df)
    avg_rating = reviews_df['rating'].mean()
    avg_sentiment = reviews_df['sentiment_score'].mean()
    positive_pct = len(reviews_df[reviews_df['sentiment_label'] == 'Positive']) / total_reviews * 100
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Reviews", f"{total_reviews:,}")
    with col2:
        st.metric("Avg Rating", f"{avg_rating:.2f}/5.0")
    with col3:
        st.metric("Avg Sentiment", f"{avg_sentiment:.2f}")
    with col4:
        st.metric("Positive Reviews", f"{positive_pct:.1f}%")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Sentiment Trend Over Time")
        
        daily_sentiment = reviews_df.groupby('review_date').agg({
            'sentiment_score': 'mean',
            'review_id': 'count'
        }).reset_index()
        daily_sentiment.columns = ['date', 'avg_sentiment', 'review_count']
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=daily_sentiment['date'],
            y=daily_sentiment['avg_sentiment'],
            mode='lines',
            name='Avg Sentiment',
            line=dict(color='blue', width=2)
        ))
        fig.add_hline(y=0, line_dash="dash", line_color="gray")
        fig.add_vrect(
            x0="2025-06-01", x1="2025-06-30",
            fillcolor="red", opacity=0.1,
            layer="below", line_width=0,
            annotation_text="Crisis Period"
        )
        fig.update_layout(
            xaxis_title='Date',
            yaxis_title='Sentiment Score',
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Sentiment Distribution")
        
        sentiment_dist = reviews_df['sentiment_label'].value_counts().reset_index()
        sentiment_dist.columns = ['Sentiment', 'Count']
        
        colors = {'Positive': '#00CC96', 'Neutral': '#FFA15A', 'Negative': '#EF553B'}
        sentiment_dist['Color'] = sentiment_dist['Sentiment'].map(colors)
        
        fig = px.pie(
            sentiment_dist,
            values='Count',
            names='Sentiment',
            title='Overall Sentiment Distribution',
            color='Sentiment',
            color_discrete_map=colors,
            hole=0.4
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Rating Distribution")
        
        rating_dist = reviews_df['rating'].value_counts().sort_index().reset_index()
        rating_dist.columns = ['Rating', 'Count']
        
        fig = px.bar(
            rating_dist,
            x='Rating',
            y='Count',
            title='Distribution of Ratings',
            color='Rating',
            color_continuous_scale='RdYlGn'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Reviews by Source")
        
        source_dist = reviews_df['source'].value_counts().reset_index()
        source_dist.columns = ['Source', 'Count']
        
        fig = px.bar(
            source_dist,
            x='Source',
            y='Count',
            title='Review Sources',
            color='Count',
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.subheader("Word Cloud - Most Common Words")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Positive Reviews**")
        positive_reviews = reviews_df[reviews_df['sentiment_label'] == 'Positive']['review_text']
        positive_words = ' '.join(positive_reviews).lower().split()
        positive_common = Counter(positive_words).most_common(10)
        
        if positive_common:
            words_df = pd.DataFrame(positive_common, columns=['Word', 'Frequency'])
            fig = px.bar(words_df, x='Frequency', y='Word', orientation='h',
                        color='Frequency', color_continuous_scale='Greens')
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("**Negative Reviews**")
        negative_reviews = reviews_df[reviews_df['sentiment_label'] == 'Negative']['review_text']
        negative_words = ' '.join(negative_reviews).lower().split()
        negative_common = Counter(negative_words).most_common(10)
        
        if negative_common:
            words_df = pd.DataFrame(negative_common, columns=['Word', 'Frequency'])
            fig = px.bar(words_df, x='Frequency', y='Word', orientation='h',
                        color='Frequency', color_continuous_scale='Reds')
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    st.subheader("Recent Reviews")
    
    sentiment_filter = st.selectbox(
        "Filter by Sentiment",
        ['All', 'Positive', 'Neutral', 'Negative']
    )
    
    if sentiment_filter != 'All':
        filtered_reviews = reviews_df[reviews_df['sentiment_label'] == sentiment_filter]
    else:
        filtered_reviews = reviews_df
    
    recent_reviews = filtered_reviews.sort_values('review_date', ascending=False).head(20)
    
    display_reviews = recent_reviews[['review_date', 'rating', 'review_text', 'sentiment_label', 'sentiment_score']].copy()
    display_reviews['review_date'] = display_reviews['review_date'].dt.strftime('%Y-%m-%d')
    display_reviews.columns = ['Date', 'Rating', 'Review', 'Sentiment', 'Score']
    
    st.dataframe(display_reviews, use_container_width=True)
    
    st.markdown("---")
    st.subheader("📥 Download Reviews")
    
    csv = reviews_df.to_csv(index=False)
    st.download_button(
        label="Download Review Data",
        data=csv,
        file_name="reviews_analysis.csv",
        mime="text/csv"
    )

except FileNotFoundError:
    st.error("❌ Data files not found. Please run the data generation scripts first.")
except Exception as e:
    st.error(f"❌ Error: {str(e)}")