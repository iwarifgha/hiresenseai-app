from sqlalchemy.orm import Session
from sqlalchemy import func

from app.modules.job.schema import Job
from app.modules.candidate.schema import Candidate
from app.modules.application.schema import Application


def get_dashboard_data(db: Session, user_id):

    # 1. Job statistics
    total_jobs = (
        db.query(func.count(Job.id)).filter(Job.created_by == user_id).scalar()
    ) or 0

    open_jobs = (
        db.query(func.count(Job.id))
        .filter(
            Job.created_by == user_id,
            Job.status == "open",
        )
        .scalar()
    ) or 0

    closed_jobs = (
        db.query(func.count(Job.id))
        .filter(
            Job.created_by == user_id,
            Job.status == "closed",
        )
        .scalar()
    ) or 0

    # 2. Candidate statistics
    total_candidates = (
        db.query(func.count(Candidate.id))
        .filter(Candidate.created_by == user_id)
        .scalar()
    ) or 0

    # 3. Application statistics
    application_query = (
        db.query(Application)
        .join(Job, Application.job_id == Job.id)
        .filter(Job.created_by == user_id)
    )

    total_applications = application_query.count()

    def count_status(status):
        return application_query.filter(Application.review_status == status).count()

    pending = count_status("pending")
    reviewing = count_status("reviewing")
    shortlisted = count_status("shortlisted")
    rejected = count_status("rejected")
    hired = count_status("hired")

    # 4. Average AI match score
    average_score = (
        db.query(func.avg(Application.match_score))
        .join(Job, Application.job_id == Job.id)
        .filter(Job.created_by == user_id)
        .scalar()
    )

    average_score = round(float(average_score or 0), 2)

    # 5. Recent applications
    recent_records = (
        db.query(
            Application,
            Job.title,
            Candidate.id,
            Candidate.full_name,
            Candidate.email,
        )
        .join(Job, Application.job_id == Job.id)
        .join(Candidate, Application.candidate_id == Candidate.id)
        .filter(
            Job.created_by == user_id,
            Candidate.created_by == user_id,
        )
        .order_by(Application.created_at.desc())
        .limit(10)
        .all()
    )

    recent_applications = []

    for (
        application,
        job_title,
        candidate_id,
        candidate_name,
        candidate_email,
    ) in recent_records:

        recent_applications.append(
            {
                "id": application.id,
                "job_id": application.job_id,
                "job_title": job_title,
                "candidate_id": candidate_id,
                "candidate_name": candidate_name,
                "candidate_email": candidate_email,
                "match_score": application.match_score,
                "review_status": application.review_status,
                "created_at": application.created_at,
            }
        )

    return {
        "stats": {
            "total_jobs": total_jobs,
            "open_jobs": open_jobs,
            "closed_jobs": closed_jobs,
            "total_candidates": total_candidates,
            "total_applications": total_applications,
            "pending_applications": pending,
            "reviewing_applications": reviewing,
            "shortlisted_applications": shortlisted,
            "rejected_applications": rejected,
            "hired_applications": hired,
            "average_match_score": average_score,
        },
        "recent_applications": recent_applications,
    }
