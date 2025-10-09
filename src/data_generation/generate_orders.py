from faker import Faker
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from src.config.settings import NUM_ORDERS, PRE_CRISIS_START, RECOVERY_END
from src.data_generation.crisis_simulator import get_crisis_multiplier, get_cancellation_rate

fake = Faker()
Faker.seed(42)
random.seed(42)
np.random.seed(42)

def generate_orders(users_df, restaurants_df, num_orders=NUM_ORDERS):
    print(f"Generating {num_orders} orders...")
    
    start_date = datetime.strptime(PRE_CRISIS_START, "%Y-%m-%d")
    end_date = datetime.strptime(RECOVERY_END, "%Y-%m-%d")
    
    date_range = pd.date_range(start=start_date, end=end_date, freq='D')
    
    orders = []
    order_id = 1
    
    active_users = users_df['user_id'].tolist()
    restaurants = restaurants_df['restaurant_id'].tolist()
    cuisine_types = restaurants_df['cuisine_type'].unique().tolist()
    
    for current_date in date_range:
        multiplier = get_crisis_multiplier(current_date)
        cancellation_rate = get_cancellation_rate(current_date)
        
        base_daily_orders = int((num_orders / len(date_range)))
        daily_orders = int(base_daily_orders * multiplier)
        
        for _ in range(daily_orders):
            user_id = random.choice(active_users)
            restaurant_id = random.choice(restaurants)
            
            order_value = round(random.uniform(150, 1200), 2)
            status = 'cancelled' if random.random() < cancellation_rate else 'completed'
            
            cancellation_reason = None
            if status == 'cancelled':
                reasons = [
                    'Restaurant unavailable',
                    'Delivery partner not found',
                    'User cancelled',
                    'Food safety concern',
                    'Long wait time'
                ]
                cancellation_reason = random.choice(reasons)
            
            order = {
                'order_id': order_id,
                'user_id': user_id,
                'restaurant_id': restaurant_id,
                'order_date': current_date.date(),
                'order_time': fake.time(),
                'order_value': order_value,
                'status': status,
                'cancellation_reason': cancellation_reason,
                'cuisine_type': random.choice(cuisine_types),
                'items_count': random.randint(1, 5),
                'campaign_id': None
            }
            orders.append(order)
            order_id += 1
        
        if current_date.day == 1:
            print(f"Generated orders for {current_date.strftime('%Y-%m')}")
    
    df = pd.DataFrame(orders)
    print(f"Total orders generated: {len(df)}")
    print(f"Completed orders: {len(df[df['status'] == 'completed'])}")
    print(f"Cancelled orders: {len(df[df['status'] == 'cancelled'])}")
    
    return df