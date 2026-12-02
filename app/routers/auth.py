from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.user import UserCreate, UserResponse, Token
from app.core.security import hash_password, verify_password, create_access_token
from app.dependencies.auth import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model= UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user_data : UserCreate, db : Session = Depends(get_db)):
    
    if user_data.role == UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin account cannot be created via public registration."
        )
    
    existing_user = db.query(User).filter(User.email == user_data.email.lower()).first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email already exists."
        )
        
    new_user = User(
        full_name = user_data.full_name.strip(),
        email = user_data.email.lower(),
        hashed_password = hash_password(user_data.password),
        role = user_data.role   
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return new_user


@router.post("/login", response_model=Token)
def login_user(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    
    user = db.query(User).filter(User.email == form_data.username.lower()).first()
               
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive."
        )
    
    access_token = create_access_token(data = {"sub": str(user.id), "role": user.role.value})

    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model= UserResponse)
def get_my_profile(current_user : User = Depends(get_current_user)):
    return current_user