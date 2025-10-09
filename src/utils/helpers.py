import pandas as pd
import numpy as np
from datetime import datetime

def format_currency(value):
    """Format number as Indian currency"""
    return f"₹{value:,.2f}"

def format_percentage(value):
    """Format number as percentage"""
    return f"{value:.2f}%"

def calculate_growth_rate(current, previous):
    """Calculate growth rate between two values"""
    if previous == 0:
        return 0
    return ((current - previous) / previous * 100)

def get_date_range_label(start_date, end_date):
    """Generate label for date range"""
    if isinstance(start_date, str):
        start_date = pd.to_datetime(start_date)
    if isinstance(end_date, str):
        end_date = pd.to_datetime(end_date)
    
    return f"{start_date.strftime('%b %d, %Y')} - {end_date.strftime('%b %d, %Y')}"

def safe_divide(numerator, denominator, default=0):
    """Safely divide two numbers"""
    if denominator == 0:
        return default
    return numerator / denominator