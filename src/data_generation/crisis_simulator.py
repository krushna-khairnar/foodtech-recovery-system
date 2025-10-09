import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

random.seed(42)
np.random.seed(42)

CRISIS_START = datetime(2025, 6, 1)
CRISIS_END = datetime(2025, 6, 30)
RECOVERY_START = datetime(2025, 7, 1)

def get_crisis_multiplier(order_date):
    """Returns order volume multiplier based on crisis phase"""
    if order_date < CRISIS_START:
        return 1.0
    elif order_date <= CRISIS_END:
        days_into_crisis = (order_date - CRISIS_START).days
        if days_into_crisis < 7:
            return 0.7
        elif days_into_crisis < 14:
            return 0.35
        elif days_into_crisis < 21:
            return 0.30
        else:
            return 0.32
    else:
        days_into_recovery = (order_date - RECOVERY_START).days
        weeks_recovery = days_into_recovery // 7
        recovery_rate = min(0.32 + (weeks_recovery * 0.08), 0.8)
        return recovery_rate

def get_cancellation_rate(order_date):
    """Returns cancellation rate based on crisis phase"""
    if order_date < CRISIS_START:
        return 0.05
    elif order_date <= CRISIS_END:
        return 0.35
    else:
        days_into_recovery = (order_date - RECOVERY_START).days
        weeks_recovery = days_into_recovery // 7
        rate = max(0.35 - (weeks_recovery * 0.03), 0.08)
        return rate

def get_sla_compliance(order_date):
    """Returns SLA compliance rate based on crisis phase"""
    if order_date < CRISIS_START:
        return 0.85
    elif order_date <= CRISIS_END:
        return 0.50
    else:
        days_into_recovery = (order_date - RECOVERY_START).days
        weeks_recovery = days_into_recovery // 7
        rate = min(0.50 + (weeks_recovery * 0.03), 0.78)
        return rate

def get_avg_sentiment(order_date):
    """Returns average sentiment score based on crisis phase"""
    if order_date < CRISIS_START:
        return 0.6
    elif order_date <= CRISIS_END:
        return -0.4
    else:
        days_into_recovery = (order_date - RECOVERY_START).days
        weeks_recovery = days_into_recovery // 7
        score = min(-0.4 + (weeks_recovery * 0.08), 0.2)
        return score

def apply_crisis_impact(df, order_date_col='order_date'):
    """Apply crisis simulation logic to dataframe"""
    df[order_date_col] = pd.to_datetime(df[order_date_col])
    
    df['crisis_multiplier'] = df[order_date_col].apply(get_crisis_multiplier)
    df['cancellation_rate'] = df[order_date_col].apply(get_cancellation_rate)
    df['sla_compliance'] = df[order_date_col].apply(get_sla_compliance)
    df['expected_sentiment'] = df[order_date_col].apply(get_avg_sentiment)
    
    return df