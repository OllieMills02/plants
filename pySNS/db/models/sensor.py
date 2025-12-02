from sqlalchemy import Column, Integer, String, ForeignKey, Float
from sqlalchemy.orm import Mapped, relationship

from db.engine import Base


class Sensor(Base):
    __tablename__ = 'sensor'

    id: Mapped[int] = Column(Integer, primary_key=True)
    name: Mapped[str] = Column(String)
    sensor_type: Mapped[str] = Column(String)  # e.g., "capacitive", "resistive", "analog", etc.
    pin: Mapped[int] = Column(Integer)  # GPIO pin number on Raspberry Pi
    plant_id: Mapped[int] = Column(Integer, ForeignKey('plants.id'))
    is_active: Mapped[bool] = Column(Integer, default=1)  # 1 for active, 0 for inactive
    calibration_min: Mapped[float] = Column(Float, nullable=True)  # Minimum sensor reading (dry)
    calibration_max: Mapped[float] = Column(Float, nullable=True)  # Maximum sensor reading (wet)

    plant: Mapped["Plants"] = relationship("Plants", back_populates="sensors")
    readings: Mapped[list["SensorReading"]] = relationship("SensorReading", back_populates="sensor", cascade="all, delete-orphan")
    alerts: Mapped[list["Alert"]] = relationship("Alert", back_populates="sensor")

