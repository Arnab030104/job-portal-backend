from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, model_validator


class JobCreate(BaseModel):
    title : str = Field(...,min_length=3,max_length=150,examples=["Python Backend Developer"])
    description: str = Field(...,min_length=10,examples=["Build scalable REST APIs with FastAPI and PostgreSQL"])
    company_name: str = Field(...,min_length=2, max_length=100, examples=["TechNova"])
    location: str = Field(...,min_length=2,max_length=100,examples=["Bengaluru / Delhi"])
    salary_min: int | None = Field(default=None,ge=0,examples=[600000])
    salary_max:int | None = Field(default=None,ge=0,examples=[900000])
    job_type:str = Field(default="Full-time",max_length=50, examples=["Full-time"])

    @model_validator(mode="after")
    def validate_salary_range(self):
        if self.salary_min is not None and self.salary_max is not None:
            if self.salary_min > self.salary_max:
                raise ValueError("Salary_min cannot be greater than salary_max")
        
        return self
    
class JobUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=150)
    description: str | None = Field(default=None, min_length=10)
    company_name: str | None = Field(default=None, min_length=2, max_length=150)
    location: str | None = Field(default=None, min_length=2, max_length=100)
    salary_min: int | None = Field(default=None, ge=0)
    salary_max: int | None = Field(default=None, ge=0)
    job_type: str | None = Field(default=None, max_length=50)
    is_active: bool | None = None
    
class JobResponse(BaseModel):
    id: int
    title: str
    description: str
    company_name: str
    location: str
    salary_min: int | None
    salary_max: int | None
    job_type: str
    is_active: bool
    employer_id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
    
class PaginatedJobResponse(BaseModel):
    total: int
    page: int
    size: int
    total_page: int
    items: list[JobResponse]