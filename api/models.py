from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON
from database import Base
from sqlalchemy.sql import func



class User(Base):
    __tablename__ = "accounts_user"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(150))
    email = Column(String(254))
    first_name = Column(String(150))
    last_name = Column(String(150))
    password = Column(String(128))
    is_active = Column(Boolean)
    is_staff = Column(Boolean)
    is_superuser = Column(Boolean)
    date_joined = Column(DateTime)
    photo = Column(String(100))
    
class RTDS(Base):
    __tablename__ = "RTDS"

    id = Column(Integer, primary_key=True, index=True)
    instrument_id = Column(String(30), nullable=False, index=True)
    data = Column(JSON, nullable=False)
    timestamp = Column(DateTime, nullable=False, server_default=func.now(), index=True)
    
    
