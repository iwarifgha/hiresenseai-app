from app.models.database.user_model import User
from app.models.database.job_model import Job
from app.models.database.candidate_model import Candidate
from app.models.database.resume_model import Resume
from app.models.database.application_model import Application

#SQLAlchemy needs to know about our models before it can create their tables. so we init.