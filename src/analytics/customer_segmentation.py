import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def calculate_rfm(orders_df, reference_date=None):
    """Calculate RFM scores for customers"""
    
    # Ensure order_date is datetime
    orders_df['order_date'] = pd.to_datetime(orders_df['order_date'])
    
    if reference_date is None:
        reference_date = orders_df['order_date'].max()  # Timestamp
    
    if isinstance(reference_date, str):
        reference_date = pd.to_datetime(reference_date)
    
    completed_orders = orders_df[orders_df['status'] == 'completed'].copy()
    
    # Calculate recency in days
    rfm = completed_orders.groupby('user_id').agg({
        'order_date': lambda x: (reference_date - pd.to_datetime(x.max())).days,
        'order_id': 'count',
        'order_value': 'sum'
    }).reset_index()
    
    rfm.columns = ['user_id', 'recency', 'frequency', 'monetary']
    
    # Calculate RFM scores
    rfm['R_score'] = pd.qcut(rfm['recency'], q=5, labels=[5,4,3,2,1], duplicates='drop').astype(int)
    rfm['F_score'] = pd.qcut(rfm['frequency'].rank(method='first'), q=5, labels=[1,2,3,4,5], duplicates='drop').astype(int)
    rfm['M_score'] = pd.qcut(rfm['monetary'].rank(method='first'), q=5, labels=[1,2,3,4,5], duplicates='drop').astype(int)
    
    rfm['RFM_Score'] = rfm['R_score'] + rfm['F_score'] + rfm['M_score']
    
    # Assign segments
    def assign_segment(row):
        if row['R_score'] >= 4 and row['F_score'] >= 4 and row['M_score'] >= 4:
            return 'Champions'
        elif row['F_score'] >= 4 and row['R_score'] >= 3:
            return 'Loyal'
        elif row['F_score'] >= 4 and row['R_score'] <= 2:
            return 'At-Risk'
        elif row['R_score'] <= 2 and row['F_score'] <= 2:
            return 'Lost'
        elif row['frequency'] <= 3:
            return 'New'
        else:
            return 'Regular'
    
    rfm['segment'] = rfm.apply(assign_segment, axis=1)
    
    return rfm
    
    if reference_date is None:
        reference_date = orders_df['order_date'].max()
    
    if isinstance(reference_date, str):
        reference_date = pd.to_datetime(reference_date)
    
    completed_orders = orders_df[orders_df['status'] == 'completed'].copy()
    
    rfm = completed_orders.groupby('user_id').agg({
        'order_date': lambda x: (reference_date - pd.to_datetime(x.max())).days,
        'order_id': 'count',
        'order_value': 'sum'
    }).reset_index()
    
    rfm.columns = ['user_id', 'recency', 'frequency', 'monetary']
    
    rfm['R_score'] = pd.qcut(rfm['recency'], q=5, labels=[5, 4, 3, 2, 1], duplicates='drop')
    rfm['F_score'] = pd.qcut(rfm['frequency'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5], duplicates='drop')
    rfm['M_score'] = pd.qcut(rfm['monetary'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5], duplicates='drop')
    
    rfm['R_score'] = rfm['R_score'].astype(int)
    rfm['F_score'] = rfm['F_score'].astype(int)
    rfm['M_score'] = rfm['M_score'].astype(int)
    
    rfm['RFM_Score'] = rfm['R_score'] + rfm['F_score'] + rfm['M_score']
    
    def assign_segment(row):
        if row['R_score'] >= 4 and row['F_score'] >= 4 and row['M_score'] >= 4:
            return 'Champions'
        elif row['F_score'] >= 4 and row['R_score'] >= 3:
            return 'Loyal'
        elif row['F_score'] >= 4 and row['R_score'] <= 2:
            return 'At-Risk'
        elif row['R_score'] <= 2 and row['F_score'] <= 2:
            return 'Lost'
        elif row['frequency'] <= 3:
            return 'New'
        else:
            return 'Regular'
    
    rfm['segment'] = rfm.apply(assign_segment, axis=1)
    
    return rfm

def get_segment_summary(rfm_df):
    """Get summary statistics for each segment"""
    summary = rfm_df.groupby('segment').agg({
        'user_id': 'count',
        'monetary': ['mean', 'sum'],
        'frequency': 'mean',
        'recency': 'mean'
    }).round(2)
    
    summary.columns = ['customer_count', 'avg_monetary', 'total_monetary', 'avg_frequency', 'avg_recency']
    summary = summary.reset_index()
    
    return summary