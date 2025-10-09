from faker import Faker
import pandas as pd
import random
from datetime import datetime, timedelta
from src.config.settings import NUM_RESTAURANTS, BENGALURU_AREAS, CUISINE_TYPES, PRE_CRISIS_START

fake = Faker('en_IN')
Faker.seed(42)
random.seed(42)

def generate_restaurants(num_restaurants=NUM_RESTAURANTS):
    print(f"Generating {num_restaurants} restaurants...")
    
    restaurants = []
    
    restaurant_names = [
        "Biryani House", "Spice Garden", "Royal Kitchen", "Food Paradise",
        "Tasty Treats", "Green Leaf", "Quick Bites", "Fast Food Corner",
        "Dosa Point", "Pizza Hub", "Burger Zone", "Chinese Wok",
        "Curry Delight", "Tandoor Times", "Sweet Corner", "Cafe Coffee",
        "South Spice", "North Flavors", "Continental Kitchen", "Dessert Bar"
    ]
    
    for i in range(1, num_restaurants + 1):
        base_name = random.choice(restaurant_names)
        name = f"{base_name} {i}" if i > 20 else base_name
        
        partnership_start = fake.date_between(
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2025, 5, 31)
        )
        
        restaurant = {
            'restaurant_id': i,
            'name': name,
            'cuisine_type': random.choice(CUISINE_TYPES),
            'city': 'Bengaluru',
            'area': random.choice(BENGALURU_AREAS),
            'pincode': fake.postcode(),
            'avg_rating': round(random.uniform(3.5, 4.8), 2),
            'total_orders': 0,
            'avg_preparation_time': random.randint(20, 45),
            'cancellation_rate': round(random.uniform(0.01, 0.05), 4),
            'partnership_start_date': partnership_start,
            'partner_tier': random.choice(['Gold', 'Silver', 'Bronze', 'Platinum']),
            'performance_score': round(random.uniform(50, 95), 2)
        }
        restaurants.append(restaurant)
    
    df = pd.DataFrame(restaurants)
    print(f"Total restaurants generated: {len(df)}")
    return df