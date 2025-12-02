from abc import ABC, abstractmethod
from typing import Optional


class BaseSensor(ABC):
    """
    Abstract base class for all water sensors.
    Implement this class to support any sensor type.
    """
    
    def __init__(self, pin: int, name: str = "Water Sensor"):
        """
        Initialize sensor
        
        Args:
            pin: GPIO pin number (for Raspberry Pi) or sensor identifier
            name: Human-readable name for the sensor
        """
        self.pin = pin
        self.name = name
        self.calibration_min: Optional[float] = None
        self.calibration_max: Optional[float] = None
    
    @abstractmethod
    def read_raw(self) -> float:
        """
        Read raw sensor value.
        This should return the raw analog/digital reading from the sensor.
        
        Returns:
            Raw sensor reading (typically 0-1023 for analog, or 0-4095 for 12-bit)
        """
        pass
    
    def set_calibration(self, min_value: float, max_value: float):
        """
        Set calibration values for converting raw readings to moisture percentage.
        
        Args:
            min_value: Raw reading when sensor is completely dry
            max_value: Raw reading when sensor is completely wet
        """
        self.calibration_min = min_value
        self.calibration_max = max_value
    
    def read_moisture_percentage(self) -> float:
        """
        Read moisture level as a percentage (0-100).
        Uses calibration values if set, otherwise returns raw value.
        
        Returns:
            Moisture percentage (0-100)
        """
        raw = self.read_raw()
        
        if self.calibration_min is None or self.calibration_max is None:
            # No calibration, return raw value (assuming 0-1023 range)
            return (raw / 1023.0) * 100.0
        
        # Map raw value to 0-100% using calibration
        if raw <= self.calibration_min:
            return 0.0
        if raw >= self.calibration_max:
            return 100.0
        
        # Linear interpolation
        percentage = ((raw - self.calibration_min) / 
                     (self.calibration_max - self.calibration_min)) * 100.0
        return max(0.0, min(100.0, percentage))  # Clamp to 0-100
    
    @abstractmethod
    def is_connected(self) -> bool:
        """
        Check if sensor is connected and responding.
        
        Returns:
            True if sensor is connected, False otherwise
        """
        pass
    
    def cleanup(self):
        """
        Cleanup resources (close GPIO pins, etc.)
        Override if needed.
        """
        pass

