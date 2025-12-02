import random
from sensors.base_sensor import BaseSensor


class MockSensor(BaseSensor):
    """
    Mock sensor for testing without hardware.
    Returns random values between 0-1023.
    """
    
    def __init__(self, pin: int, name: str = "Mock Sensor", 
                 base_value: float = 500.0, variance: float = 100.0):
        """
        Initialize mock sensor
        
        Args:
            pin: GPIO pin number (not used for mock)
            name: Sensor name
            base_value: Base reading value (default 500)
            variance: Random variance around base value (default 100)
        """
        super().__init__(pin, name)
        self.base_value = base_value
        self.variance = variance
    
    def read_raw(self) -> float:
        """Return random value around base_value"""
        value = self.base_value + random.uniform(-self.variance, self.variance)
        return max(0, min(1023, value))  # Clamp to 0-1023
    
    def is_connected(self) -> bool:
        """Mock sensor is always 'connected'"""
        return True

