from typing import Optional, List
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from db.models.alert import Alert
from db.engine import SessionLocal


class AlertRepo:
    def __init__(self, session: Optional[Session] = None):
        """Initialize repository with optional session. If not provided, creates a new one."""
        self.session = session or SessionLocal()
        self._own_session = session is None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._own_session:
            self.session.close()

    def create(self, plant_id: int, sensor_id: int, alert_type: str, 
               message: str, moisture_level: float) -> Alert:
        """Create a new alert"""
        alert = Alert(
            plant_id=plant_id,
            sensor_id=sensor_id,
            alert_type=alert_type,
            message=message,
            moisture_level=moisture_level,
            timestamp=datetime.now(timezone.utc),
            sent=False,
            acknowledged=False
        )
        self.session.add(alert)
        self.session.commit()
        self.session.refresh(alert)
        return alert

    def get_by_id(self, alert_id: int) -> Optional[Alert]:
        """Get alert by ID"""
        return self.session.query(Alert).filter(Alert.id == alert_id).first()

    def get_unsent_alerts(self) -> List[Alert]:
        """Get all alerts that haven't been sent yet"""
        return self.session.query(Alert).filter(Alert.sent == False).all()

    def get_by_plant_id(self, plant_id: int) -> List[Alert]:
        """Get all alerts for a plant"""
        return self.session.query(Alert).filter(Alert.plant_id == plant_id).all()

    def mark_as_sent(self, alert_id: int) -> bool:
        """Mark an alert as sent"""
        alert = self.get_by_id(alert_id)
        if not alert:
            return False
        
        alert.sent = True
        self.session.commit()
        return True

    def mark_as_acknowledged(self, alert_id: int) -> bool:
        """Mark an alert as acknowledged"""
        alert = self.get_by_id(alert_id)
        if not alert:
            return False
        
        alert.acknowledged = True
        self.session.commit()
        return True

    def get_all(self) -> List[Alert]:
        """Get all alerts"""
        return self.session.query(Alert).order_by(Alert.timestamp.desc()).all()

