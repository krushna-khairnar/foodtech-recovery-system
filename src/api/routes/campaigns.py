from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.config.database import get_db
from src.database.models import Campaign, Order

router = APIRouter()

@router.get("/performance")
def get_campaign_performance(db: Session = Depends(get_db)):
    """Get campaign performance metrics"""
    
    campaigns = db.query(Campaign).all()
    
    result = []
    for campaign in campaigns:
        orders = db.query(Order).filter(Order.campaign_id == campaign.campaign_id).all()
        
        conversions = len([o for o in orders if o.status == 'completed'])
        revenue = sum([float(o.order_value) for o in orders if o.status == 'completed'])
        
        roi = ((revenue - float(campaign.budget)) / float(campaign.budget) * 100) if campaign.budget > 0 else 0
        
        result.append({
            'campaign_id': campaign.campaign_id,
            'campaign_name': campaign.campaign_name,
            'campaign_type': campaign.campaign_type,
            'target_segment': campaign.target_segment,
            'start_date': campaign.start_date.isoformat(),
            'end_date': campaign.end_date.isoformat(),
            'budget': float(campaign.budget),
            'reach': campaign.reach,
            'conversions': conversions,
            'revenue': round(revenue, 2),
            'roi': round(roi, 2)
        })
    
    return result

@router.get("/{campaign_id}")
def get_campaign_details(campaign_id: int, db: Session = Depends(get_db)):
    """Get detailed campaign information"""
    
    campaign = db.query(Campaign).filter(Campaign.campaign_id == campaign_id).first()
    
    if not campaign:
        return {"error": "Campaign not found"}
    
    orders = db.query(Order).filter(Order.campaign_id == campaign_id).all()
    
    conversions = len([o for o in orders if o.status == 'completed'])
    revenue = sum([float(o.order_value) for o in orders if o.status == 'completed'])
    
    return {
        'campaign_id': campaign.campaign_id,
        'campaign_name': campaign.campaign_name,
        'campaign_type': campaign.campaign_type,
        'target_segment': campaign.target_segment,
        'discount_percentage': float(campaign.discount_percentage) if campaign.discount_percentage else 0,
        'channel': campaign.channel,
        'budget': float(campaign.budget),
        'reach': campaign.reach,
        'conversions': conversions,
        'conversion_rate': round((conversions / campaign.reach * 100) if campaign.reach > 0 else 0, 2),
        'revenue': round(revenue, 2),
        'roi': round(((revenue - float(campaign.budget)) / float(campaign.budget) * 100) if campaign.budget > 0 else 0, 2)
    }