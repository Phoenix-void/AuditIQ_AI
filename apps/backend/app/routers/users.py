from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session

from app.db.base import SessionLocal
from app.schemas import UserCreateRequest, UserResponse
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


def get_session() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("", response_model=UserResponse)
def create_user(payload: UserCreateRequest) -> UserResponse:
    with SessionLocal() as session:
        service = UserService(session)
        try:
            user = service.register_user(email=payload.email, full_name=payload.full_name)
        except ValueError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        return UserResponse(id=user.id, email=user.email, full_name=user.full_name, is_active=user.is_active)
