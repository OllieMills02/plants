from sqlalchemy import Column, Integer, ForeignKey, Table
from db.engine import Base

# Association table for many-to-many relationship between User and Plants
user_plant_association = Table(
    'user_plant',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('user.id'), primary_key=True),
    Column('plant_id', Integer, ForeignKey('plants.id'), primary_key=True)
)

