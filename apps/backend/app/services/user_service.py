from sqlalchemy.orm import Session

from app.repositories.user_repository import UserRepository
from app.models.user import User


class UserService:
    def __init__(self, session: Session) -> None:
        self.repository = UserRepository(session)

    def register_user(self, email: str, full_name: str | None = None) -> User:
        existing = self.repository.get_by_email(email)
        if existing is not None:
            raise ValueError("User already exists")
        return self.repository.create(email=email, full_name=full_name)
