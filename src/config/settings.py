import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/foodtech_recovery")
SQLITE_URL = "sqlite:///./foodtech_recovery.db"

CRISIS_START_DATE = "2025-06-01"
CRISIS_END_DATE = "2025-06-30"
PRE_CRISIS_START = "2025-01-01"
RECOVERY_END = "2025-10-10"

NUM_USERS = 100000
NUM_RESTAURANTS = 2000
NUM_ORDERS = 500000
NUM_REVIEWS = 50000
NUM_CAMPAIGNS = 20

BENGALURU_AREAS = [
    "Koramangala", "Indiranagar", "Whitefield", "Electronic City",
    "Marathahalli", "HSR Layout", "BTM Layout", "Jayanagar",
    "Malleshwaram", "Rajajinagar", "Yelahanka", "Hebbal"
]

CUISINE_TYPES = [
    "North Indian", "South Indian", "Chinese", "Continental",
    "Biryani", "Fast Food", "Pizza", "Desserts", "Beverages"
]