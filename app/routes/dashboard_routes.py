from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.util.functions import get_current_user

from  app.schema import User

from app.model.dashboard_response import DashboardResponse
from app.services.dashboard_service import get_dashboard_data


router = APIRouter(
    prefix="/api/v1/dashboard",
    tags=["Dashboard"],
)


@router.get(
    "/",
    response_model=DashboardResponse,
)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return get_dashboard_data(
        db=db,
        user_id=current_user.id,
    )