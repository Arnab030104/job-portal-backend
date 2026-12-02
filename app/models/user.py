import enum
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.orm import relationship
from app.database import Base


class UserRole(str, enum.Enum):
    APPLICANT = "applicant"
    EMPLOYER = "employer"
    ADMIN = "admin"
    
    
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(30),nullable=False)
    email = Column(String(255), unique=True,index=True,nullable=False)
    hashed_password = Column(String(255),nullable=False)
    role = Column(Enum(UserRole), default=UserRole.APPLICANT, nullable=False)
    is_active = Column(Boolean, default=True,nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    
    jobs = relationship("Job",back_populates="employer",cascade="all, delete-orphan")
    applications = relationship("Application",back_populates="applicant",cascade="all, delete-orphan")