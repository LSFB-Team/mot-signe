from datetime import datetime
from typing import Optional, Literal

from pydantic import BaseModel, EmailStr


class IssueSchema(BaseModel):
    id: str
    email: Optional[EmailStr]
    type: Literal['question', 'bug', 'missing_feature', 'accessibility_problem', 'other']
    frequency: Optional[Literal['once', 'sometimes', 'often']]
    comment: str
    created_at: datetime
    completed: bool


class NewIssueSchema(BaseModel):
    email: Optional[EmailStr]
    type: Literal['question', 'bug', 'missing_feature', 'accessibility_problem', 'other']
    frequency: Optional[Literal['once', 'sometimes', 'often']]
    comment: str
