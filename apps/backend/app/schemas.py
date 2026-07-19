from typing import Any

from pydantic import BaseModel, EmailStr, Field


class HealthResponse(BaseModel):
    status: str


class UserCreateRequest(BaseModel):
    email: EmailStr
    full_name: str | None = None


class UserResponse(BaseModel):
    id: str
    email: EmailStr
    full_name: str | None = None
    is_active: bool


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=255)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)


class VerifyEmailRequest(BaseModel):
    token: str


class OnboardingRequest(BaseModel):
    industry: str | None = Field(default=None, max_length=255)
    business_type: str | None = Field(default=None, max_length=255)
    employee_count: int | None = None
    revenue_range: str | None = Field(default=None, max_length=255)
    country: str | None = Field(default=None, max_length=255)
    website_url: str | None = Field(default=None, max_length=255)
    description: str | None = None
    pain_points: list[str] | None = None
    profile_preferences: dict[str, Any] | None = None


class OnboardingResponse(BaseModel):
    user_id: str
    business_id: str
    message: str = "Onboarding completed"




class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str | None = None
    refresh_token: str | None = None


class FunnelEventRequest(BaseModel):
    event: str
    step: str | None = None
    metadata: dict[str, Any] | None = None


class DashboardSummaryResponse(BaseModel):
    completed_audits: int
    draft_audits: int
    total_audits: int
    estimated_savings: int
    plan_status: str
    audit_quota: int
    audits_used: int


class AuditListItem(BaseModel):
    id: str
    business_id: str
    status: str
    created_at: str
    updated_at: str
    report_id: str | None = None


class AuditListResponse(BaseModel):
    items: list[AuditListItem]
    total: int
    page: int
    page_size: int
    total_pages: int


class AuditCreateRequest(BaseModel):
    business_objective: str = Field(min_length=10, max_length=2000)
    primary_bottleneck: str = Field(min_length=5, max_length=1000)
    industry: str | None = Field(default=None, max_length=255)
    tools_used: list[str] | None = None
    status: str = Field(default="draft", max_length=50)


class AuditResponse(BaseModel):
    id: str
    business_id: str
    status: str
    created_at: str
    updated_at: str


class ReportResponse(BaseModel):
    id: str
    audit_id: str
    version: int
    ai_readiness_score: float | None = None
    executive_summary: dict | None = None
    recommendations: dict | None = None
    roi: dict | None = None
    roadmap: dict | None = None
    hitl_approved: bool = False
    created_at: str
    updated_at: str


class WorkspaceCreateRequest(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    role: str | None = None


class WorkspaceResponse(BaseModel):
    id: str
    name: str
    owner_id: str


class WorkspaceMemberResponse(BaseModel):
    id: str
    workspace_id: str
    user_id: str
    role: str

