from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.models.application import Application
from app.models.job import Job
from app.models.user import User, UserRole
from app.schemas.application import ApplicationCreate, ApplicationStatusUpdate, ApplicantApplicationResponse, EmployerApplicationResponse
from app.dependencies.auth import require_role

router = APIRouter(prefix="/applications", tags=["Applications"])

@router.post("/{job_id}", response_model= ApplicantApplicationResponse, status_code= status.HTTP_201_CREATED)
def apply_for_job(
    job_id: int,
    app_data: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.APPLICANT]))
):
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    if not job.is_active:
        raise HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail="This job in no longer accepting applications"
        )
    
    existing = db.query(Application).filter(Application.job_id == job_id, Application.applicant_id == current_user.id).first()
    
    if existing:
        raise HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail="You have already applied fro this job."
        )
        
    new_application = Application(
        job_id = job_id,
        applicant_id = current_user.id,
        cover_letter = app_data.cover_letter,
        resume_url =  str(app_data.resume_url) if app_data.resume_url else None
    )
    
    try:
        db.add(new_application)
        db.commit()
        db.refresh(new_application)
        new_application.job = job
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail="You have already applied for this job"
        )
        
    return new_application

@router.get("/me", response_model= list[ApplicantApplicationResponse])
def get_my_applications(db: Session = Depends(get_db), current_user : User = Depends(require_role([UserRole.APPLICANT]))):
    
    applications = db.query(Application).options(joinedload(Application.job)).filter(Application.applicant_id == current_user.id).order_by(Application.applied_at.desc()).all()
    
    return applications

@router.get("/job/{job_id}", response_model= list[EmployerApplicationResponse])
def get_job_applications(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.EMPLOYER, UserRole.ADMIN]))
):
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND,detail="Job not found")
    
    if job.employer_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code= status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to view applications for this job."
        )
        
    applications = db.query(Application).options(joinedload(Application.applicant)).filter(Application.job_id == job_id).order_by(Application.applied_at.desc()).all()
    
    return applications

@router.patch("/{application_id}/status", response_model = EmployerApplicationResponse)
def update_application_status(application_id: int, status_data: ApplicationStatusUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_role([UserRole.EMPLOYER, UserRole.ADMIN]))):
    
    application = db.query(Application).options(joinedload(Application.job), joinedload(Application.applicant)).filter(Application.id == application_id).first()
    
    if not application:
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    if application.job.employer_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code= status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to update this application."
        )
    
    application.status = status_data.status
    db.commit()
    db.refresh(application)
    
    return application
