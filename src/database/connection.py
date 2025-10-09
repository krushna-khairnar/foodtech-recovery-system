from sqlalchemy.orm import Session
from src.config.database import SessionLocal, engine
from src.database.models import Base

def init_database():
    Base.metadata.create_all(bind=engine)

def get_session() -> Session:
    return SessionLocal()