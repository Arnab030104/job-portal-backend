from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate, PasswordChange
from app.dependencies.auth import get_current_user
from app.core.security import verify_password, hash_password

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me", response_model=UserResponse)
def read_own_profile(current_user: User = Depends(get_current_user)):
    return current_user

@router.patch("/me", response_model=UserResponse)
def update_own_profile(
    profile_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    current_user.full_name = profile_data.full_name.strip()
    db.commit()
    db.refresh(current_user)
    return current_user


@router.post("/me/change-password", status_code= status.HTTP_200_OK)
def change_password(
    pwd_data: PasswordChange,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not verify_password(pwd_data.currrent_password, current_user.hashed_password):
        raise HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect."
        )
    if pwd_data.currrent_password == pwd_data.new_password:
        raise HTTPException(
            status_code= status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from the current password"
        )
    
    current_user.hashed_password = hash_password(pwd_data.new_password)
    db.commit()
    
    return {
        "message": "Password updated successfully."
    }