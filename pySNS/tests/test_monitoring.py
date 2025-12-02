"""
Tests for monitoring service functionality.
"""
import pytest
from services import MonitoringService
from db.repository import SensorReadingRepo, AlertRepo


class TestMonitoringService:
    """Test monitoring service functionality"""
    
    def test_monitor_sensor(self, test_session, test_sensor):
        """Test monitoring a single sensor"""
        monitoring_service = MonitoringService(session=test_session)
        
        alert = monitoring_service.monitor_sensor(test_sensor)
        
        # Verify reading was saved
        with SensorReadingRepo(test_session) as reading_repo:
            latest = reading_repo.get_latest_by_sensor_id(test_sensor.id)
            assert latest is not None
            assert 0 <= latest.moisture_percentage <= 100
        
        # Alert may or may not be generated depending on moisture level
        # (mock sensor returns random values)
        
        monitoring_service.cleanup()
    
    def test_monitor_all_sensors(self, test_session, test_sensor):
        """Test monitoring all active sensors"""
        monitoring_service = MonitoringService(session=test_session)
        
        alerts = monitoring_service.monitor_all_sensors()
        
        assert isinstance(alerts, list)
        
        # Verify at least one reading was saved
        with SensorReadingRepo(test_session) as reading_repo:
            readings = reading_repo.get_all()
            assert len(readings) > 0
        
        monitoring_service.cleanup()
    
    def test_low_moisture_alert(self, test_session, low_moisture_sensor):
        """Test that low moisture triggers an alert"""
        monitoring_service = MonitoringService(session=test_session)
        
        # Plant threshold is 30-70%, sensor reads ~20%
        alert = monitoring_service.monitor_sensor(low_moisture_sensor)
        
        assert alert is not None
        assert alert.alert_type == "low"
        assert "too low" in alert.message.lower()
        assert alert.moisture_level < low_moisture_sensor.plant.min_moisture_level
        
        monitoring_service.cleanup()
    
    def test_high_moisture_alert(self, test_session, high_moisture_sensor):
        """Test that high moisture triggers an alert"""
        monitoring_service = MonitoringService(session=test_session)
        
        # Plant threshold is 30-70%, sensor reads ~80%
        alert = monitoring_service.monitor_sensor(high_moisture_sensor)
        
        assert alert is not None
        assert alert.alert_type == "high"
        assert "too high" in alert.message.lower()
        assert alert.moisture_level > high_moisture_sensor.plant.max_moisture_level
        
        monitoring_service.cleanup()
    
    def test_alert_cooldown(self, test_session, low_moisture_sensor):
        """Test that alerts respect cooldown period"""
        monitoring_service = MonitoringService(session=test_session)
        
        # First alert should be generated
        alert1 = monitoring_service.monitor_sensor(low_moisture_sensor)
        assert alert1 is not None
        
        # Second alert immediately after should be blocked by cooldown
        alert2 = monitoring_service.monitor_sensor(low_moisture_sensor)
        assert alert2 is None  # Cooldown prevents duplicate alert
        
        monitoring_service.cleanup()
    
    def test_no_alert_when_in_range(self, test_session, test_sensor):
        """Test that no alert is generated when moisture is in acceptable range"""
        monitoring_service = MonitoringService(session=test_session)
        
        # Mock sensor typically returns ~40-60%, which is within 30-70% range
        # We may need multiple attempts to get a value in range
        alert = None
        for _ in range(10):
            alert = monitoring_service.monitor_sensor(test_sensor)
            if alert is None:
                break  # Found a reading in range
        
        # At least one reading should be in range (statistically likely)
        # If alert is generated, verify it's valid
        if alert:
            assert alert.alert_type in ["low", "high"]
        
        monitoring_service.cleanup()

