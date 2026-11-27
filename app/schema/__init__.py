from app.schema.user import User
from app.schema.job import Job
from app.schema.candidate import Candidate
from app.schema.resume import Resume
from app.schema.application import Application

#SQLAlchemy needs to know about our models before it can create their tables. so we init.