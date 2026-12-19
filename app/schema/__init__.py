"""Compatibility exports for ORM models now owned by feature modules."""

from app.modules.auth.schema import User
from app.modules.application.schema import Application
from app.modules.candidate.schema import Candidate
from app.modules.job.schema import Job
from app.modules.resume.schema import Resume

__all__ = ["User", "Application", "Candidate", "Job", "Resume"]
