# File: update_user_metrics.py

import pandas as pd

def update_user_metrics(users_df: pd.DataFrame, orders_df: pd.DataFrame) -> pd.DataFrame:
    """
    Update user metrics based on their orders.
    
    Metrics updated:
    - first_order_date
    - last_order_date
    - total_orders
    - total_spend
    """
    print("Updating user metrics...")

    users_df = users_df.copy()

    # Ensure metric columns exist with correct dtype
    users_df['first_order_date'] = pd.to_datetime(users_df.get('first_order_date', pd.NaT))
    users_df['last_order_date'] = pd.to_datetime(users_df.get('last_order_date', pd.NaT))
    users_df['total_orders'] = users_df.get('total_orders', 0).astype(int)
    users_df['total_spend'] = users_df.get('total_spend', 0.0).astype(float)

    # Filter completed orders and ensure order_date is datetime
    completed_orders = orders_df[orders_df['status'] == 'completed'].copy()
    completed_orders['order_date'] = pd.to_datetime(completed_orders['order_date'])

    if completed_orders.empty:
        print("No completed orders found.")
        return users_df

    # Aggregate metrics by user_id
    user_metrics = completed_orders.groupby('user_id').agg(
        first_order_date=('order_date', 'min'),
        last_order_date=('order_date', 'max'),
        total_orders=('order_id', 'count'),
        total_spend=('order_value', 'sum')
    ).reset_index()

    # Merge metrics into users_df
    users_df = users_df.merge(user_metrics, on='user_id', how='left', suffixes=('', '_agg'))

    # Fill NaNs for users with no orders
    for col in ['first_order_date', 'last_order_date', 'total_orders', 'total_spend']:
        if col + '_agg' in users_df.columns:
            users_df[col] = users_df[col + '_agg'].combine_first(users_df[col])
            users_df.drop(columns=[col + '_agg'], inplace=True)

    print("User metrics updated.")
    return users_df


def update_restaurant_metrics(restaurants_df: pd.DataFrame, orders_df: pd.DataFrame) -> pd.DataFrame:
    """
    Update restaurant metrics based on their orders.
    
    Metrics updated:
    - total_orders
    - cancellation_rate
    """
    print("Updating restaurant metrics...")

    restaurants_df = restaurants_df.copy()

    # Ensure metric columns exist
    restaurants_df['total_orders'] = restaurants_df.get('total_orders', 0).astype(int)
    restaurants_df['cancellation_rate'] = restaurants_df.get('cancellation_rate', 0.0).astype(float)

    if orders_df.empty:
        print("No orders found.")
        return restaurants_df

    # Aggregate metrics by restaurant_id
    restaurant_metrics = orders_df.groupby('restaurant_id').agg(
        total_orders=('order_id', lambda x: (orders_df.loc[x.index, 'status'] == 'completed').sum()),
        cancelled_orders=('order_id', lambda x: (orders_df.loc[x.index, 'status'] == 'cancelled').sum()),
        total_orders_all=('order_id', 'count')
    ).reset_index()

    # Compute cancellation_rate safely
    restaurant_metrics['cancellation_rate'] = restaurant_metrics['cancelled_orders'] / restaurant_metrics['total_orders_all']

    # Merge into restaurants_df
    restaurants_df = restaurants_df.merge(restaurant_metrics[['restaurant_id', 'total_orders', 'cancellation_rate']],
                                          on='restaurant_id', how='left', suffixes=('', '_agg'))

    # Fill NaNs for restaurants with no orders
    for col in ['total_orders', 'cancellation_rate']:
        if col + '_agg' in restaurants_df.columns:
            restaurants_df[col] = restaurants_df[col + '_agg'].combine_first(restaurants_df[col])
            restaurants_df.drop(columns=[col + '_agg'], inplace=True)

    print("Restaurant metrics updated.")
    return restaurants_df
