import requests
from typing import List, Dict, Any

def send_notification_to_users(title: str, message: str, users: List[str]) -> Dict[str, Any]:
    """
    Send notification to multiple users via Bark API using bulk push
    
    Args:
        title: Notification title
        message: Notification message/body
        users: List of Bark device keys
        
    Returns:
        Dictionary with API response or error information
    """
    if not users:
        return {
            "error": True,
            "message": "No device keys provided"
        }
    
    try:
        # Bark API supports bulk push with device_keys array
        payload = {
            "title": title,
            "body": message,
            "sound": "minuet",
            "group": "Reminders",
            "device_keys": users
        }
        
        response = requests.post(
            "https://api.day.app/push",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        # Check if request was successful
        response.raise_for_status()
        response_data = response.json()
        
        return {
            "error": False,
            "message": f"Successfully sent notification to {len(users)} device(s)",
            "response": response_data,
            "device_count": len(users)
        }
        
    except requests.exceptions.RequestException as e:
        return {
            "error": True,
            "message": f"Failed to send notification: {str(e)}",
            "status_code": getattr(e.response, 'status_code', None) if hasattr(e, 'response') else None,
            "response_text": getattr(e.response, 'text', None) if hasattr(e, 'response') else None
        }
    except Exception as e:
        return {
            "error": True,
            "message": f"Unexpected error: {str(e)}"
        }