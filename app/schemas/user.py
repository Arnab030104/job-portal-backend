from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from app.models.user import UserRole

class UserCreate(BaseModel):
    full_name: str = Field(...,min_length=2,max_length=30,examples=["Arnab Kumar Roy Karjee"])
    email: EmailStr = Field(...,examples=["arnab@example.com"])
    password: str = Field(...,min_length=8,max_length=64,examples=["StrongPass123"])
    role : UserRole = Field(default=UserRole.APPLICANT)
    
    
    
class UserResponse(BaseModel):
    id : int
    full_name : str
    email : EmailStr
    role : UserRole
    is_active : bool
    created_at : datetime
    
    model_config = ConfigDict(from_attributes=True)
    
    
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    
    
class UserUpdate(BaseModel):
    full_name: str = Field(...,min_length=2,max_length=30, examples=["Arnab Kumar Roy Karjee"])
    
    
class PasswordChange(BaseModel):
    currrent_password: str = Field(...,min_length=8,max_length=64)
    new_password: str = Field(...,min_length=8,max_length=64)