from sqlalchemy import create_engine
from sqlalchemy import text
from sqlalchemy.orm import sessionmaker, declarative_base

# Create the base class for models
Base = declarative_base()

# Create engine
# Use file-based database for persistence (change path as needed)
# For in-memory database, use: "sqlite+pysqlite:///:memory:"
engine = create_engine("sqlite+pysqlite:///water_monitor.db", echo=False)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_session():
    """Get a database session"""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()

def connTest():
    with engine.connect() as connection:
        result = connection.execute(text('select "Hello World"'))
        print(result.all())
