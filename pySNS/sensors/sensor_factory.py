from typing import Dict, Type
from sensors.base_sensor import BaseSensor
from sensors.mock_sensor import MockSensor


class SensorFactory:
    """
    Factory for creating sensor instances based on sensor type.
    Register new sensor types here.
    """
    
    _sensor_classes: Dict[str, Type[BaseSensor]] = {
        'mock': MockSensor,
        # Add more sensor types here as you implement them:
        # 'capacitive': CapacitiveSensor,
        # 'resistive': ResistiveSensor,
        # 'analog': AnalogSensor,
    }
    
    @classmethod
    def create_sensor(cls, sensor_type: str, pin: int, name: str = None, **kwargs) -> BaseSensor:
        """
        Create a sensor instance based on type.
        
        Args:
            sensor_type: Type of sensor ('mock', 'capacitive', etc.)
            pin: GPIO pin number
            name: Optional sensor name
            **kwargs: Additional arguments for sensor initialization
            
        Returns:
            Sensor instance
            
        Raises:
            ValueError: If sensor type is not registered
        """
        if sensor_type not in cls._sensor_classes:
            raise ValueError(f"Unknown sensor type: {sensor_type}. "
                           f"Available types: {list(cls._sensor_classes.keys())}")
        
        sensor_class = cls._sensor_classes[sensor_type]
        
        if name:
            return sensor_class(pin=pin, name=name, **kwargs)
        else:
            return sensor_class(pin=pin, **kwargs)
    
    @classmethod
    def register_sensor(cls, sensor_type: str, sensor_class: Type[BaseSensor]):
        """
        Register a new sensor type.
        
        Args:
            sensor_type: String identifier for the sensor type
            sensor_class: Class that implements BaseSensor
        """
        cls._sensor_classes[sensor_type] = sensor_class

