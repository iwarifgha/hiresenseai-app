from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.shared_util.functions import get_current_user

from app.modules.auth.schema import User

from app.modules.dashboard.model import DashboardResponse
from app.modules.dashboard.service import get_dashboard_data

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
