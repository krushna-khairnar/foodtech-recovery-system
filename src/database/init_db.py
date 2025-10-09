from src.database.connection import init_database
from src.config.database import engine
from src.database.models import Base

def drop_all_tables():
    Base.metadata.drop_all(bind=engine)

def create_all_tables():
    Base.metadata.create_all(bind=engine)

def reset_database():
    print("Dropping all tables...")
    drop_all_tables()
    print("Creating all tables...")
    create_all_tables()
    print("Database reset complete!")

if __name__ == "__main__":
    reset_database()