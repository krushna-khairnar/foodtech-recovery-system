from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.config.database import get_db
from src.database.models import Review
from datetime import datetime, timedelta
import pandas as pd

router = APIRouter()

@router.get("/trends")
def get_sentiment_trends(days: int = 30, db: Session = Depends(get_db)):
    """Get sentiment trends over time"""
    
    cutoff_date = datetime.now().date() - timedelta(days=days)
    
    reviews = db.query(Review).filter(Review.review_date >= cutoff_date).all()
    
    reviews_data = [{
        'review_date': r.review_date,
        'sentiment_score': float(r.sentiment_score),
        'sentiment_label': r.sentiment_label
    } for r in reviews]
    
    df = pd.DataFrame(reviews_data)
    
    if len(df) == 0:
        return []
    
    daily = df.groupby('review_date').agg({
        'sentiment_score': 'mean',
        'sentiment_label': 'count'
    }).reset_index()
    
    return [{
        'date': row['review_date'].isoformat(),
        'avg_sentiment': round(float(row['sentiment_score']), 3),
        'review_count': int(row['sentiment_label'])
    } for _, row in daily.iterrows()]

@router.get("/overview")
def get_sentiment_overview(db: Session = Depends(get_db)):
    """Get overall sentiment statistics"""
    
    total_reviews = db.query(func.count(Review.review_id)).scalar()
    avg_sentiment = db.query(func.avg(Review.sentiment_score)).scalar()
    avg_rating = db.query(func.avg(Review.rating)).scalar()
    
    sentiment_distribution = db.query(
        Review.sentiment_label,
        func.count(Review.review_id).label('count')
    ).group_by(
        Review.sentiment_label
    ).all()
    
    return {
        'total_reviews': total_reviews,
        'avg_sentiment_score': round(float(avg_sentiment or 0), 3),
        'avg_rating': round(float(avg_rating or 0), 2),
        'distribution': [{
            'label': r.sentiment_label,
            'count': r.count,
            'percentage': round((r.count / total_reviews * 100) if total_reviews > 0 else 0, 2)
        } for r in sentiment_distribution]
    }

@router.get("/recent")
def get_recent_reviews(limit: int = 100, sentiment: str = None, db: Session = Depends(get_db)):
    """Get recent reviews"""
    
    query = db.query(Review).order_by(Review.review_date.desc())
    
    if sentiment:
        query = query.filter(Review.sentiment_label == sentiment)
    
    reviews = query.limit(limit).all()
    
    return [{
        'review_id': r.review_id,
        'user_id': r.user_id,
        'restaurant_id': r.restaurant_id,
        'rating': r.rating,
        'review_text': r.review_text,
        'sentiment_score': float(r.sentiment_score),
        'sentiment_label': r.sentiment_label,
        'review_date': r.review_date.isoformat(),
        'source': r.source
    } for r in reviews]

@router.post("/analyze")
def analyze_text_sentiment(text: str):
    """Analyze sentiment of given text"""
    from textblob import TextBlob
    
    blob = TextBlob(text)
    score = blob.sentiment.polarity
    
    if score > 0.1:
        label = 'Positive'
    elif score < -0.1:
        label = 'Negative'
    else:
        label = 'Neutral'
    
    return {
        'text': text,
        'sentiment_score': round(score, 3),
        'sentiment_label': label
    }