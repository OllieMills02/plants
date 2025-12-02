from sqlalchemy import Column, Float, Integer, String, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import Mapped, relationship
from datetime import datetime, timezone

from db.engine import Base


class Alert(Base):
    __tablename__ = 'alert'

    id: Mapped[int] = Column(Integer, primary_key=True)
    plant_id: Mapped[int] = Column(Integer, ForeignKey('plants.id'))
    sensor_id: Mapped[int] = Column(Integer, ForeignKey('sensor.id'))
    alert_type: Mapped[str] = Column(String)  # "low", "high", "sensor_error"
    message: Mapped[str] = Column(String)
    moisture_level: Mapped[float] = Column(Float)  # Moisture level when alert was triggered
    timestamp: Mapped[datetime] = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    sent: Mapped[bool] = Column(Boolean, default=False)  # Whether notification was sent
    acknowledged: Mapped[bool] = Column(Boolean, default=False)  # Whether user acknowledged

    plant: Mapped["Plants"] = relationship("Plants", back_populates="alerts")
    sensor: Mapped["Sensor"] = relationship("Sensor", back_populates="alerts")

