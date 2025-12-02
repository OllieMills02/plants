from sqlalchemy import Column, Integer, ForeignKey, DateTime, Float
from sqlalchemy.orm import Mapped, relationship
from datetime import datetime, timezone

from db.engine import Base


class SensorReading(Base):
    __tablename__ = 'sensor_reading'

    id: Mapped[int] = Column(Integer, primary_key=True)
    sensor_id: Mapped[int] = Column(Integer, ForeignKey('sensor.id'))
    raw_value: Mapped[float] = Column(Float)  # Raw sensor reading
    moisture_percentage: Mapped[float] = Column(Float)  # Calculated moisture percentage (0-100)
    timestamp: Mapped[datetime] = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    sensor: Mapped["Sensor"] = relationship("Sensor", back_populates="readings")

