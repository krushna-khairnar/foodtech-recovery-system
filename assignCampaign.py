import sys
import os
sys.path.insert(0, os.path.abspath('.'))
import pandas as pd
import random

random.seed(42)

orders_df = pd.read_csv('data/raw/orders.csv')
campaigns_df = pd.read_csv('data/raw/campaigns.csv')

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

orders_df.to_csv('data/raw/orders.csv', index=False)
print(f"✓ Assigned campaigns to {orders_df['campaign_id'].notna().sum()} orders")