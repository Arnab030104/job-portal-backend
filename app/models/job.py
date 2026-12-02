from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base



class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(Integer,primary_key=True,index=True)
    title = Column(String(150),index=True,nullable=False)
    description = Column(Text,nullable=False)
    company_name = Column(String(150),nullable=False)
    location = Column(String(100),index=True,nullable=False)
    salary_min = Column(Integer,nullable=True)
    salary_max = Column(Integer,nullable=True)
    job_type = Column(String(50), default="FULL-time",nullable=False)
    is_active = Column(Boolean,default=True,nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default= lambda: datetime.now(timezone.utc),
        nullable=False
    )
    

    employer_id = Column(Integer, ForeignKey("users.id",ondelete="CASCADE"),nullable=False)

    employer = relationship("User",back_populates="jobs")
    applications = relationship("Application",back_populates="job",cascade="all, delete-orphan")