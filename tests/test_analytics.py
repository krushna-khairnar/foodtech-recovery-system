import pytest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pandas as pd
from datetime import datetime
from src.analytics.customer_segmentation import calculate_rfm, get_segment_summary
from src.analytics.order_analysis import analyze_order_patterns, get_daily_metrics
from src.analytics.metrics import calculate_recovery_rate

@pytest.fixture
def sample_orders():
    """Create sample orders dataframe"""
    data = {
        'order_id': range(1, 101),
        'user_id': [i % 10 + 1 for i in range(100)],
        'restaurant_id': [i % 5 + 1 for i in range(100)],
        'order_date': pd.date_range(start='2025-01-01', periods=100, freq='D'),
        'order_value': [200 + i * 10 for i in range(100)],
        'status': ['completed'] * 90 + ['cancelled'] * 10
    }
    return pd.DataFrame(data)

def test_calculate_rfm(sample_orders):
    """Test RFM calculation"""
    rfm_df = calculate_rfm(sample_orders)
    
    assert 'user_id' in rfm_df.columns
    assert 'recency' in rfm_df.columns
    assert 'frequency' in rfm_df.columns
    assert 'monetary' in rfm_df.columns
    assert 'segment' in rfm_df.columns
    assert len(rfm_df) == sample_orders['user_id'].nunique()

def test_get_segment_summary(sample_orders):
    """Test segment summary"""
    rfm_df = calculate_rfm(sample_orders)
    summary = get_segment_summary(rfm_df)
    
    assert 'segment' in summary.columns
    assert 'customer_count' in summary.columns
    assert summary['customer_count'].sum() == len(rfm_df)

def test_analyze_order_patterns(sample_orders):
    """Test order pattern analysis"""
    phase_analysis = analyze_order_patterns(sample_orders)
    
    assert 'phase' in phase_analysis.columns
    assert 'total_orders' in phase_analysis.columns
    assert len(phase_analysis) > 0

def test_get_daily_metrics(sample_orders):
    """Test daily metrics calculation"""
    daily_metrics = get_daily_metrics(sample_orders)
    
    assert 'date' in daily_metrics.columns
    assert 'total_orders' in daily_metrics.columns
    assert 'active_users' in daily_metrics.columns
    assert len(daily_metrics) > 0

def test_calculate_recovery_rate(sample_orders):
    """Test recovery rate calculation"""
    recovery = calculate_recovery_rate(sample_orders)
    
    assert 'baseline_daily_orders' in recovery
    assert 'crisis_daily_orders' in recovery
    assert 'current_daily_orders' in recovery
    assert 'recovery_rate' in recovery
    assert isinstance(recovery['recovery_rate'], (int, float))