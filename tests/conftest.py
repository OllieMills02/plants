"""
Pytest configuration and fixtures for water sensor monitoring tests.
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from db.engine import Base
from db.repository import UserRepo, PlantsRepo, SensorRepo
from sensors.sensor_factory import SensorFactory
from sensors.mock_sensor import MockSensor


# Create a test database (in-memory for tests)
@pytest.fixture(scope="session")
def test_engine():
    """Create a test database engine"""
    engine = create_engine("sqlite+pysqlite:///:memory:", echo=False)
    Base.metadata.create_all(bind=engine)
    return engine


@pytest.fixture(scope="function")
def test_session(test_engine):
    """Create a test database session for each test"""
    SessionLocal = sessionmaker(bind=test_engine)
    session = SessionLocal()
    yield session
    session.rollback()
    session.close()


@pytest.fixture
def test_user(test_session):
    """Create a test user"""
    with UserRepo(test_session) as user_repo:
        user = user_repo.create(
            name="Test User",
            bark_id="test_bark_id_12345"
        )
        return user


@pytest.fixture
def test_plant(test_session, test_user):
    """Create a test plant"""
    with PlantsRepo(test_session) as plants_repo:
        plant = plants_repo.create(
            name="Test Plant",
            min_moisture_level=30,
            max_moisture_level=70,
            user_ids=[test_user.id]
        )
        return plant


@pytest.fixture
def test_sensor(test_session, test_plant):
    """Create a test mock sensor"""
    with SensorRepo(test_session) as sensor_repo:
        sensor = sensor_repo.create(
            name="Test Sensor",
            sensor_type="mock",
            pin=0,
            plant_id=test_plant.id,
            calibration_min=0,
            calibration_max=1023
        )
        return sensor


@pytest.fixture
def low_moisture_sensor(test_session, test_plant):
    """Create a sensor that will read low moisture values"""
    # Register custom low moisture sensor
    class LowMoistureSensor(MockSensor):
        def __init__(self, pin, name="Low Moisture Sensor"):
            super().__init__(pin, name, base_value=200, variance=50)  # ~20% moisture
    
    SensorFactory.register_sensor('low_moisture', LowMoistureSensor)
    
    with SensorRepo(test_session) as sensor_repo:
        sensor = sensor_repo.create(
            name="Low Moisture Sensor",
            sensor_type="low_moisture",
            pin=0,
            plant_id=test_plant.id,
            calibration_min=0,
            calibration_max=1023
        )
        return sensor


@pytest.fixture
def high_moisture_sensor(test_session, test_plant):
    """Create a sensor that will read high moisture values"""
    # Register custom high moisture sensor
    class HighMoistureSensor(MockSensor):
        def __init__(self, pin, name="High Moisture Sensor"):
            super().__init__(pin, name, base_value=800, variance=50)  # ~80% moisture
    
    SensorFactory.register_sensor('high_moisture', HighMoistureSensor)
    
    with SensorRepo(test_session) as sensor_repo:
        sensor = sensor_repo.create(
            name="High Moisture Sensor",
            sensor_type="high_moisture",
            pin=1,
            plant_id=test_plant.id,
            calibration_min=0,
            calibration_max=1023
        )
        return sensor

