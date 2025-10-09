#!/usr/bin/env python3

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pandas as pd
import random

random.seed(42)

def assign_campaigns_to_orders(orders_df, campaigns_df):
    """Assign campaign IDs to relevant orders"""
    print("Assigning campaigns to orders...")
    
    orders_df = orders_df.copy()
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
    campaigns_df['start_date'] = pd.to_datetime(campaigns_df['start_date'])
    campaigns_df['end_date'] = pd.to_datetime(campaigns_df['end_date'])
    
    for idx, campaign in campaigns_df.iterrows():
        campaign_orders = orders_df[
            (orders_df['order_date'] >= campaign['start_date']) &
            (orders_df['order_date'] <= campaign['end_date'])
        ]
        
        sample_size = min(len(campaign_orders), campaign['reach'] // 5)
        
        if sample_size > 0:
            sampled_indices = random.sample(campaign_orders.index.tolist(), sample_size)
            orders_df.loc[sampled_indices, 'campaign_id'] = campaign['campaign_id']
    
    print(f"Assigned campaigns to {orders_df['campaign_id'].notna().sum()} orders")
    return orders_df

def main():
    print("=" * 60)
    print("UPDATING CAMPAIGN ASSIGNMENTS")
    print("=" * 60)
    
    orders_df = pd.read_csv('data/raw/orders.csv')
    campaigns_df = pd.read_csv('data/raw/campaigns.csv')
    
    updated_orders = assign_campaigns_to_orders(orders_df, campaigns_df)
    
    updated_orders.to_csv('data/raw/orders.csv', index=False)
    print("✓ Orders updated with campaign assignments")
    
    print("\n" + "=" * 60)
    print("CAMPAIGN ASSIGNMENT COMPLETE!")
    print("=" * 60)

if __name__ == "__main__":
    main()