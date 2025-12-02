"""
Tests for repository functionality.
"""
import pytest
from db.repository import UserRepo, PlantsRepo, SensorRepo, SensorReadingRepo, AlertRepo


class TestUserRepo:
    """Test user repository"""
    
    def test_create_user(self, test_session):
        """Test creating a user"""
        with UserRepo(test_session) as user_repo:
            user = user_repo.create(
                name="New User",
                bark_id="new_bark_id"
            )
            
            assert user.id is not None
            assert user.name == "New User"
            assert user.bark_id == "new_bark_id"
    
    def test_get_user_by_id(self, test_session, test_user):
        """Test getting user by ID"""
        with UserRepo(test_session) as user_repo:
            found = user_repo.get_by_id(test_user.id)
            
            assert found is not None
            assert found.id == test_user.id
            assert found.name == test_user.name
    
    def test_get_user_by_bark_id(self, test_user):
        """Test getting user by bark_id"""
        with UserRepo() as user_repo:
            found = user_repo.get_by_bark_id(test_user.bark_id)
            
            assert found is not None
            assert found.bark_id == test_user.bark_id


class TestPlantsRepo:
    """Test plants repository"""
    
    def test_create_plant_single_user(self, test_session, test_user):
        """Test creating a plant with a single user"""
        with PlantsRepo(test_session) as plants_repo:
            plant = plants_repo.create(
                name="New Plant",
                min_moisture_level=30,
                max_moisture_level=70,
                user_ids=[test_user.id]
            )
            
            assert plant.id is not None
            assert plant.name == "New Plant"
            assert len(plant.users) == 1
            assert plant.users[0].id == test_user.id
    
    def test_create_plant_multiple_users(self, test_session):
        """Test creating a plant with multiple users"""
        with UserRepo(test_session) as user_repo:
            user1 = user_repo.create(name="User 1", bark_id="bark1")
            user2 = user_repo.create(name="User 2", bark_id="bark2")
        
        with PlantsRepo(test_session) as plants_repo:
            plant = plants_repo.create(
                name="Shared Plant",
                min_moisture_level=30,
                max_moisture_level=70,
                user_ids=[user1.id, user2.id]
            )
            
            assert len(plant.users) == 2
            user_ids = [u.id for u in plant.users]
            assert user1.id in user_ids
            assert user2.id in user_ids
    
    def test_get_plants_by_user_id(self, test_session, test_user):
        """Test getting plants by user ID"""
        with PlantsRepo(test_session) as plants_repo:
            plant1 = plants_repo.create(
                name="Plant 1",
                min_moisture_level=30,
                max_moisture_level=70,
                user_ids=[test_user.id]
            )
            plant2 = plants_repo.create(
                name="Plant 2",
                min_moisture_level=40,
                max_moisture_level=80,
                user_ids=[test_user.id]
            )
        
        with PlantsRepo(test_session) as plants_repo:
            user_plants = plants_repo.get_by_user_id(test_user.id)
            
            assert len(user_plants) >= 2
            plant_names = [p.name for p in user_plants]
            assert "Plant 1" in plant_names
            assert "Plant 2" in plant_names
    
    def test_add_user_to_plant(self, test_session, test_plant):
        """Test adding a user to a plant"""
        with UserRepo(test_session) as user_repo:
            new_user = user_repo.create(name="New User", bark_id="new_bark")
        
        with PlantsRepo(test_session) as plants_repo:
            result = plants_repo.add_user_to_plant(test_plant.id, new_user.id)
            
            assert result is True
            
            # Verify user was added
            plant = plants_repo.get_by_id(test_plant.id)
            user_ids = [u.id for u in plant.users]
            assert new_user.id in user_ids
    
    def test_remove_user_from_plant(self, test_session, test_plant, test_user):
        """Test removing a user from a plant"""
        with PlantsRepo(test_session) as plants_repo:
            # Verify user is associated
            plant = plants_repo.get_by_id(test_plant.id)
            assert test_user.id in [u.id for u in plant.users]
            
            # Remove user
            result = plants_repo.remove_user_from_plant(test_plant.id, test_user.id)
            
            assert result is True
            
            # Verify user was removed
            plant = plants_repo.get_by_id(test_plant.id)
            user_ids = [u.id for u in plant.users]
            assert test_user.id not in user_ids


