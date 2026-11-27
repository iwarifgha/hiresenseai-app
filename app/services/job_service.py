from sqlalchemy.orm import Session
from sqlalchemy import desc
from fastapi import HTTPException

from uuid import UUID

from app.models.database import Job
from app.models.database import User
from app.services import ai_service
from app.services.resume_service import summarize_cv_with_ai

from app.models.api.job_model import JobCreateRequest, JobUpdateRequest
from app.models.database.application_model import Application
from app.models.database.candidate_model import Candidate
from app.models.database.resume_model import Resume


def create_job(
    db: Session,
    job_data: JobCreateRequest,
    user_id: UUID,
):

    # Verify that the user exists
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # Create job object
    job = Job(**job_data.model_dump(), created_by=user_id)
    db.add(job)
    db.commit()
    db.refresh(job)

    return job


def get_all_jobs(
    db: Session,
    user_id: UUID,
    skip: int = 0,
    limit: int = 20,
):
    limit = max(1, min(limit, 100))
    skip = max(0, skip)

    return (
        db.query(Job)
        .filter(Job.created_by == user_id)
        .order_by(Job.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_job_by_id(
    db: Session,
    job_id: UUID,
    user_id: UUID,
):
    job = (
        db.query(Job)
        .filter(
            Job.id == job_id,
            Job.created_by == user_id,
        )
        .first()
    )

    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    return job


def update_job(
    db: Session,
    job_id: UUID,
    job_data: JobUpdateRequest,
    user_id: UUID,
):
    job = get_job_by_id(db, job_id, user_id)

    updates = job_data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(job, field, value)

    db.commit()
    db.refresh(job)

    return job


def close_job(
    db: Session,
    job_id: UUID,
    user_id: UUID,
):
    job = get_job_by_id(db, job_id, user_id)

    job.status = "closed"

    db.commit()
    db.refresh(job)

    return job


def match_candidate_to_job(
    job_id: UUID,
    candidate_id: UUID,
    db: Session,
    current_user: User,
):
    # 1. Confirm that the recruiter owns the job.
    job = (
        db.query(Job)
        .filter(
            Job.id == job_id,
            Job.created_by == current_user.id,
        )
        .first()
    )

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found.",
        )

    # 2. Confirm that the recruiter owns the candidate.
    candidate = (
        db.query(Candidate)
        .filter(
            Candidate.id == candidate_id,
            Candidate.created_by == current_user.id,
        )
        .first()
    )

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found.",
        )

    # 3. Retrieve the candidate's latest resume.
    latest_resume = (
        db.query(Resume)
        .filter(Resume.candidate_id == candidate.id)
        .order_by(Resume.uploaded_at.desc())
        .first()
    )

    if not latest_resume:
        raise HTTPException(
            status_code=400,
            detail="Upload a CV before matching this candidate.",
        )

    # Extract the CV now when a previous upload left extraction pending or failed.
    if latest_resume.ai_extraction_status != "completed":
        latest_resume = summarize_cv_with_ai(
            resume=latest_resume,
            candidate=candidate,
            db=db,
        )
        db.refresh(candidate)

    # 4. Prepare candidate information.
    candidate_data = {
        "skills": candidate.skills or [],
        "years_of_experience": candidate.years_of_experience,
        "education": candidate.education or [],
        "certifications": candidate.certifications or [],
        "professional_summary": candidate.summary,
        "cv_text": (latest_resume.extracted_text or "")[:20000],
    }

    # 5. Prepare job information.
    job_data = {
        "title": job.title,
        "description": job.description,
        "requirements": job.requirements or {},
    }

    # 6. Ask Gemini to perform the matching.
    try:
        result = ai_service.match_candidate_to_job(
            candidate_data=candidate_data,
            job_data=job_data,
        )

    except HTTPException:
        raise

    except Exception as error:
        status_code = getattr(error, "status_code", None)
        if not isinstance(status_code, int) or not 400 <= status_code <= 599:
            status_code = 500

        detail = getattr(error, "message", None) or str(error)
        raise HTTPException(
            status_code=status_code,
            detail=detail,
        )

    # 7. Find an existing application/match record.
    application = (
        db.query(Application)
        .filter(
            Application.candidate_id == candidate.id,
            Application.job_id == job.id,
        )
        .first()
    )

    # 8. Prepare the data to save.
    matching_result = {
        "match_score": result.match_score,
        "matching_skills": result.matching_skills,
        "missing_requirements": result.missing_requirements,
        "experience_analysis": result.experience_analysis,
        "education_analysis": result.education_analysis,
        "strengths": result.strengths,
        "concerns": result.concerns,
        "ai_analysis": result.ai_analysis,
    }

    if application:
        application.match_score = result.match_score
        application.matching_skills = result.matching_skills
        application.missing_requirements = result.missing_requirements
        application.ai_analysis = matching_result

    else:
        application = Application(
            candidate_id=candidate.id,
            job_id=job.id,
            match_score=result.match_score,
            matching_skills=result.matching_skills,
            missing_requirements=result.missing_requirements,
            ai_analysis=matching_result,
            review_status="pending",
        )
        db.add(application)

    # 9. Save the result.
    try:
        db.commit()
        db.refresh(application)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save the matching result.",
        )

    return application
