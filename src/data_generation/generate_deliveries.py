import pandas as pd
import random
import numpy as np
from src.data_generation.crisis_simulator import get_sla_compliance
from src.config.settings import BENGALURU_AREAS

random.seed(42)
np.random.seed(42)

def generate_deliveries(orders_df):
    print(f"Generating deliveries for {len(orders_df)} orders...")
    
    completed_orders = orders_df[orders_df['status'] == 'completed'].copy()
    
    deliveries = []
    
    for idx, order in completed_orders.iterrows():
        order_date = pd.to_datetime(order['order_date'])
        sla_compliance_rate = get_sla_compliance(order_date)
        
        promised_time = random.choice([30, 35, 40, 45])
        
        sla_met = random.random() < sla_compliance_rate
        
        if sla_met:
            actual_time = random.randint(promised_time - 5, promised_time + 5)
        else:
            actual_time = random.randint(promised_time + 10, promised_time + 40)
        
        delay_reason = None
        if not sla_met:
            reasons = [
                'Restaurant preparation delay',
                'Traffic congestion',
                'Partner unavailable',
                'Weather conditions',
                'Wrong address'
            ]
            delay_reason = random.choice(reasons)
        
        delivery_rating = None
        if sla_met:
            delivery_rating = round(random.uniform(4.0, 5.0), 1)
        else:
            delivery_rating = round(random.uniform(2.0, 3.5), 1)
        
        delivery = {
            'delivery_id': len(deliveries) + 1,
            'order_id': order['order_id'],
            'partner_id': random.randint(1, 5000),
            'promised_time': promised_time,
            'actual_delivery_time': actual_time,
            'delivery_duration_mins': actual_time,
            'sla_met': sla_met,
            'delay_reason': delay_reason,
            'delivery_rating': delivery_rating,
            'zone': random.choice(BENGALURU_AREAS)
        }
        deliveries.append(delivery)
    
    df = pd.DataFrame(deliveries)
    print(f"Total deliveries generated: {len(df)}")
    print(f"SLA met: {len(df[df['sla_met'] == True])}")
    print(f"SLA missed: {len(df[df['sla_met'] == False])}")
    
    return df