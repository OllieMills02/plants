from typing import Optional, List
from sqlalchemy.orm import Session

from db.models.user import User
from db.engine import SessionLocal


class UserRepo:
    def __init__(self, session: Optional[Session] = None):
        """Initialize repository with optional session. If not provided, creates a new one."""
        self.session = session or SessionLocal()
        self._own_session = session is None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._own_session:
            self.session.close()

    def create(self, name: str, bark_id: str) -> User:
        """Create a new user"""
        user = User(name=name, bark_id=bark_id)
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return self.session.query(User).filter(User.id == user_id).first()

    def get_by_bark_id(self, bark_id: str) -> Optional[User]:
        """Get user by bark_id"""
        return self.session.query(User).filter(User.bark_id == bark_id).first()

    def get_all(self) -> List[User]:
        """Get all users"""
        return self.session.query(User).all()

    def update(self, user_id: int, name: Optional[str] = None, bark_id: Optional[str] = None) -> Optional[User]:
        """Update user by ID"""
        user = self.get_by_id(user_id)
        if not user:
            return None
        
        if name is not None:
            user.name = name
        if bark_id is not None:
            user.bark_id = bark_id
        
        self.session.commit()
        self.session.refresh(user)
        return user

    def delete(self, user_id: int) -> bool:
        """Delete user by ID"""
        user = self.get_by_id(user_id)
        if not user:
            return False
        
        self.session.delete(user)
        self.session.commit()
        return True

