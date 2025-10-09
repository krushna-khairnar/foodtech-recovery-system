import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def calculate_recovery_rate(orders_df):
    """Calculate recovery rate compared to baseline"""
    
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
    
    pre_crisis = orders_df[orders_df['order_date'] < datetime(2025, 6, 1)]
    baseline_daily_orders = len(pre_crisis) / len(pre_crisis['order_date'].unique())
    
    crisis = orders_df[
        (orders_df['order_date'] >= datetime(2025, 6, 1)) & 
        (orders_df['order_date'] <= datetime(2025, 6, 30))
    ]
    crisis_daily_orders = len(crisis) / len(crisis['order_date'].unique()) if len(crisis) > 0 else 0
    
    recovery = orders_df[orders_df['order_date'] >= datetime(2025, 7, 1)]
    if len(recovery) > 0:
        current_daily_orders = len(recovery) / len(recovery['order_date'].unique())
    else:
        current_daily_orders = crisis_daily_orders
    
    if baseline_daily_orders > crisis_daily_orders:
        recovery_rate = ((current_daily_orders - crisis_daily_orders) / 
                        (baseline_daily_orders - crisis_daily_orders) * 100)
    else:
        recovery_rate = 0
    
    return {
        'baseline_daily_orders': round(baseline_daily_orders, 2),
        'crisis_daily_orders': round(crisis_daily_orders, 2),
        'current_daily_orders': round(current_daily_orders, 2),
        'recovery_rate': round(recovery_rate, 2)
    }

def calculate_dau_metrics(orders_df):
    """Calculate Daily Active Users metrics"""
    
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
    
    daily_users = orders_df.groupby('order_date')['user_id'].nunique().reset_index()
    daily_users.columns = ['date', 'dau']
    
    return daily_users

def calculate_retention_metrics(orders_df):
    """Calculate customer retention metrics"""
    
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
    
    user_orders = orders_df.groupby('user_id')['order_date'].agg(['min', 'max', 'count']).reset_index()
    user_orders.columns = ['user_id', 'first_order', 'last_order', 'total_orders']
    
    user_orders['days_active'] = (user_orders['last_order'] - user_orders['first_order']).dt.days
    
    repeat_customers = len(user_orders[user_orders['total_orders'] > 1])
    total_customers = len(user_orders)
    
    retention_rate = (repeat_customers / total_customers * 100) if total_customers > 0 else 0
    
    return {
        'total_customers': total_customers,
        'repeat_customers': repeat_customers,
        'retention_rate': round(retention_rate, 2),
        'avg_orders_per_customer': round(user_orders['total_orders'].mean(), 2)
    }