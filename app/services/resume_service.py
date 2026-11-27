from pathlib import Path
from uuid import UUID, uuid4

from fastapi import (
    HTTPException,
    UploadFile,
)
from sqlalchemy.orm import Session

from app.models.database import User
from app.models.database import Candidate
from app.models.database import Resume

# from app.schemas.resume import ResumeResponse
from app.services.document_service import extract_text
from app.services.ai_service import extract_candidate_information
from app.services.image_storage_service import generate_resume_access_url, upload_resume, delete_resume

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

ALLOWED_EXTENSIONS = {".pdf", ".docx"}


def upload_candidate_resume(
    candidate_id: UUID,
    file: UploadFile,
    db: Session,
    current_user: User,
):
    # 1. Confirm the candidate belongs to this recruiter.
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

    # 2. Validate the file extension.
    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported.",
        )

    # 3. Read no more than 5 MB plus one byte.
    file_bytes = file.file.read(MAX_FILE_SIZE + 1)

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty.",
        )

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size cannot exceed 5 MB.",
        )

    # 4. Check the file signature, not just its extension.
    if extension == ".pdf" and not file_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid PDF.",
        )

    if extension == ".docx" and not file_bytes.startswith(b"PK"):
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is not a valid DOCX document.",
        )

    # 5. Extract text from the document.
    try:
        extracted_text = extract_text(
            filename=file.filename or "",
            file_bytes=file_bytes,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    # 6. Upload the original file to Cloudinary.
    public_id = uuid4().hex

    try:
        cloudinary_result = upload_resume(
            file_bytes=file_bytes,
            public_id=public_id,
        )
    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to upload the CV to cloud storage.",
        )
    

    # 7. Save the resume metadata and extracted text.
    resume = Resume(
        candidate_id=candidate.id,
        file_url=cloudinary_result["secure_url"],
        cloudinary_public_id=cloudinary_result["public_id"],
        extracted_text=extracted_text,
        original_filename=Path(file.filename or "resume").name,
        extraction_status="completed",
        ai_extraction_status="pending",
    )

    try:
        db.add(resume)
        db.commit()
        db.refresh(resume)

        # silently tell gemini to extract and summarise cv
        resume = summarize_cv_with_ai(resume=resume, candidate=candidate, db=db)

    except Exception:
        db.rollback()

        # Avoid leaving an uploaded file without a database record.
        try:
            delete_resume(cloudinary_result["public_id"])
        except Exception:
            pass

        raise HTTPException(
            status_code=500,
            detail="Unable to save the resume record.",
        )

    return resume

def get_resume_access_url(resume_id: UUID, db: Session, current_user: User):
    resume = (
        db.query(Resume)
        .join(Candidate, Resume.candidate_id == Candidate.id)
        .filter(
            Resume.id == resume_id,
            Candidate.created_by == current_user.id,
        )
        .first()
    )

    if not resume:
        raise HTTPException(
            status_code=404,
            detail="Resume not found.",
        )

    if not resume.original_filename:
        raise HTTPException(
            status_code=400,
            detail="Original filename is unavailable for this resume.",
        )

    file_format = Path(resume.original_filename).suffix.lower().lstrip(".")

    if file_format not in {"pdf", "docx"}:
        raise HTTPException(
            status_code=400,
            detail="Unsupported resume format.",
        )

    try:
        access_url = generate_resume_access_url(
            public_id=resume.cloudinary_public_id,
            file_format=file_format,
        )
    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Unable to generate a secure CV access link.",
        )

    return {
        "url": access_url,
        "expires_in": 300,
    }


def summarize_cv_with_ai(resume: Resume, candidate: Candidate, db: Session) -> Resume:

    # 8. Ask Gemini to extract candidate information.
    try:
        extracted_data = extract_candidate_information(resume.extracted_text)

    except Exception:
        # Keep the uploaded CV even if the AI service fails.
        resume.ai_extraction_status = "failed"
        db.commit()
        db.refresh(resume)
        return resume

    # 9. Update only candidate fields that are currently empty.
    # Recruiter-entered information takes priority.

    if not candidate.email and extracted_data.email:
        candidate.email = extracted_data.email

    if not candidate.phone and extracted_data.phone:
        candidate.phone = extracted_data.phone

    if not candidate.summary and extracted_data.professional_summary:
        candidate.summary = extracted_data.professional_summary

    if candidate.years_of_experience is None:
        candidate.years_of_experience = extracted_data.years_of_experience

    if not candidate.skills and extracted_data.skills:
        candidate.skills = extracted_data.skills

    if not candidate.education and extracted_data.education:
        candidate.education = [
            item.model_dump(exclude_none=True) for item in extracted_data.education
        ]

    if not candidate.certifications and extracted_data.certifications:
        candidate.certifications = [
            item.model_dump(exclude_none=True) for item in extracted_data.certifications
        ]

    # 10. Mark AI extraction as successful.
    resume.ai_extraction_status = "completed"

    db.commit()
    db.refresh(resume)
    return resume
