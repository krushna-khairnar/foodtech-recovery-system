from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.config.database import get_db
from src.database.models import Order
from datetime import datetime, date
from typing import Optional
import pandas as pd

router = APIRouter()

@router.get("/trends")
def get_order_trends(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get order trends over time"""
    
    query = db.query(Order)
    
    if start_date:
        query = query.filter(Order.order_date >= datetime.strptime(start_date, "%Y-%m-%d").date())
    if end_date:
        query = query.filter(Order.order_date <= datetime.strptime(end_date, "%Y-%m-%d").date())
    
    orders = query.all()
    
    orders_data = [{
        'order_date': o.order_date,
        'order_value': float(o.order_value),
        'status': o.status
    } for o in orders]
    
    df = pd.DataFrame(orders_data)
    
    if len(df) == 0:
        return []
    
    daily = df.groupby('order_date').agg({
        'order_value': ['count', 'sum', 'mean']
    }).reset_index()
    
    result = []
    for _, row in daily.iterrows():
        result.append({
            'date': row['order_date'].isoformat(),
            'order_count': int(row[('order_value', 'count')]),
            'total_revenue': float(row[('order_value', 'sum')]),
            'avg_order_value': float(row[('order_value', 'mean')])
        })
    
    return result

@router.get("/metrics")
def get_order_metrics(db: Session = Depends(get_db)):
    """Get aggregate order metrics"""
    
    total_orders = db.query(func.count(Order.order_id)).scalar()
    completed_orders = db.query(func.count(Order.order_id)).filter(Order.status == 'completed').scalar()
    cancelled_orders = db.query(func.count(Order.order_id)).filter(Order.status == 'cancelled').scalar()
    
    avg_order_value = db.query(func.avg(Order.order_value)).filter(Order.status == 'completed').scalar()
    total_revenue = db.query(func.sum(Order.order_value)).filter(Order.status == 'completed').scalar()
    
    return {
        'total_orders': total_orders,
        'completed_orders': completed_orders,
        'cancelled_orders': cancelled_orders,
        'completion_rate': round((completed_orders / total_orders * 100) if total_orders > 0 else 0, 2),
        'cancellation_rate': round((cancelled_orders / total_orders * 100) if total_orders > 0 else 0, 2),
        'avg_order_value': round(float(avg_order_value or 0), 2),
        'total_revenue': round(float(total_revenue or 0), 2)
    }

@router.get("/by-cuisine")
def get_orders_by_cuisine(db: Session = Depends(get_db)):
    """Get order statistics by cuisine type"""
    
    results = db.query(
        Order.cuisine_type,
        func.count(Order.order_id).label('order_count'),
        func.avg(Order.order_value).label('avg_value'),
        func.sum(Order.order_value).label('total_revenue')
    ).filter(
        Order.status == 'completed'
    ).group_by(
        Order.cuisine_type
    ).all()
    
    return [{
        'cuisine_type': r.cuisine_type,
        'order_count': r.order_count,
        'avg_value': round(float(r.avg_value), 2),
        'total_revenue': round(float(r.total_revenue), 2)
    } for r in results]

@router.get("/cancellation-analysis")
def get_cancellation_analysis(db: Session = Depends(get_db)):
    """Analyze order cancellations"""
    
    results = db.query(
        Order.cancellation_reason,
        func.count(Order.order_id).label('count')
    ).filter(
        Order.status == 'cancelled',
        Order.cancellation_reason.isnot(None)
    ).group_by(
        Order.cancellation_reason
    ).order_by(
        func.count(Order.order_id).desc()
    ).all()
    
    total_cancelled = sum(r.count for r in results)
    
    return [{
        'reason': r.cancellation_reason,
        'count': r.count,
        'percentage': round((r.count / total_cancelled * 100) if total_cancelled > 0 else 0, 2)
    } for r in results]