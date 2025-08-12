from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, Enum, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from core.database import Base
import enum

class UserRole(enum.Enum):
    admin = "admin"      # Match existing database value
    HR = "HR"            # Keep existing database value  
    user = "user"        # Match existing database value
    employee = "employee" # New role for employees
    
    # For backwards compatibility
    ADMIN = "admin"
    USER = "user"
    EMPLOYEE = "employee"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    images = Column(JSON, nullable=False)
    embeddings = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships - using string reference to avoid circular import
    attendance_records = relationship("AttendanceRecord", back_populates="user", lazy="dynamic")

class AppUser(Base):
    __tablename__ = "app_users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.ADMIN, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # Link to User for employees
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship to User (for employees)
    linked_user = relationship("User", foreign_keys=[user_id])

class RecognitionReport(Base):
    __tablename__ = "recognition_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    name = Column(String, nullable=False)
    camera_id = Column(String, nullable=False)
    date = Column(String, nullable=False)
    time = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class UnknownFace(Base):
    __tablename__ = "unknown_faces"
    
    id = Column(Integer, primary_key=True, index=True)
    image_path = Column(String, nullable=False)
    embedding = Column(JSON, nullable=False)
    camera_id = Column(String, nullable=False)
    detected_time = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="unidentified", nullable=False)  # unidentified, reviewed, identified
    confidence_score = Column(String, nullable=True)  # Store max confidence against known faces
    frame_number = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)

class Notification(Base):
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    type = Column(String, nullable=False)  # 'unknown_face', 'security_alert', etc.
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    
    # Notification payload
    alert_id = Column(String, nullable=False, unique=True)  # UUID for tracking
    image_path = Column(String, nullable=True)
    camera_id = Column(String, nullable=False)
    
    # Unknown face reference
    unknown_face_id = Column(Integer, ForeignKey("unknown_faces.id"), nullable=True)
    
    # Status tracking
    is_read = Column(Boolean, default=False, nullable=False)
    read_at = Column(DateTime, nullable=True)
    read_by = Column(Integer, ForeignKey("app_users.id"), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)  # Optional expiration
    
    # Relationships
    unknown_face = relationship("UnknownFace", foreign_keys=[unknown_face_id])
    reader = relationship("AppUser", foreign_keys=[read_by])
