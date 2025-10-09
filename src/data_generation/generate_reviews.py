import pandas as pd
import random
from textblob import TextBlob
from src.data_generation.crisis_simulator import get_avg_sentiment

random.seed(42)

POSITIVE_REVIEWS = [
    "Great food quality and fast delivery!",
    "Loved the taste, will order again.",
    "Amazing service, highly recommended.",
    "Food was hot and fresh, delivery was quick.",
    "Excellent experience, keep it up!",
]

NEGATIVE_REVIEWS = [
    "Food arrived cold and late.",
    "Very disappointed with the quality.",
    "Worst experience, will not order again.",
    "Delivery took forever, food was stale.",
    "Poor service and bad food quality.",
]

NEUTRAL_REVIEWS = [
    "Food was okay, nothing special.",
    "Average experience, could be better.",
    "Decent food but slow delivery.",
]

def get_sentiment_score(text):
    blob = TextBlob(text)
    return blob.sentiment.polarity

def generate_reviews(orders_df, num_reviews=50000):
    print(f"Generating {num_reviews} reviews...")
    
    completed_orders = orders_df[orders_df['status'] == 'completed'].copy()
    
    if len(completed_orders) < num_reviews:
        num_reviews = len(completed_orders)
    
    sampled_orders = completed_orders.sample(n=num_reviews, random_state=42)
    
    reviews = []
    
    for idx, order in sampled_orders.iterrows():
        order_date = pd.to_datetime(order['order_date'])
        expected_sentiment = get_avg_sentiment(order_date)
        
        if expected_sentiment > 0.2:
            review_text = random.choice(POSITIVE_REVIEWS)
            rating = random.randint(4, 5)
        elif expected_sentiment < -0.1:
            review_text = random.choice(NEGATIVE_REVIEWS)
            rating = random.randint(1, 2)
        else:
            review_text = random.choice(NEUTRAL_REVIEWS)
            rating = random.randint(3, 4)
        
        sentiment_score = get_sentiment_score(review_text)
        
        if sentiment_score > 0.1:
            sentiment_label = 'Positive'
        elif sentiment_score < -0.1:
            sentiment_label = 'Negative'
        else:
            sentiment_label = 'Neutral'
        
        review = {
            'review_id': len(reviews) + 1,
            'order_id': order['order_id'],
            'user_id': order['user_id'],
            'restaurant_id': order['restaurant_id'],
            'rating': rating,
            'review_text': review_text,
            'sentiment_score': round(sentiment_score, 3),
            'sentiment_label': sentiment_label,
            'review_date': order['order_date'],
            'source': random.choice(['app', 'app', 'app', 'google', 'social'])
        }
        reviews.append(review)
    
    df = pd.DataFrame(reviews)
    print(f"Total reviews generated: {len(df)}")
    print(f"Positive: {len(df[df['sentiment_label'] == 'Positive'])}")
    print(f"Negative: {len(df[df['sentiment_label'] == 'Negative'])}")
    print(f"Neutral: {len(df[df['sentiment_label'] == 'Neutral'])}")
    
    return df