from sqlalchemy import Column, Integer, String, DateTime, Text, JSON
from datetime import datetime
from core.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    images = Column(JSON, nullable=False)
    embeddings = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class RecognitionReport(Base):
    __tablename__ = "recognition_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    name = Column(String, nullable=False)
    camera_id = Column(String, nullable=False)
    date = Column(String, nullable=False)
    time = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
