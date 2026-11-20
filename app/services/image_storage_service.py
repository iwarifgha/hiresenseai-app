
import cloudinary
import cloudinary.uploader

from app.database import settings


def configure_cloudinary():
    """Configure the Cloudinary SDK using environment variables."""

    if not all([
        settings.cloudinary_cloud_name,
        settings.cloudinary_api_key,
        settings.cloudinary_api_secret,
    ]):
        raise RuntimeError("Cloudinary credentials are not configured.")

    cloudinary.config(
        cloud_name=settings.cloudinary_cloud_name,
        api_key=settings.cloudinary_api_key,
        api_secret=settings.cloudinary_api_secret,
        secure=True,
    )


def upload_resume(file_bytes: bytes, public_id: str) -> dict:
    """Upload a CV as an authenticated Cloudinary raw asset."""

    configure_cloudinary()

    result = cloudinary.uploader.upload(
        file_bytes,
        resource_type="raw",
        type="authenticated",
        access_mode="authenticated",
        folder="hiresense/resumes",
        public_id=public_id,
        overwrite=False,
        unique_filename=False,
    )

    return {
        "public_id": result["public_id"],
        "secure_url": result["secure_url"],
        "asset_id": result.get("asset_id"),
    }


def delete_resume(public_id: str):
    """Delete a previously uploaded CV."""

    configure_cloudinary()

    return cloudinary.uploader.destroy(
        public_id,
        resource_type="raw",
        type="authenticated",
    )
