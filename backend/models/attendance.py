from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database import Base

# Define status constants for validation
class AttendanceStatus:
    PRESENT = "present"
    LATE = "late"
    ABSENT = "absent"
    WORK_FROM_HOME = "work_from_home"
    LEAVE = "leave"
    HOLIDAY = "holiday"
    
    @classmethod
    def all_values(cls):
        return [cls.PRESENT, cls.LATE, cls.ABSENT, cls.WORK_FROM_HOME, cls.LEAVE, cls.HOLIDAY]

class AttendanceRecord(Base):
    __tablename__ = "attendance_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    timestamp = Column(DateTime(timezone=True), nullable=True)
    status = Column(String, default=AttendanceStatus.PRESENT, nullable=False)
    remarks = Column(String, nullable=True)
    recognized_image_path = Column(String, nullable=True)
    modified_by = Column(Integer, ForeignKey("app_users.id"), nullable=True)  # HR user who modified
    modified_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_finalized = Column(Boolean, default=False, nullable=False)  # True after 12:00 PM cutoff

    # Relationships
    user = relationship("User", back_populates="attendance_records")
    modifier = relationship("AppUser", foreign_keys=[modified_by])

    def __repr__(self):
        return f"<AttendanceRecord(id={self.id}, user_id={self.user_id}, status='{self.status}', timestamp='{self.timestamp}')>"