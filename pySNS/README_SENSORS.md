# Water Sensor Architecture

This project is designed to monitor water sensors on a Raspberry Pi and send notifications when plant moisture levels are outside acceptable ranges.

## Architecture Overview

### Database Models
- **User**: Users who receive notifications
- **Plants**: Plants with moisture thresholds (min/max)
- **Sensor**: Physical sensors connected to plants
- **SensorReading**: Historical moisture readings
- **Alert**: Alerts generated when thresholds are exceeded

### Core Components

1. **Sensor Abstraction Layer** (`sensors/base_sensor.py`)
   - Abstract base class for all sensor types
   - Handles calibration and moisture percentage conversion
   - Implement this for your specific sensor hardware

2. **Sensor Factory** (`sensors/sensor_factory.py`)
   - Creates sensor instances based on type
   - Register new sensor types here

3. **Monitoring Service** (`services/monitoring_service.py`)
   - Reads sensors, saves readings, checks thresholds
   - Generates alerts when thresholds are exceeded

4. **Notification Service** (`services/notification_service.py`)
   - Sends Bark notifications for alerts
   - Groups multiple alerts per user

5. **Monitor Service** (`monitor.py`)
   - Main service that runs continuously
   - Monitors all active sensors at regular intervals

## Adding a New Sensor Type

### Step 1: Implement BaseSensor

Create a new file in `sensors/` directory:

```python
from sensors.base_sensor import BaseSensor

class MySensor(BaseSensor):
    def __init__(self, pin: int, name: str = "My Sensor"):
        super().__init__(pin, name)
        # Initialize your sensor hardware
        # Example: self.adc = SomeADCLibrary()
    
    def read_raw(self) -> float:
        """Read raw sensor value (0-1023 for 10-bit, 0-4095 for 12-bit, etc.)"""
        # Your sensor reading code here
        return self.adc.read(self.pin)
    
    def is_connected(self) -> bool:
        """Check if sensor is connected"""
        try:
            self.read_raw()
            return True
        except:
            return False
    
    def cleanup(self):
        """Cleanup GPIO/SPI/I2C resources"""
        # Close connections, release pins, etc.
        pass
```

### Step 2: Register Sensor Type

In `sensors/sensor_factory.py`, add your sensor:

```python
from sensors.my_sensor import MySensor

class SensorFactory:
    _sensor_classes: Dict[str, Type[BaseSensor]] = {
        'mock': MockSensor,
        'my_sensor': MySensor,  # Add your sensor here
    }
```

### Step 3: Use in Database

When creating sensors in the database, use your sensor type:

```python
sensor = sensor_repo.create(
    name="Plant 1 Sensor",
    sensor_type="my_sensor",  # Your sensor type
    pin=0,  # GPIO pin or ADC channel
    plant_id=1
)
```

## Common Sensor Types

### Analog Sensors (via ADC)

Common ADCs for Raspberry Pi:
- **MCP3008**: 10-bit SPI ADC (8 channels)
- **ADS1015/ADS1115**: 12/16-bit I2C ADC (4 channels)

### Capacitive Sensors

- Read analog value from sensor
- Typically 0-1023 range (10-bit) or 0-4095 (12-bit)
- Calibrate with dry/wet readings

### Resistive Sensors

- Similar to capacitive
- May require different calibration

## Calibration

Calibrate sensors by setting dry and wet values:

```python
# When sensor is completely dry
sensor_repo.update(sensor_id=1, calibration_min=0)

# When sensor is completely wet (in water)
sensor_repo.update(sensor_id=1, calibration_max=1023)
```

The system will automatically convert raw readings to 0-100% moisture using these values.

## Running on Raspberry Pi

### Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. For analog sensors, install appropriate libraries:
```bash
# For MCP3008 (SPI)
pip install spidev

# For ADS1115 (I2C)
pip install adafruit-circuitpython-ads1x15
```

3. Enable SPI/I2C on Raspberry Pi:
```bash
sudo raspi-config
# Navigate to Interface Options > SPI (or I2C) > Enable
```

### Running the Monitor

```bash
# Run continuously (default: check every 5 minutes)
python monitor.py

# Run with custom interval (check every 2 minutes)
python monitor.py --interval 120

# Run once for testing
python monitor.py --once
```

### Running as a Service

Create `/etc/systemd/system/water-monitor.service`:

```ini
[Unit]
Description=Water Sensor Monitoring Service
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/pySNS
ExecStart=/home/pi/pySNS/myenv/bin/python /home/pi/pySNS/monitor.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable water-monitor.service
sudo systemctl start water-monitor.service
sudo systemctl status water-monitor.service
```

## Testing Without Hardware

Use the mock sensor for testing:

```python
sensor = sensor_repo.create(
    name="Test Sensor",
    sensor_type="mock",
    pin=0,
    plant_id=1
)
```

The mock sensor returns random values and doesn't require any hardware.

## Database Setup

The database is automatically initialized when you run the monitor. To manually create tables:

```python
from db.engine import Base, engine
Base.metadata.create_all(bind=engine)
```

## Configuration

- **Check Interval**: Default 5 minutes (300 seconds). Adjust based on your needs.
- **Alert Cooldown**: 30 minutes between alerts for the same sensor (prevents spam)
- **Database**: Currently using SQLite in-memory. Change in `db/engine.py` for persistence:

```python
engine = create_engine("sqlite:///water_monitor.db", echo=False)
```