class TestSensorRepo:
    """Test sensor repository"""
    
    def test_create_sensor(self, test_session, test_plant):
        """Test creating a sensor"""
        with SensorRepo(test_session) as sensor_repo:
            sensor = sensor_repo.create(
                name="New Sensor",
                sensor_type="mock",
                pin=5,
                plant_id=test_plant.id,
                calibration_min=0,
                calibration_max=1023
            )
            
            assert sensor.id is not None
            assert sensor.name == "New Sensor"
            assert sensor.sensor_type == "mock"
            assert sensor.plant_id == test_plant.id
    
    def test_get_active_sensors(self, test_session, test_sensor):
        """Test getting active sensors"""
        with SensorRepo(test_session) as sensor_repo:
            active_sensors = sensor_repo.get_active_sensors()
            
            assert len(active_sensors) > 0
            assert test_sensor.id in [s.id for s in active_sensors]


class TestSensorReadingRepo:
    """Test sensor reading repository"""
    
    def test_create_reading(self, test_session, test_sensor):
        """Test creating a sensor reading"""
        with SensorReadingRepo(test_session) as reading_repo:
            reading = reading_repo.create(
                sensor_id=test_sensor.id,
                raw_value=500.0,
                moisture_percentage=48.9
            )
            
            assert reading.id is not None
            assert reading.sensor_id == test_sensor.id
            assert reading.raw_value == 500.0
            assert reading.moisture_percentage == 48.9
    
    def test_get_latest_reading(self, test_session, test_sensor):
        """Test getting latest reading for a sensor"""
        with SensorReadingRepo(test_session) as reading_repo:
            # Create multiple readings
            reading_repo.create(test_sensor.id, 400.0, 39.1)
            reading_repo.create(test_sensor.id, 500.0, 48.9)
            reading_repo.create(test_sensor.id, 600.0, 58.6)
            
            latest = reading_repo.get_latest_by_sensor_id(test_sensor.id)
            
            assert latest is not None
            assert latest.moisture_percentage == 58.6  # Most recent


class TestAlertRepo:
    """Test alert repository"""
    
    def test_create_alert(self, test_session, test_plant, test_sensor):
        """Test creating an alert"""
        with AlertRepo(test_session) as alert_repo:
            alert = alert_repo.create(
                plant_id=test_plant.id,
                sensor_id=test_sensor.id,
                alert_type="low",
                message="Test alert",
                moisture_level=20.0
            )
            
            assert alert.id is not None
            assert alert.alert_type == "low"
            assert alert.sent is False
            assert alert.acknowledged is False
    
    def test_get_unsent_alerts(self, test_session, test_plant, test_sensor):
        """Test getting unsent alerts"""
        with AlertRepo(test_session) as alert_repo:
            # Create sent and unsent alerts
            alert1 = alert_repo.create(
                test_plant.id, test_sensor.id, "low", "Alert 1", 20.0
            )
            alert2 = alert_repo.create(
                test_plant.id, test_sensor.id, "high", "Alert 2", 80.0
            )
            
            # Refresh to ensure we have the latest state
            test_session.refresh(alert1)
            test_session.refresh(alert2)
            
            # Mark one as sent
            alert_repo.mark_as_sent(alert1.id)
            
            # Refresh again
            test_session.refresh(alert1)
            
            # Get unsent alerts
            unsent = alert_repo.get_unsent_alerts()
            
            # Filter to only our alerts
            our_unsent = [a for a in unsent if a.id in [alert1.id, alert2.id]]
            
            assert len(our_unsent) == 1
            assert our_unsent[0].id == alert2.id

