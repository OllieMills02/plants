import logging
from typing import List

from db.repository import AlertRepo, UserRepo
from db.models import Alert
from bark.bark import send_notification_to_users

logger = logging.getLogger(__name__)


class NotificationService:
    """
    Service for sending notifications when alerts are triggered.
    """
    
    def __init__(self, session=None):
        """
        Initialize notification service
        
        Args:
            session: Optional database session (for transaction management)
        """
        self.session = session
    
    def send_alert_notification(self, alert: Alert) -> bool:
        """
        Send notification for a single alert to all users associated with the plant.
        
        Args:
            alert: Alert to send notification for
            
        Returns:
            True if notification sent successfully, False otherwise
        """
        try:
            # Get all users associated with the plant
            plant = alert.plant
            if not plant.users:
                logger.warning(f"No users associated with plant {plant.id}")
                return False
            
            # Collect bark_ids from all users
            bark_ids = [user.bark_id for user in plant.users if user.bark_id]
            
            if not bark_ids:
                logger.warning(f"No bark_ids found for users of plant {plant.id}")
                return False
            
            # Send notification to all users
            response = send_notification_to_users(
                title="Plant Alert",
                message=alert.message,
                users=bark_ids
            )
            
            if response.get("error"):
                logger.error(f"Failed to send notification: {response.get('message')}")
                return False
            
            # Mark alert as sent
            with AlertRepo(self.session) as alert_repo:
                alert_repo.mark_as_sent(alert.id)
            
            logger.info(f"Notification sent for alert {alert.id} to {len(bark_ids)} user(s)")
            return True
                
        except Exception as e:
            logger.error(f"Error sending notification for alert {alert.id}: {e}")
            return False
    
    def send_bulk_notifications(self, alerts: List[Alert]) -> dict:
        """
        Send notifications for multiple alerts, grouping by user.
        
        Args:
            alerts: List of alerts to send notifications for
            
        Returns:
            Dictionary with success/failure counts
        """
        results = {
            "successful": 0,
            "failed": 0,
            "total": len(alerts)
        }
        
        # Group alerts by user (a plant can have multiple users)
        user_alerts: dict = {}
        for alert in alerts:
            plant = alert.plant
            # Each plant can have multiple users, so we need to send to all of them
            for user in plant.users:
                user_id = user.id
                if user_id not in user_alerts:
                    user_alerts[user_id] = []
                user_alerts[user_id].append(alert)
        
        # Send notifications grouped by user
        try:
            with UserRepo(self.session) as user_repo:
                for user_id, user_alert_list in user_alerts.items():
                    user = user_repo.get_by_id(user_id)
                    
                    if not user or not user.bark_id:
                        logger.warning(f"No bark_id for user {user_id}")
                        results["failed"] += len(user_alert_list)
                        continue
                    
                    # Create combined message for multiple alerts
                    if len(user_alert_list) == 1:
                        message = user_alert_list[0].message
                    else:
                        message = f"You have {len(user_alert_list)} plant alerts:\n"
                        message += "\n".join([f"• {alert.message}" for alert in user_alert_list])
                    
                    # Send notification
                    response = send_notification_to_users(
                        title="Plant Alerts",
                        message=message,
                        users=[user.bark_id]
                    )
                    
                    if response.get("error"):
                        logger.error(f"Failed to send notification to user {user_id}: {response.get('message')}")
                        results["failed"] += len(user_alert_list)
                    else:
                        # Mark all alerts as sent (only once per alert, not per user)
                        with AlertRepo(self.session) as alert_repo:
                            for alert in user_alert_list:
                                # Only mark as sent if not already sent
                                if not alert.sent:
                                    alert_repo.mark_as_sent(alert.id)
                        
                        results["successful"] += len(user_alert_list)
                        logger.info(f"Sent {len(user_alert_list)} notification(s) to user {user_id}")
        
        except Exception as e:
            logger.error(f"Error in send_bulk_notifications: {e}")
            results["failed"] = results["total"]
        
        return results
    
    def process_unsent_alerts(self) -> dict:
        """
        Process all unsent alerts and send notifications.
        
        Returns:
            Dictionary with processing results
        """
        try:
            with AlertRepo(self.session) as alert_repo:
                unsent_alerts = alert_repo.get_unsent_alerts()
            
            if not unsent_alerts:
                return {"successful": 0, "failed": 0, "total": 0}
            
            logger.info(f"Processing {len(unsent_alerts)} unsent alert(s)")
            return self.send_bulk_notifications(unsent_alerts)
            
        except Exception as e:
            logger.error(f"Error processing unsent alerts: {e}")
            return {"successful": 0, "failed": 0, "total": 0, "error": str(e)}

