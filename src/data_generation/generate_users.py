from faker import Faker
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from src.config.settings import NUM_USERS, PRE_CRISIS_START, BENGALURU_AREAS

fake = Faker('en_IN')
Faker.seed(42)
random.seed(42)
np.random.seed(42)

def generate_users(num_users=NUM_USERS):
    print(f"Generating {num_users} users...")
    
    start_date = datetime.strptime(PRE_CRISIS_START, "%Y-%m-%d")
    end_date = datetime(2025, 5, 31)
    
    users = []
    
    for i in range(1, num_users + 1):
        signup_date = fake.date_between(start_date=start_date, end_date=end_date)
        
        user = {
            'user_id': i,
            'signup_date': signup_date,
            'city': 'Bengaluru',
            'area': random.choice(BENGALURU_AREAS),
            'pincode': fake.postcode(),
            'first_order_date': None,
            'last_order_date': None,
            'total_orders': 0,
            'total_spend': 0.0,
            'customer_segment': 'New',
            'churn_score': 0.0,
            'churn_predicted': False
        }
        users.append(user)
        
        if i % 10000 == 0:
            print(f"Generated {i} users...")
    
    df = pd.DataFrame(users)
    print(f"Total users generated: {len(df)}")
    return df