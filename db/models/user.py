from typing import List

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import Mapped, relationship

from db.engine import Base
from db.models.user_plant import user_plant_association


class User(Base):
    __tablename__ = 'user'

    id: Mapped[int] = Column(Integer, primary_key=True)
    name: Mapped[str] = Column(String)
    bark_id: Mapped[str] = Column(String)

    plants: Mapped[List["Plants"]] = relationship(
        "Plants",
        secondary=user_plant_association,
        back_populates="users"
    )

