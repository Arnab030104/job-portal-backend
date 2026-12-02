import logging
from fastapi import FastAPI, Depends, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import get_db, engine, Base
from app.routers import auth, jobs, applications, admin, users
from app.models import user, job, application

logger = logging.getLogger("job_portal")


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Job Portal API",
    description="Production-style REST API for a Job Recruitment Platform built with FastAPI & PostgreSQL",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"], 
)

@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    logger.error(f"Database error on {request.url.path}: {exc}")
    return JSONResponse(
        status_code= status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"details": "A databse error occured. Please try again later."},
    )
    
@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.eroor(f"unhandled error on {request.url.path}: {exc}")
    return JSONResponse(
        status_code= status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"details": "internal server error"},
    )
    

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(jobs.router)
app.include_router(applications.router)
app.include_router(admin.router)

@app.get("/")
def home():
    return {"message":"Wellcome to Job Portal API"}

@app.get("/health")
def health_check(db : Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status":"healthy","database":"Connected"}