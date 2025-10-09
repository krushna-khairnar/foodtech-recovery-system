## Execution Commands for Day 1
```bash
# day1_setup.sh

#!/bin/bash

echo "=========================================="
echo "DAY 1: FOUNDATION & CORE ANALYTICS"
echo "=========================================="

# Create directory structure
mkdir -p data/{raw,processed,synthetic}
touch data/raw/.gitkeep data/processed/.gitkeep data/synthetic/.gitkeep

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env

# Start database (Docker)
docker-compose up -d

# Wait for database
sleep 5

# Setup database schema
python scripts/setup_database.py

# Generate data
python scripts/generate_all_data.py

# Load data
python scripts/load_data.py

# Run tests
python scripts/run_tests.py

# Start dashboard
echo ""
echo "=========================================="
echo "Setup complete! Starting dashboard..."
echo "=========================================="
streamlit run streamlit_app/app.py