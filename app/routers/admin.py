from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, UserRole
from app.models.job import Job
from app.models.application import Application
from app.schemas.user import UserResponse
from app.dependencies.auth import require_role

router = APIRouter(prefix="/admin", tags=["Admin"], dependencies=[Depends(require_role([UserRole.ADMIN]))])

@router.get("/stats")
def get_platform_stats(db: Session = Depends(get_db)):
    
    return {
        "total_users": db.query(User).count(),
        "total_applicants": db.query(User).filter(User.role == UserRole.APPLICANT).count(),
        "total_employers": db.query(User).filter(User.role == UserRole.EMPLOYER).count(),
        "total_jobs": db.query(Job).count(),
        "active_jobs": db.query(Job).filter(Job.is_active == True).count(),
        "total_applications": db.query(Application).count()
    }
    
@router.get("/users", response_model= list[UserResponse])
def list_all_users(
    role: UserRole | None = Query(default=None, description="Optional Filter by role"),
    db: Session = Depends(get_db)
):
    query = db.query(User) 
    if role:
        query = query.filter(User.role == role)
    
    return query.order_by(User.created_at.desc()).all()

@router.patch("/users/{user_id}/status", response_model=UserResponse)
def toggle_user_active_status(
    user_id: int,
    is_active: bool = Query(..., description="Set true to activate or false to suspend user"),
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_role([UserRole.ADMIN]))
):
    if user_id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Admin cannot deactivate their own account."
        )

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.is_active = is_active
    db.commit()
    db.refresh(user)
    return user