# Test Suite

Comprehensive pytest test suite for the water sensor monitoring system.

## Running Tests

### Run all tests:
```bash
pytest tests/
```

### Run with verbose output:
```bash
pytest tests/ -v
```

### Run specific test file:
```bash
pytest tests/test_sensors.py -v
```

### Run specific test:
```bash
pytest tests/test_sensors.py::TestSensorReading::test_read_mock_sensor -v
```

### Run with coverage:
```bash
pytest tests/ --cov=. --cov-report=html
```

## Test Structure

### `conftest.py`
Contains pytest fixtures for:
- `test_engine`: In-memory SQLite database engine
- `test_session`: Database session for each test
- `test_user`: Test user fixture
- `test_plant`: Test plant fixture
- `test_sensor`: Mock sensor fixture
- `low_moisture_sensor`: Sensor that reads low values (~20%)
- `high_moisture_sensor`: Sensor that reads high values (~80%)

### `test_sensors.py`
Tests for sensor functionality:
- Reading from mock sensors
- Sensor reading persistence
- Sensor calibration
- Connection checking

### `test_monitoring.py`
Tests for monitoring service:
- Monitoring individual sensors
- Monitoring all sensors
- Low moisture alert generation
- High moisture alert generation
- Alert cooldown mechanism
- No alert when in range

### `test_notifications.py`
Tests for notification service:
- Sending single alert notifications
- Sending to multiple users
- Bulk notification sending
- Processing unsent alerts

### `test_repositories.py`
Tests for all repository CRUD operations:
- User repository
- Plants repository (including many-to-many relationships)
- Sensor repository
- Sensor reading repository
- Alert repository

## Test Database

Tests use an in-memory SQLite database that is created fresh for each test session. Each test function gets its own database session that is rolled back after the test completes, ensuring test isolation.

## Mock Sensors

The test suite uses mock sensors that don't require any hardware. Custom sensor types are registered in fixtures:
- `low_moisture`: Reads ~20% moisture (triggers LOW alerts)
- `high_moisture`: Reads ~80% moisture (triggers HIGH alerts)

## Notes

- All tests use the mock sensor implementation
- Notifications are mocked to avoid sending real notifications during tests
- Database is isolated per test session for clean test runs

