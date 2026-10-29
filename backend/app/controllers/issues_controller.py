from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse

from app.services.authentication_service import (
    get_current_user,
)
from app.services.issues_service import validate_issue
from app.schemas import NewIssueSchema, UserSchema

router = APIRouter(prefix="/issues", tags=["Feedback"])


@router.post("/{issue_id}/validate")
async def validate_issue_form(
    issue_id: str,
    current_user: Annotated[UserSchema, Depends(get_current_user)],
):
    if not await is_admin(current_user.id):
        return HTTPException(403, "You are not admin.")
    await validate_issue(issue_id)
    return RedirectResponse("/issues/consultation", status_code=303)
