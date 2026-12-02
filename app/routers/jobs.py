from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.job import Job
from app.models.user import User, UserRole
from app.schemas.job import JobCreate, JobUpdate, JobResponse, PaginatedJobResponse
from app.dependencies.auth import require_role
import math
from sqlalchemy import or_

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.post("/", response_model= JobResponse, status_code= status.HTTP_201_CREATED)
def create_job(
    job_data: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.EMPLOYER,UserRole.ADMIN]))
):
    new_job = Job(
        **job_data.model_dump(),
        employer_id = current_user.id
    )
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return new_job

@router.get("/",response_model= PaginatedJobResponse)
def list_jobs(
    search: str | None = Query(default=None, min_length=1,max_length=100,description="Search title, description or company"),
    location: str | None = Query(default=None, min_length=1,max_length=100, description="Filter by location"),
    job_type: str | None = Query(default=None, max_length=50,description="e.g., Full-time, Internship, Remote"),
    min_salary: int | None = Query(default=None, ge=0, description="Minimum salary threshold"),
    page: int = Query(default=1, ge=1, description="Page number (starts at 1)"),
    size: int = Query(default=10, ge=1, le=50, description="Items per page (max 50)"),
    db: Session = Depends(get_db)
    ):
    
    query = db.query(Job).filter(Job.is_active == True)
    
    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(or_(
            Job.title.ilike(pattern),
            Job.description.ilike(pattern),
            Job.company_name.ilike(pattern),
        ))
    if location:
        query = query.filter(Job.location.ilike(f"%{location.strip()}%"))
        
    if job_type:
        query = query.filter(Job.job_type.ilike(job_type.strip()))
        
    if min_salary is not None:
        query = query.filter(Job.salary_max >= min_salary)
        
    total = query.count()
    total_page = math.ceil(total / size) if total > 0 else 1
    
    offset = (page -1) * size

    jobs = (
        query.order_by(Job.created_at.desc(), Job.id.desc()).offset(offset).limit(size).all()
    )
    
    return {
        "total":total,
        "page":page,
        "size":size,
        "total_page":total_page,
        "items": jobs,
    }
    
    
    
    
    
    return db.query(Job).filter(Job.is_active == True).order_by(Job.created_at.desc()).all()

@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    return job

@router.put("/{job_id}", response_model=JobResponse)
def Update_job(job_id: int, job_data: JobUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_role([UserRole.EMPLOYER, UserRole.ADMIN]))):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
        
    if job.employer_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code= status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to modify this job posting."
        )
    
    update_fields = job_data.model_dump(exclude_unset=True)
    
    for field, value in update_fields.items():
        setattr(job, field, value)
        
    db.commit()
    db.refresh(job)
    return job

@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(job_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role([UserRole.EMPLOYER, UserRole.ADMIN]))):
    
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    if job.employer_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to delete this job posting."
        )
        
    db.delete(job)
    db.commit()
    
    return None