#!/usr/bin/env python3
"""
Main monitoring service for water sensors.
Run this on your Raspberry Pi to continuously monitor sensors and send alerts.
"""

import time
import logging
import signal
import sys
from datetime import datetime, timezone

from db.engine import Base, engine, SessionLocal
from services import MonitoringService, NotificationService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('monitor.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


class MonitorService:
    """Main monitoring service that runs continuously"""
    
    def __init__(self, check_interval: int = 300):
        """
        Initialize monitoring service
        
        Args:
            check_interval: Time in seconds between sensor checks (default: 5 minutes)
        """
        self.check_interval = check_interval
        self.running = False
        self.session = SessionLocal()
        
        # Initialize services
        self.monitoring_service = MonitoringService(session=self.session)
        self.notification_service = NotificationService(session=self.session)
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"Received signal {signum}, shutting down gracefully...")
        self.stop()
    
    def start(self):
        """Start the monitoring service"""
        logger.info("="*60)
        logger.info("Water Sensor Monitoring Service Starting")
        logger.info("="*60)
        logger.info(f"Check interval: {self.check_interval} seconds ({self.check_interval/60:.1f} minutes)")
        
        # Initialize database
        Base.metadata.create_all(bind=engine)
        logger.info("Database initialized")
        
        self.running = True
        
        try:
            while self.running:
                cycle_start = datetime.now(timezone.utc)
                logger.info(f"Starting monitoring cycle at {cycle_start}")
                
                try:
                    # Monitor all sensors
                    alerts = self.monitoring_service.monitor_all_sensors()
                    
                    if alerts:
                        logger.info(f"Generated {len(alerts)} alert(s)")
                        
                        # Send notifications for new alerts
                        results = self.notification_service.send_bulk_notifications(alerts)
                        logger.info(f"Notifications: {results['successful']} successful, "
                                  f"{results['failed']} failed out of {results['total']} total")
                    else:
                        logger.info("No alerts generated - all sensors within acceptable range")
                    
                    # Process any unsent alerts (in case previous sends failed)
                    unsent_results = self.notification_service.process_unsent_alerts()
                    if unsent_results.get("total", 0) > 0:
                        logger.info(f"Processed {unsent_results.get('total', 0)} unsent alert(s)")
                    
                except Exception as e:
                    logger.error(f"Error in monitoring cycle: {e}", exc_info=True)
                
                cycle_duration = (datetime.now(timezone.utc) - cycle_start).total_seconds()
                logger.info(f"Cycle completed in {cycle_duration:.2f} seconds")
                
                # Wait for next cycle (with interruptible sleep)
                if self.running:
                    logger.info(f"Waiting {self.check_interval} seconds until next cycle...")
                    # Sleep in smaller chunks to allow faster response to stop signal
                    elapsed = 0
                    while self.running and elapsed < self.check_interval:
                        sleep_time = min(1.0, self.check_interval - elapsed)  # Check every second
                        time.sleep(sleep_time)
                        elapsed += sleep_time
        
        except KeyboardInterrupt:
            logger.info("Interrupted by user")
        finally:
            self.stop()
    
    def stop(self):
        """Stop the monitoring service"""
        if not self.running:
            return  # Already stopped
        
        logger.info("Stopping monitoring service...")
        self.running = False
        
        # Cleanup
        try:
            self.monitoring_service.cleanup()
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
        
        try:
            self.session.close()
        except Exception as e:
            logger.error(f"Error closing session: {e}")
        
        logger.info("Monitoring service stopped")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Water Sensor Monitoring Service')
    parser.add_argument(
        '--interval',
        type=int,
        default=300,
        help='Check interval in seconds (default: 300 = 5 minutes)'
    )
    parser.add_argument(
        '--once',
        action='store_true',
        help='Run monitoring cycle once and exit (for testing)'
    )
    
    args = parser.parse_args()
    
    service = MonitorService(check_interval=args.interval)
    
    if args.once:
        # Run once for testing
        logger.info("Running single monitoring cycle...")
        alerts = service.monitoring_service.monitor_all_sensors()
        if alerts:
            service.notification_service.send_bulk_notifications(alerts)
        service.stop()
    else:
        # Run continuously
        service.start()


if __name__ == '__main__':
    main()

