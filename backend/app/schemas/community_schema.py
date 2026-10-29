from pydantic import BaseModel, Field


class CommunitySchema(BaseModel):
    id: str
    name: str
    description: str
    url: str


class CommunityMembershipSchema(BaseModel):
    community: CommunitySchema
    is_admin: bool
    is_approved: bool
