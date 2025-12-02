#!/usr/bin/env python3
"""
Setup script to initialize database and add users, plants, and sensors.
Run this before starting the monitoring service.
"""

from db.engine import Base, engine
from db.repository import UserRepo, PlantsRepo, SensorRepo


def initialize_database():
    """Initialize the database (create tables)"""
    print("="*60)
    print("INITIALIZING DATABASE")
    print("="*60)
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables created")


def add_user_interactive():
    """Interactively add a user"""
    print("\n" + "="*60)
    print("ADD USER")
    print("="*60)
    
    name = input("Enter user name: ").strip()
    if not name:
        print("✗ Name cannot be empty")
        return None
    
    bark_id = input("Enter Bark device key: ").strip()
    if not bark_id:
        print("✗ Bark ID cannot be empty")
        return None
    
    try:
        with UserRepo() as user_repo:
            user = user_repo.create(name=name, bark_id=bark_id)
            print(f"✓ User created: {user.name} (ID: {user.id})")
            return user
    except Exception as e:
        print(f"✗ Error creating user: {e}")
        return None


def add_plant_interactive():
    """Interactively add a plant"""
    print("\n" + "="*60)
    print("ADD PLANT")
    print("="*60)
    
    # Show available users
    with UserRepo() as user_repo:
        users = user_repo.get_all()
        if not users:
            print("⚠ No users found. Please add users first.")
            return None
        
        print("\nAvailable users:")
        for user in users:
            print(f"  ID: {user.id}, Name: {user.name}")
    
    name = input("\nEnter plant name: ").strip()
    if not name:
        print("✗ Name cannot be empty")
        return None
    
    try:
        min_moisture = int(input("Enter minimum moisture level (0-100): ").strip())
        max_moisture = int(input("Enter maximum moisture level (0-100): ").strip())
        
        if min_moisture >= max_moisture:
            print("✗ Minimum must be less than maximum")
            return None
        
        if not (0 <= min_moisture <= 100 and 0 <= max_moisture <= 100):
            print("✗ Moisture levels must be between 0 and 100")
            return None
        
        user_ids_input = input("Enter user ID(s), comma-separated: ").strip()
        user_ids = [int(uid.strip()) for uid in user_ids_input.split(',') if uid.strip()]
        
        if not user_ids:
            print("✗ At least one user ID is required")
            return None
        
        # Verify users exist
        with UserRepo() as user_repo:
            invalid_users = []
            for user_id in user_ids:
                user = user_repo.get_by_id(user_id)
                if not user:
                    invalid_users.append(str(user_id))
            
            if invalid_users:
                print(f"✗ User(s) with ID(s) {', '.join(invalid_users)} not found")
                return None
        
        with PlantsRepo() as plants_repo:
            plant = plants_repo.create(
                name=name,
                min_moisture_level=min_moisture,
                max_moisture_level=max_moisture,
                user_ids=user_ids
            )
            user_names = [u.name for u in plant.users]
            print(f"✓ Plant created: {plant.name} (ID: {plant.id})")
            print(f"  Moisture range: {min_moisture}% - {max_moisture}%")
            print(f"  Associated users: {', '.join(user_names)}")
            return plant
            
    except ValueError:
        print("✗ Invalid input. Please enter valid numbers.")
        return None
    except Exception as e:
        print(f"✗ Error creating plant: {e}")
        return None


