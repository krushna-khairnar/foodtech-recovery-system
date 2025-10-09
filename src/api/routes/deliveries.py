from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.config.database import get_db
from src.database.models import Delivery, Order
import pandas as pd

router = APIRouter()

@router.get("/sla-compliance")
def get_sla_compliance(db: Session = Depends(get_db)):
    """Get SLA compliance metrics"""
    
    total_deliveries = db.query(func.count(Delivery.delivery_id)).scalar()
    sla_met = db.query(func.count(Delivery.delivery_id)).filter(Delivery.sla_met == True).scalar()
    
    avg_delivery_time = db.query(func.avg(Delivery.delivery_duration_mins)).scalar()
    avg_promised_time = db.query(func.avg(Delivery.promised_time)).scalar()
    
    return {
        'total_deliveries': total_deliveries,
        'sla_met_count': sla_met,
        'sla_missed_count': total_deliveries - sla_met,
        'sla_compliance_rate': round((sla_met / total_deliveries * 100) if total_deliveries > 0 else 0, 2),
        'avg_delivery_time': round(float(avg_delivery_time or 0), 2),
        'avg_promised_time': round(float(avg_promised_time or 0), 2)
    }

@router.get("/zones")
def get_zone_performance(db: Session = Depends(get_db)):
    """Get delivery performance by zone"""
    
    results = db.query(
        Delivery.zone,
        func.count(Delivery.delivery_id).label('total_deliveries'),
        func.sum(func.cast(Delivery.sla_met, func.Integer())).label('sla_met_count'),
        func.avg(Delivery.delivery_duration_mins).label('avg_delivery_time'),
        func.avg(Delivery.delivery_rating).label('avg_rating')
    ).group_by(
        Delivery.zone
    ).all()
    
    return [{
        'zone': r.zone,
        'total_deliveries': r.total_deliveries,
        'sla_compliance_rate': round((r.sla_met_count / r.total_deliveries * 100) if r.total_deliveries > 0 else 0, 2),
        'avg_delivery_time': round(float(r.avg_delivery_time), 2),
        'avg_rating': round(float(r.avg_rating or 0), 2)
    } for r in results]

@router.get("/delays")
def get_delay_analysis(db: Session = Depends(get_db)):
    """Analyze delivery delays"""
    
    results = db.query(
        Delivery.delay_reason,
        func.count(Delivery.delivery_id).label('count')
    ).filter(
        Delivery.sla_met == False,
        Delivery.delay_reason.isnot(None)
    ).group_by(
        Delivery.delay_reason
    ).order_by(
        func.count(Delivery.delivery_id).desc()
    ).all()
    
    total_delays = sum(r.count for r in results)
    
    return [{
        'reason': r.delay_reason,
        'count': r.count,
        'percentage': round((r.count / total_delays * 100) if total_delays > 0 else 0, 2)
    } for r in results]

@router.get("/ratings")
def get_delivery_ratings(db: Session = Depends(get_db)):
    """Get delivery rating statistics"""
    
    avg_rating = db.query(func.avg(Delivery.delivery_rating)).filter(
        Delivery.delivery_rating.isnot(None)
    ).scalar()
    
    rating_distribution = db.query(
        func.round(Delivery.delivery_rating).label('rating'),
        func.count(Delivery.delivery_id).label('count')
    ).filter(
        Delivery.delivery_rating.isnot(None)
    ).group_by(
        func.round(Delivery.delivery_rating)
    ).order_by(
        func.round(Delivery.delivery_rating)
    ).all()
    
    return {
        'avg_rating': round(float(avg_rating or 0), 2),
        'distribution': [{
            'rating': int(r.rating),
            'count': r.count
        } for r in rating_distribution]
    }