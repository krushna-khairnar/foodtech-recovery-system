# 🔥 RecoverAI – Crisis Recovery Platform for Food-Tech Startups

## 🚀 Overview  
**RecoverAI** is an AI-powered analytics and prediction platform designed to help **food-tech startups recover from business crises** using data-driven insights.  
The platform provides interactive dashboards, predictive modeling, sentiment analysis, and automated reports — enabling founders to make smarter, faster recovery decisions.

---

## 🔥 Key Features  

### 📊 1. Interactive Analytics Dashboards  
- Customer segmentation & cohort analytics  
- Delivery performance & bottleneck tracking  
- Revenue insights & retention analysis  
- Real-time crisis monitoring dashboards  

### 🤖 2. Predictive Modeling  
- Churn prediction using **Random Forest & XGBoost**  
- Achieved **82% model accuracy**  
- Feature importance insights for decision-making  

### 💬 3. NLP Sentiment Analysis  
- Customer sentiment extraction from reviews  
- Uses **VADER** & **TextBlob**  
- Visual sentiment timelines & polarity trends  

### 🧪 4. Scenario Simulator  
Predict “what-if” outcomes for:  
- ✔ Pricing changes  
- ✔ Delivery optimization  
- ✔ Marketing strategies  

Helps startups choose the best recovery direction.

### 📄 5. Automated Reporting  
- One-click PDF report generation  
- Includes insights, predictions, and recommendations  
- Designed for stakeholders & executive teams  

---

## 🛠️ Tech Stack  

### **Frontend**
- Streamlit  
- Plotly, Altair, Folium  

### **Backend**
- FastAPI  
- REST APIs for ML, insights & reporting  

### **Machine Learning**
- Scikit-learn  
- XGBoost  
- VADER  
- TextBlob  

### **Database**
- PostgreSQL  

---

## 📂 Project Structure (Simplified)
RecoverAI/
│── streamlit_app/
│── backend/
│── models/
│── datasets/
│── reports/
│── README.md


---

## ⚙️ Installation & Setup  

### **1️⃣ Clone the repository**

### **2️⃣ Install backend dependencies**
cd backend
pip install -r requirements.txt
uvicorn main:app --reload


### **3️⃣ Install frontend (Streamlit)**
cd streamlit_app
pip install -r requirements.txt
streamlit run app.py

### **4️⃣ Configure Database**

- Create a PostgreSQL database  
- Update credentials inside `.env`  
- Run migrations / create tables  

---

## 👨‍💻 Contributors

- **Krushna Khairnar** – Backend (FastAPI), Frontend (Streamlit)  
- Team members from Hackathon
