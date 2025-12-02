from typing import List
from sqlalchemy import Column, String, Integer
from sqlalchemy.orm import Mapped, relationship

from db.engine import Base
from db.models.user_plant import user_plant_association


class Plants(Base):
    __tablename__ = 'plants'

    id: Mapped[int] = Column(Integer, primary_key=True)
    name: Mapped[str] = Column(String)
    min_moisture_level: Mapped[int] = Column(Integer)
    max_moisture_level: Mapped[int] = Column(Integer)

    users: Mapped[List["User"]] = relationship(
        "User",
        secondary=user_plant_association,
        back_populates="plants"
    )
    sensors: Mapped[List["Sensor"]] = relationship("Sensor", back_populates="plant")
    alerts: Mapped[List["Alert"]] = relationship("Alert", back_populates="plant")
