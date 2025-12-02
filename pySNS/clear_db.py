#!/usr/bin/env python3
"""
Utility script to clear the database.
WARNING: This will delete all data!
"""

import sys
from sqlalchemy import inspect, text
from db.engine import Base, engine, SessionLocal
from db.models import User, Plants, Sensor, SensorReading, Alert


def clear_database(confirm: bool = False):
    """
    Clear all data from the database.
    
    Args:
        confirm: If False, will prompt for confirmation
    """
    if not confirm:
        print("="*60)
        print("WARNING: This will delete ALL data from the database!")
        print("="*60)
        response = input("Type 'DELETE' to confirm: ").strip()
        if response != "DELETE":
            print("Cancelled. Database not cleared.")
            return False
    
    print("\nClearing database...")
    
    try:
        # Get all tables
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        with engine.connect() as connection:
            # Disable foreign key constraints for SQLite
            connection.execute(text("PRAGMA foreign_keys=OFF"))
            
            # Delete all data from each table
            for table in tables:
                connection.execute(text(f"DELETE FROM {table}"))
                print(f"  Cleared table: {table}")
            
            # Re-enable foreign key constraints
            connection.execute(text("PRAGMA foreign_keys=ON"))
            connection.commit()
        
        print("\n✓ Database cleared successfully!")
        return True
        
    except Exception as e:
        print(f"\n✗ Error clearing database: {e}")
        import traceback
        traceback.print_exc()
        return False


def show_database_stats():
    """Show current database statistics"""
    try:
        with SessionLocal() as session:
            from db.repository import UserRepo, PlantsRepo, SensorRepo, SensorReadingRepo, AlertRepo
            
            with UserRepo(session) as user_repo:
                users = user_repo.get_all()
            
            with PlantsRepo(session) as plants_repo:
                plants = plants_repo.get_all()
            
            with SensorRepo(session) as sensor_repo:
                sensors = sensor_repo.get_all()
            
            with SensorReadingRepo(session) as reading_repo:
                readings = reading_repo.get_all()
            
            with AlertRepo(session) as alert_repo:
                alerts = alert_repo.get_all()
            
            print("="*60)
            print("DATABASE STATISTICS")
            print("="*60)
            print(f"Users: {len(users)}")
            print(f"Plants: {len(plants)}")
            print(f"Sensors: {len(sensors)}")
            print(f"Readings: {len(readings)}")
            print(f"Alerts: {len(alerts)}")
            print("="*60)
            
    except Exception as e:
        print(f"Error getting database stats: {e}")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Clear database utility')
    parser.add_argument(
        '--confirm',
        action='store_true',
        help='Skip confirmation prompt (use with caution!)'
    )
    parser.add_argument(
        '--stats',
        action='store_true',
        help='Show database statistics instead of clearing'
    )
    
    args = parser.parse_args()
    
    if args.stats:
        show_database_stats()
    else:
        success = clear_database(confirm=args.confirm)
        sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()

