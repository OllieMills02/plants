"""
Tests for notification service functionality.
"""
import pytest
from unittest.mock import patch, MagicMock
from services import NotificationService
from db.repository import AlertRepo


class TestNotificationService:
    """Test notification service functionality"""
    
    def test_send_alert_notification_single_user(self, test_session, test_user):
        """Test sending notification for a single alert"""
        # Create a test plant and alert
        from db.repository import PlantsRepo, SensorRepo, AlertRepo
        from db.models import Alert
        
        with PlantsRepo(test_session) as plants_repo:
            plant = plants_repo.create(
                name="Test Plant",
                min_moisture_level=30,
                max_moisture_level=70,
                user_ids=[test_user.id]
            )
        
        with SensorRepo(test_session) as sensor_repo:
            sensor = sensor_repo.create(
                name="Test Sensor",
                sensor_type="mock",
                pin=0,
                plant_id=plant.id
            )
        
        with AlertRepo(test_session) as alert_repo:
            alert = alert_repo.create(
                plant_id=plant.id,
                sensor_id=sensor.id,
                alert_type="low",
                message="Test alert message",
                moisture_level=20.0
            )
        
        notification_service = NotificationService(session=test_session)
        
        # Mock the send_notification_to_users function
        with patch('services.notification_service.send_notification_to_users') as mock_send:
            mock_send.return_value = {"error": False, "message": "Success"}
            
            result = notification_service.send_alert_notification(alert)
            
            assert result is True
            mock_send.assert_called_once()
            call_args = mock_send.call_args
            assert call_args[1]['title'] == "Plant Alert"
            assert call_args[1]['message'] == "Test alert message"
            assert test_user.bark_id in call_args[1]['users']
        
        # Verify alert was marked as sent
        with AlertRepo(test_session) as alert_repo:
            updated_alert = alert_repo.get_by_id(alert.id)
            assert updated_alert.sent is True
    
    def test_send_alert_notification_multiple_users(self, test_session):
        """Test sending notification to multiple users for the same plant"""
        from db.repository import UserRepo, PlantsRepo, SensorRepo, AlertRepo
        
        # Create multiple users
        with UserRepo(test_session) as user_repo:
            user1 = user_repo.create(name="User 1", bark_id="bark_id_1")
            user2 = user_repo.create(name="User 2", bark_id="bark_id_2")
        
        # Create plant with multiple users
        with PlantsRepo(test_session) as plants_repo:
            plant = plants_repo.create(
                name="Shared Plant",
                min_moisture_level=30,
                max_moisture_level=70,
                user_ids=[user1.id, user2.id]
            )
        
        with SensorRepo(test_session) as sensor_repo:
            sensor = sensor_repo.create(
                name="Test Sensor",
                sensor_type="mock",
                pin=0,
                plant_id=plant.id
            )
        
        with AlertRepo(test_session) as alert_repo:
            alert = alert_repo.create(
                plant_id=plant.id,
                sensor_id=sensor.id,
                alert_type="low",
                message="Shared plant alert",
                moisture_level=20.0
            )
        
        notification_service = NotificationService(session=test_session)
        
        with patch('services.notification_service.send_notification_to_users') as mock_send:
            mock_send.return_value = {"error": False}
            
            result = notification_service.send_alert_notification(alert)
            
            assert result is True
            # Should send to both users
            call_args = mock_send.call_args
            bark_ids = call_args[1]['users']
            assert len(bark_ids) == 2
            assert "bark_id_1" in bark_ids
            assert "bark_id_2" in bark_ids
    
    def test_send_bulk_notifications(self, test_session, test_user):
        """Test sending bulk notifications"""
        from db.repository import PlantsRepo, SensorRepo, AlertRepo
        
        with PlantsRepo(test_session) as plants_repo:
            plant = plants_repo.create(
                name="Test Plant",
                min_moisture_level=30,
                max_moisture_level=70,
                user_ids=[test_user.id]
            )
        
        with SensorRepo(test_session) as sensor_repo:
            sensor = sensor_repo.create(
                name="Test Sensor",
                sensor_type="mock",
                pin=0,
                plant_id=plant.id
            )
        
        # Create multiple alerts
        alerts = []
        with AlertRepo(test_session) as alert_repo:
            for i in range(3):
                alert = alert_repo.create(
                    plant_id=plant.id,
                    sensor_id=sensor.id,
                    alert_type="low",
                    message=f"Alert {i+1}",
                    moisture_level=20.0 + i
                )
                alerts.append(alert)
        
        notification_service = NotificationService(session=test_session)
        
        with patch('services.notification_service.send_notification_to_users') as mock_send:
            mock_send.return_value = {"error": False}
            
            results = notification_service.send_bulk_notifications(alerts)
            
            assert results["successful"] == 3
            assert results["failed"] == 0
            assert results["total"] == 3
            
            # Verify all alerts were marked as sent
            with AlertRepo(test_session) as alert_repo:
                for alert in alerts:
                    updated = alert_repo.get_by_id(alert.id)
                    assert updated.sent is True
    
    def test_process_unsent_alerts(self, test_session, test_user):
        """Test processing unsent alerts"""
        from db.repository import PlantsRepo, SensorRepo, AlertRepo
        
        with PlantsRepo(test_session) as plants_repo:
            plant = plants_repo.create(
                name="Test Plant",
                min_moisture_level=30,
                max_moisture_level=70,
                user_ids=[test_user.id]
            )
        
        with SensorRepo(test_session) as sensor_repo:
            sensor = sensor_repo.create(
                name="Test Sensor",
                sensor_type="mock",
                pin=0,
                plant_id=plant.id
            )
        
        # Create unsent alerts and store their IDs
        alert_ids = []
        with AlertRepo(test_session) as alert_repo:
            for i in range(2):
                alert = alert_repo.create(
                    plant_id=plant.id,
                    sensor_id=sensor.id,
                    alert_type="low",
                    message=f"Unsent alert {i+1}",
                    moisture_level=20.0
                )
                alert_ids.append(alert.id)
        
        notification_service = NotificationService(session=test_session)
        
        with patch('services.notification_service.send_notification_to_users') as mock_send:
            mock_send.return_value = {"error": False}
            
            results = notification_service.process_unsent_alerts()
            
            # We should process at least our 2 alerts (may be more from other tests)
            assert results["total"] >= 2
            # Verify our alerts were processed
            with AlertRepo(test_session) as alert_repo:
                for alert_id in alert_ids:
                    alert = alert_repo.get_by_id(alert_id)
                    assert alert is not None
                    assert alert.sent is True

