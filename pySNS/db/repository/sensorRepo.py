from typing import Optional, List
from sqlalchemy.orm import Session

from db.models.sensor import Sensor
from db.engine import SessionLocal


class SensorRepo:
    def __init__(self, session: Optional[Session] = None):
        """Initialize repository with optional session. If not provided, creates a new one."""
        self.session = session or SessionLocal()
        self._own_session = session is None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._own_session:
            self.session.close()

    def create(self, name: str, sensor_type: str, pin: int, plant_id: int,
               calibration_min: Optional[float] = None, 
               calibration_max: Optional[float] = None) -> Sensor:
        """Create a new sensor"""
        sensor = Sensor(
            name=name,
            sensor_type=sensor_type,
            pin=pin,
            plant_id=plant_id,
            calibration_min=calibration_min,
            calibration_max=calibration_max,
            is_active=1
        )
        self.session.add(sensor)
        self.session.commit()
        self.session.refresh(sensor)
        return sensor

    def get_by_id(self, sensor_id: int) -> Optional[Sensor]:
        """Get sensor by ID"""
        return self.session.query(Sensor).filter(Sensor.id == sensor_id).first()

    def get_by_plant_id(self, plant_id: int) -> List[Sensor]:
        """Get all sensors for a plant"""
        return self.session.query(Sensor).filter(Sensor.plant_id == plant_id).all()

    def get_active_sensors(self) -> List[Sensor]:
        """Get all active sensors"""
        return self.session.query(Sensor).filter(Sensor.is_active == 1).all()

    def get_all(self) -> List[Sensor]:
        """Get all sensors"""
        return self.session.query(Sensor).all()

    def update(self, sensor_id: int, name: Optional[str] = None,
               sensor_type: Optional[str] = None,
               pin: Optional[int] = None,
               plant_id: Optional[int] = None,
               is_active: Optional[bool] = None,
               calibration_min: Optional[float] = None,
               calibration_max: Optional[float] = None) -> Optional[Sensor]:
        """Update sensor by ID"""
        sensor = self.get_by_id(sensor_id)
        if not sensor:
            return None
        
        if name is not None:
            sensor.name = name
        if sensor_type is not None:
            sensor.sensor_type = sensor_type
        if pin is not None:
            sensor.pin = pin
        if plant_id is not None:
            sensor.plant_id = plant_id
        if is_active is not None:
            sensor.is_active = 1 if is_active else 0
        if calibration_min is not None:
            sensor.calibration_min = calibration_min
        if calibration_max is not None:
            sensor.calibration_max = calibration_max
        
        self.session.commit()
        self.session.refresh(sensor)
        return sensor

    def delete(self, sensor_id: int) -> bool:
        """Delete sensor by ID"""
        sensor = self.get_by_id(sensor_id)
        if not sensor:
            return False
        
        self.session.delete(sensor)
        self.session.commit()
        return True

