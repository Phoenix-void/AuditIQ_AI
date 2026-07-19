from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.analytics import FunnelEvent, track_event
from app.audit_trail import AuditAction, log_audit_event
from app.config import settings
from app.auth.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_password_hash,
    verify_password,
)
from app.db.base import SessionLocal
from app.email_verification import (
    consume_verification_token,
    generate_verification_token,
    validate_verification_token,
)
from app.event_bus import emit_user_registered
from app.models.user import User
from app.password_reset import consume_reset_token, generate_reset_token, validate_reset_token
from app.schemas import (
    ForgotPasswordRequest,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
    VerifyEmailRequest,
)

router = APIRouter(prefix="/auth", tags=["auth"])
bearer_scheme = HTTPBearer(auto_error=False)


def _issue_tokens(user: User) -> TokenResponse:
    """Issue both access and refresh tokens for a user."""
    access = create_access_token(str(user.id))
    refresh = create_refresh_token(str(user.id))
    return TokenResponse(
        access_token=access,
        token_type="bearer",
        user_id=str(user.id),
        refresh_token=refresh,
    )


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest) -> TokenResponse:
    with SessionLocal() as session:
        user = session.query(User).filter(User.email == payload.email).first()
        if not user or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        log_audit_event(
            action=AuditAction.USER_LOGIN,
            user_id=str(user.id),
            resource="auth/login",
        )
        return _issue_tokens(user)


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest) -> TokenResponse:
    with SessionLocal() as session:
        existing = session.query(User).filter(User.email == payload.email).first()
        if existing is not None:
            raise HTTPException(status_code=409, detail="User already exists")
        user = User(
            email=payload.email,
            hashed_password=get_password_hash(payload.password),
            full_name=payload.full_name or payload.email,
        )
        session.add(user)
        session.commit()
        session.refresh(user)

        # Audit + event emission
        log_audit_event(
            action=AuditAction.USER_REGISTERED,
            user_id=str(user.id),
            resource="auth/register",
        )
        emit_user_registered(str(user.id), user.email)
        track_event(event=FunnelEvent.REGISTRATION_COMPLETED, user_id=str(user.id))

        return _issue_tokens(user)


@router.post("/refresh", response_model=TokenResponse)
def refresh(payload: RefreshRequest) -> TokenResponse:
    """Exchange a valid refresh token for a new access token."""
    try:
        claims = decode_token(payload.refresh_token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    if claims.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Not a refresh token")

    user_id = claims.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token subject")

    with SessionLocal() as session:
        user = session.get(User, user_id)
        if user is None or not user.is_active:
            raise HTTPException(status_code=401, detail="User not found or inactive")
        return _issue_tokens(user)


@router.post("/forgot-password", status_code=status.HTTP_202_ACCEPTED)
def forgot_password(payload: ForgotPasswordRequest) -> dict[str, str]:
    """Request a password reset token. Always returns 202 to avoid user enumeration."""
    with SessionLocal() as session:
        user = session.query(User).filter(User.email == payload.email).first()
        if user is not None:
            token = generate_reset_token(str(user.id))
            # In production, send email with reset link containing token
            log_audit_event(
                action=AuditAction.PASSWORD_RESET_REQUESTED,
                user_id=str(user.id),
                resource="auth/forgot-password",
            )
            # Return token in dev mode for testing; in prod this goes via email
            if settings.app_env != "production":
                return {"message": "Password reset requested", "reset_token": token}
    return {"message": "If the account exists, a reset link has been sent."}


@router.post("/reset-password", status_code=status.HTTP_200_OK)
def reset_password(payload: ResetPasswordRequest) -> dict[str, str]:
    """Reset password using a single-use reset token."""
    user_id = validate_reset_token(payload.token)
    if user_id is None:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")

    with SessionLocal() as session:
        user = session.get(User, user_id)
        if user is None:
            raise HTTPException(status_code=400, detail="Invalid or expired reset token")
        user.hashed_password = get_password_hash(payload.new_password)
        session.commit()
        log_audit_event(
            action=AuditAction.PASSWORD_RESET_COMPLETED,
            user_id=str(user.id),
            resource="auth/reset-password",
        )

    # Consume the single-use token
    consume_reset_token(payload.token)
    return {"message": "Password has been reset successfully."}


@router.post("/verify-email/send", status_code=status.HTTP_202_ACCEPTED)
def send_verification_email(payload: ForgotPasswordRequest) -> dict[str, str]:
    """Send an email verification token. Always 202 to avoid enumeration."""
    with SessionLocal() as session:
        user = session.query(User).filter(User.email == payload.email).first()
        if user is not None and not user.email_verified:
            token = generate_verification_token(str(user.id))
            log_audit_event(
                action=AuditAction.USER_REGISTERED,
                user_id=str(user.id),
                resource="auth/verify-email/send",
            )
            if settings.app_env != "production":
                return {"message": "Verification email sent", "verification_token": token}
    return {"message": "If the account exists, a verification link has been sent."}


@router.post("/verify-email/confirm", status_code=status.HTTP_200_OK)
def confirm_verification(payload: VerifyEmailRequest) -> dict[str, str]:
    """Confirm email verification using a single-use verification token."""
    user_id = validate_verification_token(payload.token)
    if user_id is None:
        raise HTTPException(status_code=400, detail="Invalid or expired verification token")

    with SessionLocal() as session:
        user = session.get(User, user_id)
        if user is None:
            raise HTTPException(status_code=400, detail="Invalid or expired verification token")
        user.email_verified = True
        session.commit()
        log_audit_event(
            action=AuditAction.USER_REGISTERED,
            user_id=str(user.id),
            resource="auth/verify-email/confirm",
        )

    consume_verification_token(payload.token)
    return {"message": "Email verified successfully."}




