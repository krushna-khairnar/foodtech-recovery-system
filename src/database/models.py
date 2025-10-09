from sqlalchemy import Column, Integer, String, Float, Boolean, Date, Time, DateTime, ForeignKey, Text, DECIMAL
from sqlalchemy.orm import relationship
from src.config.database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"
    
    user_id = Column(Integer, primary_key=True, index=True)
    signup_date = Column(Date, nullable=False)
    city = Column(String(100), default="Bengaluru")
    pincode = Column(String(10))
    area = Column(String(100))
    first_order_date = Column(Date)
    last_order_date = Column(Date)
    total_orders = Column(Integer, default=0)
    total_spend = Column(DECIMAL(10, 2), default=0.0)
    customer_segment = Column(String(50))
    churn_score = Column(Float, default=0.0)
    churn_predicted = Column(Boolean, default=False)
    
    orders = relationship("Order", back_populates="user")
    reviews = relationship("Review", back_populates="user")

class Restaurant(Base):
    __tablename__ = "restaurants"
    
    restaurant_id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    cuisine_type = Column(String(100))
    city = Column(String(100), default="Bengaluru")
    area = Column(String(100))
    pincode = Column(String(10))
    avg_rating = Column(Float, default=4.0)
    total_orders = Column(Integer, default=0)
    avg_preparation_time = Column(Integer, default=30)
    cancellation_rate = Column(Float, default=0.0)
    partnership_start_date = Column(Date)
    partner_tier = Column(String(50))
    performance_score = Column(Float, default=50.0)
    
    orders = relationship("Order", back_populates="restaurant")
    reviews = relationship("Review", back_populates="restaurant")

class Order(Base):
    __tablename__ = "orders"
    
    order_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    restaurant_id = Column(Integer, ForeignKey("restaurants.restaurant_id"), nullable=False)
    order_date = Column(Date, nullable=False, index=True)
    order_time = Column(Time, nullable=False)
    order_value = Column(DECIMAL(10, 2), nullable=False)
    status = Column(String(50), default="completed")
    cancellation_reason = Column(String(200))
    cuisine_type = Column(String(100))
    items_count = Column(Integer, default=1)
    campaign_id = Column(Integer, ForeignKey("campaigns.campaign_id"))
    
    user = relationship("User", back_populates="orders")
    restaurant = relationship("Restaurant", back_populates="orders")
    delivery = relationship("Delivery", back_populates="order", uselist=False)
    campaign = relationship("Campaign", back_populates="orders")

class Delivery(Base):
    __tablename__ = "deliveries"
    
    delivery_id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"), nullable=False)
    partner_id = Column(Integer)
    promised_time = Column(Integer, default=30)
    actual_delivery_time = Column(Integer)
    delivery_duration_mins = Column(Integer)
    sla_met = Column(Boolean, default=True)
    delay_reason = Column(String(200))
    delivery_rating = Column(Float)
    zone = Column(String(100))
    
    order = relationship("Order", back_populates="delivery")

class Review(Base):
    __tablename__ = "reviews"
    
    review_id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"))
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    restaurant_id = Column(Integer, ForeignKey("restaurants.restaurant_id"), nullable=False)
    rating = Column(Integer, nullable=False)
    review_text = Column(Text)
    sentiment_score = Column(Float)
    sentiment_label = Column(String(20))
    review_date = Column(Date, nullable=False)
    source = Column(String(50), default="app")
    
    user = relationship("User", back_populates="reviews")
    restaurant = relationship("Restaurant", back_populates="reviews")

class Campaign(Base):
    __tablename__ = "campaigns"
    
    campaign_id = Column(Integer, primary_key=True, index=True)
    campaign_name = Column(String(200), nullable=False)
    campaign_type = Column(String(100))
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    target_segment = Column(String(100))
    discount_percentage = Column(Float)
    channel = Column(String(50))
    budget = Column(DECIMAL(10, 2))
    reach = Column(Integer, default=0)
    conversions = Column(Integer, default=0)
    revenue_generated = Column(DECIMAL(10, 2), default=0.0)
    
    orders = relationship("Order", back_populates="campaign")