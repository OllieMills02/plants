from bark.bark import send_notification_to_users
from db.engine import Base, engine
from db.repository import UserRepo, PlantsRepo
from db.models import User, Plants


def print_database_contents():
    """Print all users and plants in the database"""
    print("\n" + "="*50)
    print("DATABASE CONTENTS")
    print("="*50)
    
    with UserRepo() as user_repo:
        users = user_repo.get_all()
        print(f"\nUsers ({len(users)}):")
        if users:
            for user in users:
                print(f"  ID: {user.id}, Name: {user.name}, Bark ID: {user.bark_id}")
        else:
            print("  No users found")
    
    with PlantsRepo() as plants_repo:
        plants = plants_repo.get_all()
        print(f"\nPlants ({len(plants)}):")
        if plants:
            for plant in plants:
                print(f"  ID: {plant.id}, Name: {plant.name}, "
                      f"Moisture: {plant.min_moisture_level}-{plant.max_moisture_level}%, "
                      f"User ID: {plant.user_id}")
        else:
            print("  No plants found")
    
    print("="*50 + "\n")


def add_users():
    """Interactive function to add users"""
    print("\n" + "="*50)
    print("ADD USERS")
    print("="*50)
    print("Enter user details (or 'done' to finish)")
    
    with UserRepo() as user_repo:
        while True:
            name = input("\nEnter user name (or 'done' to finish): ").strip()
            if name.lower() == 'done':
                break
            
            if not name:
                print("Name cannot be empty. Please try again.")
                continue
            
            bark_id = input("Enter bark ID: ").strip()
            if not bark_id:
                print("Bark ID cannot be empty. Please try again.")
                continue
            
            try:
                user = user_repo.create(name=name, bark_id=bark_id)
                print(f"✓ User created successfully! ID: {user.id}, Name: {user.name}")
            except Exception as e:
                print(f"✗ Error creating user: {e}")


def add_plants():
    """Interactive function to add plants"""
    print("\n" + "="*50)
    print("ADD PLANTS")
    print("="*50)
    print("Enter plant details (or 'done' to finish)")
    
    # First, show available users
    with UserRepo() as user_repo:
        users = user_repo.get_all()
        if not users:
            print("\n⚠ No users found. Please add users first.")
            return
        
        print("\nAvailable users:")
        for user in users:
            print(f"  ID: {user.id}, Name: {user.name}")
    
    with PlantsRepo() as plants_repo:
        while True:
            name = input("\nEnter plant name (or 'done' to finish): ").strip()
            if name.lower() == 'done':
                break
            
            if not name:
                print("Name cannot be empty. Please try again.")
                continue
            
            try:
                min_moisture = int(input("Enter minimum moisture level: ").strip())
                max_moisture = int(input("Enter maximum moisture level: ").strip())
                
                if min_moisture >= max_moisture:
                    print("Minimum moisture level must be less than maximum. Please try again.")
                    continue
                
                # Get user IDs (can add multiple users)
                user_ids_input = input("Enter user ID(s), comma-separated for multiple: ").strip()
                user_ids = [int(uid.strip()) for uid in user_ids_input.split(',') if uid.strip()]
                
                if not user_ids:
                    print("✗ At least one user ID is required. Please try again.")
                    continue
                
                # Verify all users exist
                with UserRepo() as user_repo:
                    invalid_users = []
                    for user_id in user_ids:
                        user = user_repo.get_by_id(user_id)
                        if not user:
                            invalid_users.append(str(user_id))
                    
                    if invalid_users:
                        print(f"✗ User(s) with ID(s) {', '.join(invalid_users)} not found. Please try again.")
                        continue
                
                plant = plants_repo.create(
                    name=name,
                    min_moisture_level=min_moisture,
                    max_moisture_level=max_moisture,
                    user_ids=user_ids
                )
                print(f"✓ Plant created successfully! ID: {plant.id}, Name: {plant.name}")
                print(f"  Associated with {len(plant.users)} user(s): {', '.join([u.name for u in plant.users])}")
            except ValueError:
                print("✗ Invalid input. Please enter valid numbers.")
            except Exception as e:
                print(f"✗ Error creating plant: {e}")
                
def send_test_notification():
    """Interactive function to send notification to users"""
    print("\n" + "="*50)
    print("SENDING TEST NOTIFICATION")
    print("="*50)
    
    try:
        with UserRepo() as user_repo:
            users = user_repo.get_all()
            if not users:
                print("\n⚠ No users found. Please add users first.")
                return None
            
            bark_ids = [user.bark_id for user in users]
            print(f"\nSending notification to {len(bark_ids)} user(s)...")
            print(f"Bark IDs: {bark_ids}")
            
            response = send_notification_to_users("Test Notification", "Water plants?", bark_ids)
            
            if response.get("error"):
                print(f"\n✗ {response.get('message')}")
                if response.get('status_code'):
                    print(f"  Status Code: {response.get('status_code')}")
                if response.get('response_text'):
                    print(f"  Response: {response.get('response_text')}")
            else:
                print(f"\n✓ {response.get('message')}")
                if response.get('response'):
                    print(f"  API Response: {response.get('response')}")
            
            return response
            
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return None






if __name__ == '__main__':
    # Create all tables
    Base.metadata.create_all(bind=engine)
    print("Database initialized!")
    
    # Add users
    add_users()
    
    # Add plants
    add_plants()
    
    # Print database contents
    print_database_contents()

    response = send_test_notification()
    print(response)



