import os

from fastapi import FastAPI
from app.database import Base, engine
from sqlalchemy import text
from fastapi.middleware.cors import CORSMiddleware

# from app.models import database
from app.routes.candidate_routes import router as candidate_router
from app.routes.job_routes import router as job_router
from app.routes.auth_routes import router as auth_router
from app.routes.resume_routes import router as resume_router
from app.routes.application_routes import router as application_router
from app.routes.dashboard_routes import router as dashboard_router

# def create_tables():
#     Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="HireSense AI",
    description="AI-powered recruitment assistant",
    version="1.0.0",
    # on_startup=[create_tables]
    # lifespan=lifespan
)


frontend_url = os.getenv("FRONTEND_URL")

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

if frontend_url:
    allowed_origins.append(frontend_url)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

 
app.include_router(candidate_router)
app.include_router(job_router)
app.include_router(auth_router)
app.include_router(resume_router)
app.include_router(application_router)
app.include_router(dashboard_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to HireSense AI"
    }


@app.get("/health")
def health_check():
    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT current_database()")
            )

            database_name = result.scalar()

        return {
            "status": "healthy",
            "database": database_name
        }

    except Exception:
         return {
        "status": "unhealthy",
        "database": "unavailable"
    }