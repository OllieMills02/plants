"""
Tests for sensor functionality.
"""
import pytest
from services import MonitoringService
from db.repository import SensorReadingRepo


class TestSensorReading:
    """Test sensor reading functionality"""
    
    def test_read_mock_sensor(self, test_sensor):
        """Test reading from a mock sensor"""
        monitoring_service = MonitoringService()
        
        moisture = monitoring_service.read_sensor(test_sensor)
        
        assert moisture is not None
        assert 0 <= moisture <= 100
        
        monitoring_service.cleanup()
    
    def test_sensor_reading_persistence(self, test_session, test_sensor):
        """Test that sensor readings are saved to database"""
        monitoring_service = MonitoringService(session=test_session)
        
        # Read sensor and save
        moisture = monitoring_service.read_sensor(test_sensor)
        assert moisture is not None
        
        # Get raw value
        sensor_instance = monitoring_service._get_sensor_instance(test_sensor)
        raw_value = sensor_instance.read_raw()
        
        # Save reading
        monitoring_service.save_reading(test_sensor, raw_value, moisture)
        
        # Verify reading was saved
        with SensorReadingRepo(test_session) as reading_repo:
            latest = reading_repo.get_latest_by_sensor_id(test_sensor.id)
            assert latest is not None
            assert latest.moisture_percentage == moisture
            assert latest.raw_value == raw_value
        
        monitoring_service.cleanup()
    
    def test_sensor_calibration(self, test_sensor):
        """Test sensor calibration"""
        monitoring_service = MonitoringService()
        
        # Set calibration
        sensor_instance = monitoring_service._get_sensor_instance(test_sensor)
        sensor_instance.set_calibration(min_value=0, max_value=1023)
        
        # Read should return percentage
        moisture = sensor_instance.read_moisture_percentage()
        assert 0 <= moisture <= 100
        
        monitoring_service.cleanup()
    
    def test_sensor_connection_check(self, test_sensor):
        """Test sensor connection check"""
        monitoring_service = MonitoringService()
        
        sensor_instance = monitoring_service._get_sensor_instance(test_sensor)
        assert sensor_instance.is_connected() is True
        
        monitoring_service.cleanup()

