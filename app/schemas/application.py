from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl, ConfigDict
from app.models.application import ApplicationStatus


class ApplicationCreate(BaseModel):
    cover_letter: str | None = Field(default=None,max_length=2000,examples=["I am an MCA student skilled in pythod, FastAPI, and PostgreSQL."])
    resume_url: HttpUrl | None = Field(default= None, examples=["https://drive.google.com/file/d/my-resume"])
    
    
class ApplicationStatusUpdate(BaseModel):
    status: ApplicationStatus = Field(...,examples=["ApplicationStatus.SHORTLISTED"])

class JobSummary(BaseModel):
    id: int
    title: str
    company_name: str
    location: str

    model_config = ConfigDict(from_attributes=True)
    
class ApplicantSummary(BaseModel):
    id: int
    full_name: str
    email: str

    model_config = ConfigDict(from_attributes=True)
    
class ApplicantApplicationResponse(BaseModel):
    id: int
    status: ApplicationStatus
    cover_letter: str | None
    resume_url: str | None
    applied_at: datetime
    job: JobSummary
    
    model_config = ConfigDict(from_attributes=True)
    
    
class EmployerApplicationResponse(BaseModel):
    id: int
    status: ApplicationStatus
    cover_letter: str | None
    resume_url: str | None
    applied_at: datetime
    applicant: ApplicantSummary
    
    model_config = ConfigDict(from_attributes=True)
    
    