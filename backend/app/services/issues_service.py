from datetime import datetime
from uuid import uuid4

from fastapi import HTTPException, Depends

from app.database import get_session, Session
from app.schemas import IssueSchema, NewIssueSchema
from app.models import Issue


async def create_new_issue(
        issue_data: NewIssueSchema,
        session: Session = Depends(get_session),
):
    issue = Issue(
        id=str(uuid4()),
        email=issue_data.email,
        type=issue_data.type,
        frequency=str(issue_data.frequency),
        comment=issue_data.comment,
        created_at=datetime.now(),
        completed=False,
    )
    session.add(issue)
    session.commit()


async def get_all_issues(session: Session = Depends(get_session)) -> list[IssueSchema]:
    issues = session.query(Issue).all()
    return [
        IssueSchema(
            id=issue.id,
            email=issue.email,
            type=issue.type,
            frequency=issue.frequency,
            comment=issue.comment,
            created_at=issue.created_at,
            completed=issue.completed,
        )
        for issue in issues
    ]


async def validate_issue(
        issue_id: str,
        session: Session = Depends(get_session),
):
    issue = session.query(Issue).get(issue_id)
    if not issue:
        raise HTTPException(404, "Issue not found.")
    issue.completed = True
    session.commit()
