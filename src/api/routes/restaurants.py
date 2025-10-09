from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.config.database import get_db
from src.database.models import Restaurant, Order
import pandas as pd

router = APIRouter()

@router.get("/performance")
def get_restaurant_performance(limit: int = 50, db: Session = Depends(get_db)):
    """Get top performing restaurants"""
    
    results = db.query(
        Restaurant.restaurant_id,
        Restaurant.name,
        Restaurant.cuisine_type,
        Restaurant.area,
        Restaurant.avg_rating,
        Restaurant.performance_score,
        func.count(Order.order_id).label('total_orders'),
        func.sum(Order.order_value).label('total_revenue')
    ).join(
        Order, Restaurant.restaurant_id == Order.restaurant_id
    ).filter(
        Order.status == 'completed'
    ).group_by(
        Restaurant.restaurant_id
    ).order_by(
        func.sum(Order.order_value).desc()
    ).limit(limit).all()
    
    return [{
        'restaurant_id': r.restaurant_id,
        'name': r.name,
        'cuisine_type': r.cuisine_type,
        'area': r.area,
        'avg_rating': float(r.avg_rating),
        'performance_score': float(r.performance_score),
        'total_orders': r.total_orders,
        'total_revenue': round(float(r.total_revenue), 2)
    } for r in results]

@router.get("/{restaurant_id}")
def get_restaurant_details(restaurant_id: int, db: Session = Depends(get_db)):
    """Get detailed restaurant information"""
    
    restaurant = db.query(Restaurant).filter(Restaurant.restaurant_id == restaurant_id).first()
    
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    order_stats = db.query(
        func.count(Order.order_id).label('total_orders'),
        func.sum(Order.order_value).label('total_revenue'),
        func.avg(Order.order_value).label('avg_order_value')
    ).filter(
        Order.restaurant_id == restaurant_id,
        Order.status == 'completed'
    ).first()
    
    return {
        'restaurant_id': restaurant.restaurant_id,
        'name': restaurant.name,
        'cuisine_type': restaurant.cuisine_type,
        'area': restaurant.area,
        'avg_rating': float(restaurant.avg_rating),
        'avg_preparation_time': restaurant.avg_preparation_time,
        'cancellation_rate': float(restaurant.cancellation_rate),
        'performance_score': float(restaurant.performance_score),
        'partner_tier': restaurant.partner_tier,
        'total_orders': order_stats.total_orders or 0,
        'total_revenue': round(float(order_stats.total_revenue or 0), 2),
        'avg_order_value': round(float(order_stats.avg_order_value or 0), 2)
    }

@router.get("/stats/by-area")
def get_restaurants_by_area(db: Session = Depends(get_db)):
    """Get restaurant statistics by area"""
    
    results = db.query(
        Restaurant.area,
        func.count(Restaurant.restaurant_id).label('restaurant_count'),
        func.avg(Restaurant.avg_rating).label('avg_rating'),
        func.avg(Restaurant.performance_score).label('avg_performance')
    ).group_by(
        Restaurant.area
    ).order_by(
        func.count(Restaurant.restaurant_id).desc()
    ).all()
    
    return [{
        'area': r.area,
        'restaurant_count': r.restaurant_count,
        'avg_rating': round(float(r.avg_rating), 2),
        'avg_performance': round(float(r.avg_performance), 2)
    } for r in results]

@router.get("/stats/by-cuisine")
def get_restaurants_by_cuisine(db: Session = Depends(get_db)):
    """Get restaurant statistics by cuisine"""
    
    results = db.query(
        Restaurant.cuisine_type,
        func.count(Restaurant.restaurant_id).label('restaurant_count'),
        func.avg(Restaurant.avg_rating).label('avg_rating')
    ).group_by(
        Restaurant.cuisine_type
    ).order_by(
        func.count(Restaurant.restaurant_id).desc()
    ).all()
    
    return [{
        'cuisine_type': r.cuisine_type,
        'restaurant_count': r.restaurant_count,
        'avg_rating': round(float(r.avg_rating), 2)
    } for r in results]