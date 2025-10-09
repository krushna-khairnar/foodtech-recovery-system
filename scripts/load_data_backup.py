#!/usr/bin/env python3

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pandas as pd
from sqlalchemy.orm import Session
from src.config.database import engine, SessionLocal
from src.database.models import User, Restaurant, Order, Delivery, Review, Campaign
from datetime import datetime

def load_campaigns(session: Session, csv_path: str):
    """Load campaigns first"""
    print("Loading campaigns...")
    
    if not os.path.exists(csv_path):
        print("  Campaigns file not found, skipping...")
        return
    
    df = pd.read_csv(csv_path)
    
    for idx, row in df.iterrows():
        campaign = Campaign(
            campaign_id=int(row['campaign_id']),
            campaign_name=row['campaign_name'],
            campaign_type=row['campaign_type'],
            start_date=pd.to_datetime(row['start_date']).date(),
            end_date=pd.to_datetime(row['end_date']).date(),
            target_segment=row['target_segment'],
            discount_percentage=float(row['discount_percentage']) if pd.notna(row['discount_percentage']) else None,
            channel=row['channel'],
            budget=float(row['budget']),
            reach=int(row['reach']),
            conversions=int(row['conversions']) if pd.notna(row['conversions']) else 0,
            revenue_generated=float(row['revenue_generated']) if pd.notna(row['revenue_generated']) else 0.0
        )
        session.add(campaign)
    
    session.commit()
    print(f"✓ Loaded {len(df)} campaigns")

def load_users(session: Session, csv_path: str):
    print("Loading users...")
    df = pd.read_csv(csv_path)
    
    for idx, row in df.iterrows():
        user = User(
            user_id=int(row['user_id']),
            signup_date=pd.to_datetime(row['signup_date']).date(),
            city=row['city'],
            area=row['area'],
            pincode=str(row['pincode']),
            first_order_date=pd.to_datetime(row['first_order_date']).date() if pd.notna(row['first_order_date']) else None,
            last_order_date=pd.to_datetime(row['last_order_date']).date() if pd.notna(row['last_order_date']) else None,
            total_orders=int(row['total_orders']),
            total_spend=float(row['total_spend']),
            customer_segment=row['customer_segment'],
            churn_score=float(row['churn_score']),
            churn_predicted=bool(row['churn_predicted'])
        )
        session.add(user)
        
        if (idx + 1) % 10000 == 0:
            session.commit()
            print(f"  Loaded {idx + 1} users...")
    
    session.commit()
    print(f"✓ Loaded {len(df)} users")

def load_restaurants(session: Session, csv_path: str):
    print("Loading restaurants...")
    df = pd.read_csv(csv_path)
    
    for idx, row in df.iterrows():
        restaurant = Restaurant(
            restaurant_id=int(row['restaurant_id']),
            name=row['name'],
            cuisine_type=row['cuisine_type'],
            city=row['city'],
            area=row['area'],
            pincode=str(row['pincode']),
            avg_rating=float(row['avg_rating']),
            total_orders=int(row['total_orders']),
            avg_preparation_time=int(row['avg_preparation_time']),
            cancellation_rate=float(row['cancellation_rate']),
            partnership_start_date=pd.to_datetime(row['partnership_start_date']).date(),
            partner_tier=row['partner_tier'],
            performance_score=float(row['performance_score'])
        )
        session.add(restaurant)
    
    session.commit()
    print(f"✓ Loaded {len(df)} restaurants")

def load_orders(session: Session, csv_path: str):
    print("Loading orders...")
    df = pd.read_csv(csv_path)
    
    for idx, row in df.iterrows():
        order = Order(
            order_id=int(row['order_id']),
            user_id=int(row['user_id']),
            restaurant_id=int(row['restaurant_id']),
            order_date=pd.to_datetime(row['order_date']).date(),
            order_time=pd.to_datetime(row['order_time'], format='%H:%M:%S').time(),
            order_value=float(row['order_value']),
            status=row['status'],
            cancellation_reason=row['cancellation_reason'] if pd.notna(row['cancellation_reason']) else None,
            cuisine_type=row['cuisine_type'],
            items_count=int(row['items_count']),
            campaign_id=int(row['campaign_id']) if pd.notna(row['campaign_id']) else None
        )
        session.add(order)
        
        if (idx + 1) % 10000 == 0:
            session.commit()
            print(f"  Loaded {idx + 1} orders...")
    
    session.commit()
    print(f"✓ Loaded {len(df)} orders")

def load_deliveries(session: Session, csv_path: str):
    print("Loading deliveries...")
    df = pd.read_csv(csv_path)
    
    for idx, row in df.iterrows():
        delivery = Delivery(
            delivery_id=int(row['delivery_id']),
            order_id=int(row['order_id']),
            partner_id=int(row['partner_id']),
            promised_time=int(row['promised_time']),
            actual_delivery_time=int(row['actual_delivery_time']),
            delivery_duration_mins=int(row['delivery_duration_mins']),
            sla_met=bool(row['sla_met']),
            delay_reason=row['delay_reason'] if pd.notna(row['delay_reason']) else None,
            delivery_rating=float(row['delivery_rating']) if pd.notna(row['delivery_rating']) else None,
            zone=row['zone']
        )
        session.add(delivery)
        
        if (idx + 1) % 10000 == 0:
            session.commit()
            print(f"  Loaded {idx + 1} deliveries...")
    
    session.commit()
    print(f"✓ Loaded {len(df)} deliveries")

def load_reviews(session: Session, csv_path: str):
    print("Loading reviews...")
    df = pd.read_csv(csv_path)
    
    for idx, row in df.iterrows():
        review = Review(
            review_id=int(row['review_id']),
            order_id=int(row['order_id']),
            user_id=int(row['user_id']),
            restaurant_id=int(row['restaurant_id']),
            rating=int(row['rating']),
            review_text=row['review_text'],
            sentiment_score=float(row['sentiment_score']),
            sentiment_label=row['sentiment_label'],
            review_date=pd.to_datetime(row['review_date']).date(),
            source=row['source']
        )
        session.add(review)
        
        if (idx + 1) % 5000 == 0:
            session.commit()
            print(f"  Loaded {idx + 1} reviews...")
    
    session.commit()
    print(f"✓ Loaded {len(df)} reviews")

def main():
    print("=" * 60)
    print("LOADING DATA INTO DATABASE")
    print("=" * 60)
    
    session = SessionLocal()
    
    try:
        # Load in correct order to respect foreign key constraints
        load_campaigns(session, 'data/raw/campaigns.csv')  # First
        load_users(session, 'data/raw/users.csv')
        load_restaurants(session, 'data/raw/restaurants.csv')
        load_orders(session, 'data/raw/orders.csv')  # After campaigns
        load_deliveries(session, 'data/raw/deliveries.csv')
        load_reviews(session, 'data/raw/reviews.csv')
        
        print("\n" + "=" * 60)
        print("DATA LOADING COMPLETE!")
        print("=" * 60)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        session.rollback()
        raise
    finally:
        session.close()

if __name__ == "__main__":
    main()