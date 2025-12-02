from typing import Optional, List
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone

from db.models.sensor_reading import SensorReading
from db.engine import SessionLocal


class SensorReadingRepo:
    def __init__(self, session: Optional[Session] = None):
        """Initialize repository with optional session. If not provided, creates a new one."""
        self.session = session or SessionLocal()
        self._own_session = session is None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._own_session:
            self.session.close()

    def create(self, sensor_id: int, raw_value: float, moisture_percentage: float) -> SensorReading:
        """Create a new sensor reading"""
        reading = SensorReading(
            sensor_id=sensor_id,
            raw_value=raw_value,
            moisture_percentage=moisture_percentage,
            timestamp=datetime.now(timezone.utc)
        )
        self.session.add(reading)
        self.session.commit()
        self.session.refresh(reading)
        return reading

    def get_by_id(self, reading_id: int) -> Optional[SensorReading]:
        """Get reading by ID"""
        return self.session.query(SensorReading).filter(SensorReading.id == reading_id).first()

    def get_by_sensor_id(self, sensor_id: int, limit: Optional[int] = None) -> List[SensorReading]:
        """Get readings for a sensor, optionally limited"""
        query = self.session.query(SensorReading).filter(
            SensorReading.sensor_id == sensor_id
        ).order_by(SensorReading.timestamp.desc())
        
        if limit:
            query = query.limit(limit)
        
        return query.all()

    def get_latest_by_sensor_id(self, sensor_id: int) -> Optional[SensorReading]:
        """Get the most recent reading for a sensor"""
        return self.session.query(SensorReading).filter(
            SensorReading.sensor_id == sensor_id
        ).order_by(SensorReading.timestamp.desc()).first()

    def get_recent_readings(self, hours: int = 24) -> List[SensorReading]:
        """Get all readings from the last N hours"""
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
        return self.session.query(SensorReading).filter(
            SensorReading.timestamp >= cutoff
        ).order_by(SensorReading.timestamp.desc()).all()

    def get_all(self) -> List[SensorReading]:
        """Get all readings"""
        return self.session.query(SensorReading).all()

