import pandas as pd
import numpy as np
from datetime import datetime

CRISIS_START = datetime(2025, 6, 1)
CRISIS_END = datetime(2025, 6, 30)
RECOVERY_START = datetime(2025, 7, 1)

def get_phase(date):
    """Determine which phase the date belongs to"""
    if date < CRISIS_START:
        return 'Pre-Crisis'
    elif date <= CRISIS_END:
        return 'Crisis'
    else:
        return 'Recovery'

def analyze_order_patterns(orders_df):
    """Analyze order patterns across different phases"""
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
    orders_df['phase'] = orders_df['order_date'].apply(get_phase)
    
    completed_orders = orders_df[orders_df['status'] == 'completed']
    
    phase_analysis = completed_orders.groupby('phase').agg({
        'order_id': 'count',
        'order_value': ['mean', 'sum'],
        'user_id': 'nunique'
    }).round(2)
    
    phase_analysis.columns = ['total_orders', 'avg_order_value', 'total_revenue', 'unique_users']
    phase_analysis['orders_per_user'] = (phase_analysis['total_orders'] / phase_analysis['unique_users']).round(2)
    
    cancellation_by_phase = orders_df.groupby('phase').agg({
        'order_id': 'count',
        'status': lambda x: (x == 'cancelled').sum()
    })
    cancellation_by_phase['cancellation_rate'] = (
        cancellation_by_phase['status'] / cancellation_by_phase['order_id'] * 100
    ).round(2)
    
    phase_analysis['cancellation_rate'] = cancellation_by_phase['cancellation_rate']
    
    return phase_analysis.reset_index()

def get_daily_metrics(orders_df):
    """Calculate daily order metrics"""
    
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
    
    daily_metrics = orders_df.groupby('order_date').agg({
        'order_id': 'count',
        'order_value': 'sum',
        'user_id': 'nunique',
        'status': lambda x: (x == 'completed').sum()
    }).reset_index()
    
    daily_metrics.columns = ['date', 'total_orders', 'revenue', 'active_users', 'completed_orders']
    daily_metrics['completion_rate'] = (daily_metrics['completed_orders'] / daily_metrics['total_orders'] * 100).round(2)
    
    return daily_metrics

def get_cuisine_analysis(orders_df):
    """Analyze orders by cuisine type"""
    
    completed_orders = orders_df[orders_df['status'] == 'completed']
    
    cuisine_stats = completed_orders.groupby('cuisine_type').agg({
        'order_id': 'count',
        'order_value': ['mean', 'sum']
    }).round(2)
    
    cuisine_stats.columns = ['order_count', 'avg_value', 'total_revenue']
    cuisine_stats = cuisine_stats.sort_values('order_count', ascending=False)
    
    return cuisine_stats.reset_index()