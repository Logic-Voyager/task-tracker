# the table page

from sqlalchemy import Column, Integer, String, Boolean
from database import Base

class TaskDB(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key = True)
    title = Column(String(200), nullable = False)
    description = Column(String(1000), nullable = True)
    done = Column(Boolean, default = False)
    owner_id = Column(Integer, nullable= True)

class UserDB(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique = True, nullable = False)
    hashed_password = Column(String(255), nullable = False)

