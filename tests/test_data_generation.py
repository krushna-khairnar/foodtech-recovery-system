import pytest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.data_generation.generate_users import generate_users
from src.data_generation.generate_restaurants import generate_restaurants
from src.data_generation.crisis_simulator import get_crisis_multiplier, get_cancellation_rate
from datetime import datetime

def test_generate_users():
    """Test user generation"""
    users_df = generate_users(num_users=100)
    
    assert len(users_df) == 100
    assert 'user_id' in users_df.columns
    assert 'signup_date' in users_df.columns
    assert users_df['user_id'].nunique() == 100

def test_generate_restaurants():
    """Test restaurant generation"""
    restaurants_df = generate_restaurants(num_restaurants=50)
    
    assert len(restaurants_df) == 50
    assert 'restaurant_id' in restaurants_df.columns
    assert 'cuisine_type' in restaurants_df.columns
    assert restaurants_df['restaurant_id'].nunique() == 50

def test_crisis_multiplier():
    """Test crisis multiplier function"""
    
    pre_crisis = get_crisis_multiplier(datetime(2025, 5, 15))
    assert pre_crisis == 1.0
    
    crisis = get_crisis_multiplier(datetime(2025, 6, 15))
    assert crisis < 0.5
    
    recovery = get_crisis_multiplier(datetime(2025, 8, 15))
    assert recovery > 0.3
    assert recovery < 1.0

def test_cancellation_rate():
    """Test cancellation rate function"""
    
    pre_crisis_rate = get_cancellation_rate(datetime(2025, 5, 15))
    assert pre_crisis_rate < 0.1
    
    crisis_rate = get_cancellation_rate(datetime(2025, 6, 15))
    assert crisis_rate > 0.2
    
    recovery_rate = get_cancellation_rate(datetime(2025, 8, 15))
    assert recovery_rate < crisis_rate