import pandas as pd
from datetime import datetime, timedelta
import random

random.seed(42)

def generate_campaigns(num_campaigns=20):
    """Generate campaign data"""
    print(f"Generating {num_campaigns} campaigns...")
    
    campaign_types = ['Win-back', 'Loyalty', 'First Order', 'Referral', 'Restaurant Promotion']
    segments = ['Champions', 'Loyal', 'At-Risk', 'New', 'Lost', 'All']
    channels = ['Email', 'Push', 'SMS', 'In-App']
    
    campaigns = []
    
    for i in range(1, num_campaigns + 1):
        campaign_type = random.choice(campaign_types)
        target_segment = random.choice(segments)
        
        if i <= 8:
            start_date = datetime(2025, random.randint(1, 5), random.randint(1, 28))
        elif i <= 14:
            start_date = datetime(2025, 6, random.randint(1, 28))
        else:
            start_date = datetime(2025, random.randint(7, 10), random.randint(1, 28))
        
        duration = random.randint(7, 30)
        end_date = start_date + timedelta(days=duration)
        
        discount = random.choice([10, 15, 20, 25, 30, 40, 50])
        budget = random.randint(50000, 500000)
        reach = random.randint(5000, 50000)
        
        campaign = {
            'campaign_id': i,
            'campaign_name': f"{campaign_type} - {target_segment} - {start_date.strftime('%b %Y')}",
            'campaign_type': campaign_type,
            'start_date': start_date.date(),
            'end_date': end_date.date(),
            'target_segment': target_segment,
            'discount_percentage': discount,
            'channel': random.choice(channels),
            'budget': budget,
            'reach': reach,
            'conversions': 0,
            'revenue_generated': 0.0
        }
        campaigns.append(campaign)
    
    df = pd.DataFrame(campaigns)
    print(f"Total campaigns generated: {len(df)}")
    
    return df