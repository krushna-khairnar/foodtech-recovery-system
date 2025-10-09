import sys
import os
import pandas as pd

sys.path.insert(0, os.path.abspath('.'))

# --- Update user metrics ---
users_df = pd.read_csv('data/raw/users.csv')
orders_df = pd.read_csv('data/raw/orders.csv')

orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])

# Ensure user metric columns exist with correct dtype
users_df['first_order_date'] = pd.to_datetime(users_df.get('first_order_date', pd.NaT))
users_df['last_order_date'] = pd.to_datetime(users_df.get('last_order_date', pd.NaT))
users_df['total_orders'] = users_df.get('total_orders', 0).astype(int)
users_df['total_spend'] = users_df.get('total_spend', 0.0).astype(float)

completed_orders = orders_df[orders_df['status'] == 'completed']

for idx, user in users_df.iterrows():
    user_orders = completed_orders[completed_orders['user_id'] == user['user_id']]
    if len(user_orders) > 0:
        # Assign pandas Timestamp, not Python date
        users_df.at[idx, 'first_order_date'] = user_orders['order_date'].min()
        users_df.at[idx, 'last_order_date'] = user_orders['order_date'].max()
        users_df.at[idx, 'total_orders'] = len(user_orders)
        users_df.at[idx, 'total_spend'] = user_orders['order_value'].sum()

users_df.to_csv('data/raw/users.csv', index=False)

# --- Update restaurant metrics ---
restaurants_df = pd.read_csv('data/raw/restaurants.csv')

# Ensure metric columns exist
restaurants_df['total_orders'] = restaurants_df.get('total_orders', 0).astype(int)
restaurants_df['cancellation_rate'] = restaurants_df.get('cancellation_rate', 0.0).astype(float)

for idx, restaurant in restaurants_df.iterrows():
    rest_orders = orders_df[orders_df['restaurant_id'] == restaurant['restaurant_id']]
    completed = rest_orders[rest_orders['status'] == 'completed']
    restaurants_df.at[idx, 'total_orders'] = len(completed)
    if len(rest_orders) > 0:
        cancellation_rate = len(rest_orders[rest_orders['status'] == 'cancelled']) / len(rest_orders)
        restaurants_df.at[idx, 'cancellation_rate'] = cancellation_rate

restaurants_df.to_csv('data/raw/restaurants.csv', index=False)

print('✓ Metrics updated')
