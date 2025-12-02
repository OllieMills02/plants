import logging
from typing import Dict, Optional
from datetime import datetime, timedelta, timezone

from db.repository import SensorRepo, SensorReadingRepo, AlertRepo, PlantsRepo
from db.models import Sensor, Plants, Alert
from sensors.sensor_factory import SensorFactory

logger = logging.getLogger(__name__)


class MonitoringService:
    """
    Service for monitoring water sensors and checking against plant thresholds.
    """
    
    def __init__(self, session=None):
        """
        Initialize monitoring service
        
        Args:
            session: Optional database session (for transaction management)
        """
        self.session = session
        self._sensor_instances: Dict[int, object] = {}  # Cache sensor instances
        self._last_alert_time: Dict[int, datetime] = {}  # Track last alert time per sensor
        self.alert_cooldown = timedelta(minutes=30)  # Don't alert more than once per 30 minutes
    
    def _get_sensor_instance(self, sensor: Sensor) -> object:
        """
        Get or create sensor instance for a sensor model.
        Uses caching to avoid recreating instances.
        
        Args:
            sensor: Sensor database model
            
        Returns:
            Sensor instance
        """
        if sensor.id not in self._sensor_instances:
            sensor_instance = SensorFactory.create_sensor(
                sensor_type=sensor.sensor_type,
                pin=sensor.pin,
                name=sensor.name
            )
            
            # Set calibration if available
            if sensor.calibration_min is not None and sensor.calibration_max is not None:
                sensor_instance.set_calibration(
                    sensor.calibration_min,
                    sensor.calibration_max
                )
            
            self._sensor_instances[sensor.id] = sensor_instance
        
        return self._sensor_instances[sensor.id]
    
    def read_sensor(self, sensor: Sensor) -> Optional[float]:
        """
        Read moisture level from a sensor.
        
        Args:
            sensor: Sensor database model
            
        Returns:
            Moisture percentage (0-100) or None if error
        """
        try:
            sensor_instance = self._get_sensor_instance(sensor)
            
            if not sensor_instance.is_connected():
                logger.warning(f"Sensor {sensor.id} ({sensor.name}) is not connected")
                return None
            
            moisture = sensor_instance.read_moisture_percentage()
            return moisture
            
        except Exception as e:
            logger.error(f"Error reading sensor {sensor.id} ({sensor.name}): {e}")
            return None
    
    def save_reading(self, sensor: Sensor, raw_value: float, moisture_percentage: float):
        """
        Save sensor reading to database.
        
        Args:
            sensor: Sensor database model
            raw_value: Raw sensor reading
            moisture_percentage: Calculated moisture percentage
        """
        try:
            with SensorReadingRepo(self.session) as reading_repo:
                reading_repo.create(
                    sensor_id=sensor.id,
                    raw_value=raw_value,
                    moisture_percentage=moisture_percentage
                )
        except Exception as e:
            logger.error(f"Error saving reading for sensor {sensor.id}: {e}")
    
    def check_thresholds(self, sensor: Sensor, moisture: float) -> Optional[Alert]:
        """
        Check if moisture level is outside plant's acceptable range.
        
        Args:
            sensor: Sensor database model
            moisture: Current moisture percentage
            
        Returns:
            Alert object if threshold exceeded, None otherwise
        """
        try:
            with PlantsRepo(self.session) as plants_repo:
                plant = plants_repo.get_by_id(sensor.plant_id)
                
                if not plant:
                    logger.warning(f"Plant {sensor.plant_id} not found for sensor {sensor.id}")
                    return None
                
                # Check if moisture is too low
                if moisture < plant.min_moisture_level:
                    alert_type = "low"
                    message = (f"{plant.name} moisture is too low: {moisture:.1f}% "
                              f"(minimum: {plant.min_moisture_level}%)")
                
                # Check if moisture is too high
                elif moisture > plant.max_moisture_level:
                    alert_type = "high"
                    message = (f"{plant.name} moisture is too high: {moisture:.1f}% "
                              f"(maximum: {plant.max_moisture_level}%)")
                
                else:
                    return None  # Within acceptable range
                
                # Check cooldown period
                last_alert = self._last_alert_time.get(sensor.id)
                if last_alert and datetime.now(timezone.utc) - last_alert < self.alert_cooldown:
                    logger.debug(f"Skipping alert for sensor {sensor.id} (cooldown)")
                    return None
                
                # Create alert
                with AlertRepo(self.session) as alert_repo:
                    alert = alert_repo.create(
                        plant_id=plant.id,
                        sensor_id=sensor.id,
                        alert_type=alert_type,
                        message=message,
                        moisture_level=moisture
                    )
                    
                    self._last_alert_time[sensor.id] = datetime.now(timezone.utc)
                    return alert
                    
        except Exception as e:
            logger.error(f"Error checking thresholds for sensor {sensor.id}: {e}")
            return None
    
    def monitor_sensor(self, sensor: Sensor) -> Optional[Alert]:
        """
        Read sensor, save reading, and check thresholds.
        
        Args:
            sensor: Sensor database model
            
        Returns:
            Alert if threshold exceeded, None otherwise
        """
        # Read sensor
        moisture = self.read_sensor(sensor)
        if moisture is None:
            return None
        
        # Get raw value (we'll need to read it from the sensor instance)
        sensor_instance = self._get_sensor_instance(sensor)
        raw_value = sensor_instance.read_raw()
        
        # Save reading
        self.save_reading(sensor, raw_value, moisture)
        
        # Check thresholds
        alert = self.check_thresholds(sensor, moisture)
        
        return alert
    
    def monitor_all_sensors(self) -> list[Alert]:
        """
        Monitor all active sensors.
        
        Returns:
            List of alerts generated
        """
        alerts = []
        
        try:
            with SensorRepo(self.session) as sensor_repo:
                active_sensors = sensor_repo.get_active_sensors()
                
                logger.info(f"Monitoring {len(active_sensors)} active sensor(s)")
                
                for sensor in active_sensors:
                    try:
                        alert = self.monitor_sensor(sensor)
                        if alert:
                            alerts.append(alert)
                    except Exception as e:
                        logger.error(f"Error monitoring sensor {sensor.id}: {e}")
                        continue
                        
        except Exception as e:
            logger.error(f"Error in monitor_all_sensors: {e}")
        
        return alerts
    
    def cleanup(self):
        """Cleanup sensor instances"""
        for sensor_instance in self._sensor_instances.values():
            try:
                sensor_instance.cleanup()
            except Exception as e:
                logger.warning(f"Error cleaning up sensor: {e}")
        
        self._sensor_instances.clear()

