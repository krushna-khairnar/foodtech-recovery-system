#!/usr/bin/env python3

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pandas as pd
from sqlalchemy.orm import Session
from src.config.database import engine, SessionLocal
from src.database.models import User, Restaurant, Order, Delivery, Review, Campaign
from datetime import datetime

def load_users(session: Session, csv_path: str):
    print("Loading users...")
    df = pd.read_csv(csv_path)
    
    # Prepare data for bulk insert
    df['signup_date'] = pd.to_datetime(df['signup_date']).dt.date
    df['first_order_date'] = pd.to_datetime(df['first_order_date'], errors='coerce').dt.date
    df['last_order_date'] = pd.to_datetime(df['last_order_date'], errors='coerce').dt.date
    # Replace NaT (Not a Time) with None for SQLite compatibility
    df['first_order_date'] = df['first_order_date'].where(pd.notna(df['first_order_date']), None)
    df['last_order_date'] = df['last_order_date'].where(pd.notna(df['last_order_date']), None)
    df['pincode'] = df['pincode'].astype(str)
    df['churn_predicted'] = df['churn_predicted'].astype(bool)
    # Convert DataFrame to list of dictionaries
    data = df.to_dict(orient='records')
    session.bulk_insert_mappings(User, data)
    session.commit()
    print(f"Loaded {len(df)} users")

def load_restaurants(session: Session, csv_path: str):
    print("Loading restaurants...")
    df = pd.read_csv(csv_path)
    
    df['partnership_start_date'] = pd.to_datetime(df['partnership_start_date']).dt.date
    df['pincode'] = df['pincode'].astype(str)
    data = df.to_dict(orient='records')
    session.bulk_insert_mappings(Restaurant, data)
    session.commit()
    print(f"Loaded {len(df)} restaurants")

def load_orders(session: Session, csv_path: str):
    print("Loading orders...")
    df = pd.read_csv(csv_path)
    
    df['order_date'] = pd.to_datetime(df['order_date']).dt.date
    df['order_time'] = pd.to_datetime(df['order_time'], format='%H:%M:%S').dt.time
    df['campaign_id'] = df['campaign_id'].astype('Int64') # Handle NA for integer columns
    # Replace NaN with None for nullable fields
    df['cancellation_reason'] = df['cancellation_reason'].where(pd.notna(df['cancellation_reason']), None)
    data = df.to_dict(orient='records')
    session.bulk_insert_mappings(Order, data)
    session.commit()
    print(f"Loaded {len(df)} orders")

def load_deliveries(session: Session, csv_path: str):
    print("Loading deliveries...")
    df = pd.read_csv(csv_path)
    
    df['sla_met'] = df['sla_met'].astype(bool)
    df['delivery_rating'] = df['delivery_rating'].astype('Float64')
    # Replace NaN with None for nullable fields
    df['delay_reason'] = df['delay_reason'].where(pd.notna(df['delay_reason']), None)
    data = df.to_dict(orient='records')
    session.bulk_insert_mappings(Delivery, data)
    session.commit()
    print(f"Loaded {len(df)} deliveries")

def load_reviews(session: Session, csv_path: str):
    print("Loading reviews...")
    df = pd.read_csv(csv_path)
    
    df['review_date'] = pd.to_datetime(df['review_date']).dt.date
    data = df.to_dict(orient='records')
    session.bulk_insert_mappings(Review, data)
    session.commit()
    print(f"Loaded {len(df)} reviews")

def load_campaigns(session: Session, csv_path: str):
    print("Loading campaigns...")
    if not os.path.exists(csv_path):
        print("  Campaigns file not found, skipping...")
        return
    
    df = pd.read_csv(csv_path)
    
    df['start_date'] = pd.to_datetime(df['start_date']).dt.date
    df['end_date'] = pd.to_datetime(df['end_date']).dt.date
    df['discount_percentage'] = df['discount_percentage'].where(pd.notna(df['discount_percentage']), None)
    df['conversions'] = df['conversions'].where(pd.notna(df['conversions']), 0)
    df['revenue_generated'] = df['revenue_generated'].where(pd.notna(df['revenue_generated']), 0.0)
    data = df.to_dict(orient='records')
    session.bulk_insert_mappings(Campaign, data)
    session.commit()
    print(f"Loaded {len(df)} campaigns")

def main():
    print("=" * 60)
    print("LOADING DATA INTO DATABASE")
    print("=" * 60)
    
    session = SessionLocal()
    
    try:
        load_campaigns(session, 'data/raw/campaigns.csv')  # Load first due to foreign key
        load_users(session, 'data/raw/users.csv')
        load_restaurants(session, 'data/raw/restaurants.csv')
        load_orders(session, 'data/raw/orders.csv')
        load_deliveries(session, 'data/raw/deliveries.csv')
        load_reviews(session, 'data/raw/reviews.csv')
        
        print("\n" + "=" * 60)
        print("DATA LOADING COMPLETE!")
        print("=" * 60)
    except Exception as e:
        print(f"\nError: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    main()