# 🚀 Quick Start Guide

## For Next Time - Simple Startup

Since the database and data are already set up, you only need to start the Streamlit app:

### Windows (PowerShell):
```powershell
.\venv\Scripts\Activate.ps1
streamlit run streamlit_app/app.py
```

### Windows (Command Prompt):
```cmd
venv\Scripts\activate
streamlit run streamlit_app/app.py
```

### Linux/Mac:
```bash
source venv/bin/activate
streamlit run streamlit_app/app.py
```

The app will be available at: **http://localhost:8501**

---

## Optional: Start FastAPI Backend (if needed)

If you need the API endpoints, run this in a separate terminal:

```powershell
.\venv\Scripts\Activate.ps1
uvicorn src.api.main:app --reload
```

API will be available at: **http://localhost:8000**
API docs at: **http://localhost:8000/docs**

---

## If You Need to Reset/Reload Data

Only run these if you need to regenerate or reload data:

```powershell
.\venv\Scripts\Activate.ps1

# Reset database (drops all tables and recreates)
python scripts/setup_database.py

# Generate new data (optional - data already exists)
python scripts/generate_all_data.py

# Load data into database
python scripts/load_data.py
```

---

## Current Setup Status

✅ Database: SQLite (`foodtech_recovery.db`)  
✅ Data loaded: 100K users, 2K restaurants, 411K orders, 50K reviews, 20 campaigns  
✅ Virtual environment: `venv/`  
✅ Dependencies: Installed

---

## Troubleshooting

**If Streamlit doesn't start:**
- Make sure virtual environment is activated
- Check if port 8501 is already in use
- Try: `streamlit run streamlit_app/app.py --server.port 8502`

**If you see database errors:**
- The SQLite database file should be in the project root: `foodtech_recovery.db`
- If missing, run: `python scripts/setup_database.py` then `python scripts/load_data.py`