def add_sensor_interactive():
    """Interactively add a sensor"""
    print("\n" + "="*60)
    print("ADD SENSOR")
    print("="*60)
    
    # Show available plants
    with PlantsRepo() as plants_repo:
        plants = plants_repo.get_all()
        if not plants:
            print("⚠ No plants found. Please add plants first.")
            return None
        
        print("\nAvailable plants:")
        for plant in plants:
            print(f"  ID: {plant.id}, Name: {plant.name}")
    
    name = input("\nEnter sensor name: ").strip()
    if not name:
        print("✗ Name cannot be empty")
        return None
    
    print("\nAvailable sensor types:")
    print("  - mock (for testing, no hardware required)")
    print("  - capacitive (capacitive moisture sensor)")
    print("  - resistive (resistive moisture sensor)")
    print("  - analog (generic analog sensor)")
    
    sensor_type = input("Enter sensor type: ").strip().lower()
    if not sensor_type:
        print("✗ Sensor type cannot be empty")
        return None
    
    try:
        pin = int(input("Enter GPIO pin number (or 0 for mock): ").strip())
        plant_id = int(input("Enter plant ID: ").strip())
        
        # Verify plant exists
        with PlantsRepo() as plants_repo:
            plant = plants_repo.get_by_id(plant_id)
            if not plant:
                print(f"✗ Plant with ID {plant_id} not found")
                return None
        
        calibration = input("Set calibration? (y/n): ").strip().lower()
        calibration_min = None
        calibration_max = None
        
        if calibration == 'y':
            try:
                calibration_min = float(input("Enter dry reading (minimum): ").strip())
                calibration_max = float(input("Enter wet reading (maximum): ").strip())
                if calibration_min >= calibration_max:
                    print("✗ Dry reading must be less than wet reading")
                    return None
            except ValueError:
                print("✗ Invalid calibration values")
                return None
        
        with SensorRepo() as sensor_repo:
            sensor = sensor_repo.create(
                name=name,
                sensor_type=sensor_type,
                pin=pin,
                plant_id=plant_id,
                calibration_min=calibration_min,
                calibration_max=calibration_max
            )
            print(f"✓ Sensor created: {sensor.name} (ID: {sensor.id})")
            print(f"  Type: {sensor_type}, Pin: {pin}")
            print(f"  Plant: {plant.name}")
            if calibration_min and calibration_max:
                print(f"  Calibration: {calibration_min} (dry) - {calibration_max} (wet)")
            return sensor
            
    except ValueError:
        print("✗ Invalid input. Please enter valid numbers.")
        return None
    except Exception as e:
        print(f"✗ Error creating sensor: {e}")
        return None


def show_current_setup():
    """Show current database contents"""
    print("\n" + "="*60)
    print("CURRENT SETUP")
    print("="*60)
    
    with UserRepo() as user_repo:
        users = user_repo.get_all()
        print(f"\nUsers ({len(users)}):")
        if users:
            for user in users:
                print(f"  ID: {user.id}, Name: {user.name}, Bark ID: {user.bark_id}")
        else:
            print("  No users")
    
    with PlantsRepo() as plants_repo:
        plants = plants_repo.get_all()
        print(f"\nPlants ({len(plants)}):")
        if plants:
            for plant in plants:
                user_names = [u.name for u in plant.users]
                print(f"  ID: {plant.id}, Name: {plant.name}")
                print(f"    Moisture: {plant.min_moisture_level}% - {plant.max_moisture_level}%")
                print(f"    Users: {', '.join(user_names) if user_names else 'None'}")
        else:
            print("  No plants")
    
    with SensorRepo() as sensor_repo:
        sensors = sensor_repo.get_all()
        print(f"\nSensors ({len(sensors)}):")
        if sensors:
            for sensor in sensors:
                status = "Active" if sensor.is_active else "Inactive"
                print(f"  ID: {sensor.id}, Name: {sensor.name}")
                print(f"    Type: {sensor.sensor_type}, Pin: {sensor.pin}, Status: {status}")
                print(f"    Plant: {sensor.plant.name}")
        else:
            print("  No sensors")
    
    print("="*60)


def main():
    """Main setup workflow"""
    print("\n" + "="*60)
    print("WATER SENSOR MONITORING - SETUP")
    print("="*60)
    print("\nThis script will help you:")
    print("  1. Initialize the database")
    print("  2. Add users")
    print("  3. Add plants")
    print("  4. Add sensors")
    print("\nPress Ctrl+C at any time to exit\n")
    
    # Initialize database
    initialize_database()
    
    while True:
        print("\n" + "="*60)
        print("SETUP MENU")
        print("="*60)
        print("1. Add User")
        print("2. Add Plant")
        print("3. Add Sensor")
        print("4. Show Current Setup")
        print("5. Exit and Start Monitoring")
        print("="*60)
        
        choice = input("\nEnter choice (1-5): ").strip()
        
        if choice == '1':
            add_user_interactive()
        elif choice == '2':
            add_plant_interactive()
        elif choice == '3':
            add_sensor_interactive()
        elif choice == '4':
            show_current_setup()
        elif choice == '5':
            print("\n" + "="*60)
            print("SETUP COMPLETE")
            print("="*60)
            print("\nTo start monitoring, run:")
            print("  python monitor.py")
            print("\nOr with custom interval:")
            print("  python monitor.py --interval 120  # Check every 2 minutes")
            print("\nOr run once for testing:")
            print("  python monitor.py --once")
            break
        else:
            print("✗ Invalid choice. Please enter 1-5.")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled.")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()

