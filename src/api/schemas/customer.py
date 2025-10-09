from pydantic import BaseModel
from typing import Optional
from datetime import date

class CustomerBase(BaseModel):
    user_id: int
    signup_date: date
    city: str
    area: str

class CustomerDetail(CustomerBase):
    total_orders: int
    total_spend: float
    customer_segment: str
    churn_score: float
    first_order_date: Optional[date]
    last_order_date: Optional[date]
    
    class Config:
        from_attributes = True

class ChurnPrediction(BaseModel):
    user_id: int
    churn_probability: float
    risk_level: str
    top_factors: list