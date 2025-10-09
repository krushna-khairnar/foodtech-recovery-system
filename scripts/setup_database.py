#!/usr/bin/env python3

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.database.init_db import reset_database

if __name__ == "__main__":
    print("Setting up database...")
    reset_database()
    print("Database setup complete!")