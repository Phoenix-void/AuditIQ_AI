"""Workspace collaboration endpoints: create, invite, accept, and list members."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.auth.security import get_user_id_from_token
from app.db.base import SessionLocal
from app.models.user import User
from app.models.workspace import Workspace, WorkspaceMember
from app.schemas import WorkspaceCreateRequest, WorkspaceResponse, WorkspaceMemberResponse

router = APIRouter(prefix="/workspaces", tags=["workspaces"])
bearer_scheme = HTTPBearer(auto_error=False)


def get_db() -> Session:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: Session = Depends(get_db),
) -> User:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    user_id = get_user_id_from_token(credentials.credentials)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = session.get(User, user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")
    return user


def _require_owner(workspace: Workspace, user: User) -> None:
    if workspace.owner_id != user.id:
        raise HTTPException(status_code=403, detail="Only the workspace owner can perform this action")


@router.post("", response_model=WorkspaceResponse, status_code=status.HTTP_201_CREATED)
def create_workspace(
    payload: WorkspaceCreateRequest,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> WorkspaceResponse:
    workspace = Workspace(name=payload.name, owner_id=user.id)
    session.add(workspace)
    session.flush()
    member = WorkspaceMember(workspace_id=workspace.id, user_id=user.id, role="owner")
    session.add(member)
    session.commit()
    session.refresh(workspace)
    return WorkspaceResponse(id=str(workspace.id), name=workspace.name, owner_id=str(workspace.owner_id))


@router.get("", response_model=list[WorkspaceResponse])
def list_workspaces(user: User = Depends(get_current_user), session: Session = Depends(get_db)) -> list[WorkspaceResponse]:
    memberships = session.query(WorkspaceMember).filter(WorkspaceMember.user_id == user.id).all()
    result: list[WorkspaceResponse] = []
    for m in memberships:
        ws = session.get(Workspace, m.workspace_id)
        if ws:
            result.append(WorkspaceResponse(id=str(ws.id), name=ws.name, owner_id=str(ws.owner_id)))
    return result


@router.get("/{workspace_id}/members", response_model=list[WorkspaceMemberResponse])
def list_members(
    workspace_id: str, user: User = Depends(get_current_user), session: Session = Depends(get_db)
) -> list[WorkspaceMemberResponse]:
    workspace = session.get(Workspace, workspace_id)
    if workspace is None:
        raise HTTPException(status_code=404, detail="Workspace not found")
    _require_owner(workspace, user)
    members = session.query(WorkspaceMember).filter(WorkspaceMember.workspace_id == workspace_id).all()
    return [
        WorkspaceMemberResponse(id=str(m.id), workspace_id=str(m.workspace_id), user_id=str(m.user_id), role=m.role)
        for m in members
    ]


@router.post("/{workspace_id}/invite", response_model=WorkspaceMemberResponse, status_code=status.HTTP_201_CREATED)
def invite_member(
    workspace_id: str,
    payload: WorkspaceCreateRequest,
    user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
) -> WorkspaceMemberResponse:
    """Invite a user by email to the workspace with a given role."""
    workspace = session.get(Workspace, workspace_id)
    if workspace is None:
        raise HTTPException(status_code=404, detail="Workspace not found")
    _require_owner(workspace, user)

    invitee = session.query(User).filter(User.email == payload.email).first()
    if invitee is None:
        raise HTTPException(status_code=404, detail="Invited user not found")

    existing = (
        session.query(WorkspaceMember)
        .filter(WorkspaceMember.workspace_id == workspace_id, WorkspaceMember.user_id == invitee.id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="User is already a member")

    member = WorkspaceMember(workspace_id=workspace_id, user_id=invitee.id, role=payload.role or "member")
    session.add(member)
    session.commit()
    session.refresh(member)
    return WorkspaceMemberResponse(
        id=str(member.id), workspace_id=str(member.workspace_id), user_id=str(member.user_id), role=member.role
    )


@router.delete("/{workspace_id}/members/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_member(
    workspace_id: str, member_id: str, user: User = Depends(get_current_user), session: Session = Depends(get_db)
) -> Response:
    workspace = session.get(Workspace, workspace_id)
    if workspace is None:
        raise HTTPException(status_code=404, detail="Workspace not found")
    _require_owner(workspace, user)
    member = session.get(WorkspaceMember, member_id)
    if member is None or member.workspace_id != workspace_id:
        raise HTTPException(status_code=404, detail="Member not found")
    session.delete(member)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
