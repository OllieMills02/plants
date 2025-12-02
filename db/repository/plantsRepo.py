from typing import Optional, List
from sqlalchemy.orm import Session

from db.models.plants import Plants
from db.engine import SessionLocal


class PlantsRepo:
    def __init__(self, session: Optional[Session] = None):
        """Initialize repository with optional session. If not provided, creates a new one."""
        self.session = session or SessionLocal()
        self._own_session = session is None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._own_session:
            self.session.close()

    def create(self, name: str, min_moisture_level: int, max_moisture_level: int, user_ids: list[int] = None) -> Plants:
        """
        Create a new plant
        
        Args:
            name: Plant name
            min_moisture_level: Minimum acceptable moisture level
            max_moisture_level: Maximum acceptable moisture level
            user_ids: List of user IDs to associate with this plant (optional)
        """
        from db.repository import UserRepo
        
        plant = Plants(
            name=name,
            min_moisture_level=min_moisture_level,
            max_moisture_level=max_moisture_level
        )
        
        # Associate with users if provided
        if user_ids:
            with UserRepo(self.session) as user_repo:
                for user_id in user_ids:
                    user = user_repo.get_by_id(user_id)
                    if user:
                        plant.users.append(user)
        
        self.session.add(plant)
        self.session.commit()
        self.session.refresh(plant)
        return plant

    def get_by_id(self, plant_id: int) -> Optional[Plants]:
        """Get plant by ID"""
        return self.session.query(Plants).filter(Plants.id == plant_id).first()

    def get_by_user_id(self, user_id: int) -> List[Plants]:
        """Get all plants for a user"""
        from db.models import User
        user = self.session.query(User).filter(User.id == user_id).first()
        if user:
            return user.plants
        return []
    
    def add_user_to_plant(self, plant_id: int, user_id: int) -> bool:
        """Add a user to a plant's user list"""
        from db.repository import UserRepo
        
        plant = self.get_by_id(plant_id)
        if not plant:
            return False
        
        with UserRepo(self.session) as user_repo:
            user = user_repo.get_by_id(user_id)
            if not user:
                return False
            
            if user not in plant.users:
                plant.users.append(user)
                self.session.commit()
        
        return True
    
    def remove_user_from_plant(self, plant_id: int, user_id: int) -> bool:
        """Remove a user from a plant's user list"""
        from db.repository import UserRepo
        
        plant = self.get_by_id(plant_id)
        if not plant:
            return False
        
        with UserRepo(self.session) as user_repo:
            user = user_repo.get_by_id(user_id)
            if not user:
                return False
            
            if user in plant.users:
                plant.users.remove(user)
                self.session.commit()
        
        return True

    def get_all(self) -> List[Plants]:
        """Get all plants"""
        return self.session.query(Plants).all()

    def update(self, plant_id: int, name: Optional[str] = None, 
               min_moisture_level: Optional[int] = None, 
               max_moisture_level: Optional[int] = None) -> Optional[Plants]:
        """Update plant by ID"""
        plant = self.get_by_id(plant_id)
        if not plant:
            return None
        
        if name is not None:
            plant.name = name
        if min_moisture_level is not None:
            plant.min_moisture_level = min_moisture_level
        if max_moisture_level is not None:
            plant.max_moisture_level = max_moisture_level
        
        self.session.commit()
        self.session.refresh(plant)
        return plant

    def delete(self, plant_id: int) -> bool:
        """Delete plant by ID"""
        plant = self.get_by_id(plant_id)
        if not plant:
            return False
        
        self.session.delete(plant)
        self.session.commit()
        return True

