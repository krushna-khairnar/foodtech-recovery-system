from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.config.database import get_db
from src.database.models import User, Order
from typing import List, Optional
import pandas as pd
from src.analytics.customer_segmentation import calculate_rfm

router = APIRouter()

@router.get("/segments")
def get_customer_segments(db: Session = Depends(get_db)):
    """Get customer segmentation summary"""
    
    orders = db.query(Order).all()
    orders_data = [{
        'order_id': o.order_id,
        'user_id': o.user_id,
        'order_date': o.order_date,
        'order_value': float(o.order_value),
        'status': o.status
    } for o in orders]
    
    orders_df = pd.DataFrame(orders_data)
    rfm_df = calculate_rfm(orders_df)
    
    segment_summary = rfm_df.groupby('segment').agg({
        'user_id': 'count',
        'monetary': ['mean', 'sum'],
        'frequency': 'mean'
    }).round(2)
    
    result = []
    for segment in segment_summary.index:
        result.append({
            'segment': segment,
            'customer_count': int(segment_summary.loc[segment, ('user_id', 'count')]),
            'avg_monetary': float(segment_summary.loc[segment, ('monetary', 'mean')]),
            'total_monetary': float(segment_summary.loc[segment, ('monetary', 'sum')]),
            'avg_frequency': float(segment_summary.loc[segment, ('frequency', 'mean')])
        })
    
    return result

@router.get("/churn-risk")
def get_churn_risk_customers(limit: int = 100, db: Session = Depends(get_db)):
    """Get customers at high churn risk"""
    
    users = db.query(User).filter(User.churn_score > 0.7).limit(limit).all()
    
    return [{
        'user_id': u.user_id,
        'churn_score': float(u.churn_score),
        'total_orders': u.total_orders,
        'total_spend': float(u.total_spend),
        'last_order_date': u.last_order_date.isoformat() if u.last_order_date else None,
        'customer_segment': u.customer_segment
    } for u in users]

@router.get("/{user_id}")
def get_customer_details(user_id: int, db: Session = Depends(get_db)):
    """Get detailed customer information"""
    
    user = db.query(User).filter(User.user_id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    orders = db.query(Order).filter(Order.user_id == user_id).all()
    
    return {
        'user_id': user.user_id,
        'signup_date': user.signup_date.isoformat(),
        'area': user.area,
        'total_orders': user.total_orders,
        'total_spend': float(user.total_spend),
        'customer_segment': user.customer_segment,
        'churn_score': float(user.churn_score),
        'first_order_date': user.first_order_date.isoformat() if user.first_order_date else None,
        'last_order_date': user.last_order_date.isoformat() if user.last_order_date else None,
        'recent_orders': len([o for o in orders if o.order_date >= pd.Timestamp.now() - pd.Timedelta(days=30)])
    }

@router.get("/stats/overview")
def get_customer_overview(db: Session = Depends(get_db)):
    """Get overall customer statistics"""
    
    total_customers = db.query(func.count(User.user_id)).scalar()
    active_customers = db.query(func.count(User.user_id)).filter(User.total_orders > 0).scalar()
    avg_orders = db.query(func.avg(User.total_orders)).scalar()
    avg_spend = db.query(func.avg(User.total_spend)).scalar()
    
    return {
        'total_customers': total_customers,
        'active_customers': active_customers,
        'avg_orders_per_customer': round(float(avg_orders or 0), 2),
        'avg_spend_per_customer': round(float(avg_spend or 0), 2)
    }