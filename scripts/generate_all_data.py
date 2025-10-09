#!/usr/bin/env python3

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pandas as pd
from src.data_generation.generate_users import generate_users
from src.data_generation.generate_restaurants import generate_restaurants
from src.data_generation.generate_orders import generate_orders
from src.data_generation.generate_deliveries import generate_deliveries
from src.data_generation.generate_reviews import generate_reviews

def main():
    print("=" * 60)
    print("FOOD-TECH RECOVERY PLATFORM - DATA GENERATION")
    print("=" * 60)
    
    print("\n[1/5] Generating Users...")
    users_df = generate_users()
    users_df.to_csv('data/raw/users.csv', index=False)
    print(f"✓ Users saved to data/raw/users.csv")
    
    print("\n[2/5] Generating Restaurants...")
    restaurants_df = generate_restaurants()
    restaurants_df.to_csv('data/raw/restaurants.csv', index=False)
    print(f"✓ Restaurants saved to data/raw/restaurants.csv")
    
    print("\n[3/5] Generating Orders...")
    orders_df = generate_orders(users_df, restaurants_df)
    orders_df.to_csv('data/raw/orders.csv', index=False)
    print(f"✓ Orders saved to data/raw/orders.csv")
    
    print("\n[4/5] Generating Deliveries...")
    deliveries_df = generate_deliveries(orders_df)
    deliveries_df.to_csv('data/raw/deliveries.csv', index=False)
    print(f"✓ Deliveries saved to data/raw/deliveries.csv")
    
    print("\n[5/5] Generating Reviews...")
    reviews_df = generate_reviews(orders_df)
    reviews_df.to_csv('data/raw/reviews.csv', index=False)
    print(f"✓ Reviews saved to data/raw/reviews.csv")
    
    print("\n" + "=" * 60)
    print("DATA GENERATION COMPLETE!")
    print("=" * 60)
    print(f"\nSummary:")
    print(f"  Users: {len(users_df):,}")
    print(f"  Restaurants: {len(restaurants_df):,}")
    print(f"  Orders: {len(orders_df):,}")
    print(f"  Deliveries: {len(deliveries_df):,}")
    print(f"  Reviews: {len(reviews_df):,}")
    print("\nNext step: Run 'python scripts/load_data.py' to load data into database")

if __name__ == "__main__":
    main()