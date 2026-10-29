from typing import Optional
from pydantic import BaseModel, Field


class LexiconSchema(BaseModel):
    id: str
    name: str = Field(min_length=3, max_length=50)
    description: Optional[str] = None
    source_url: Optional[str] = None
    invitation_code: str = None
    is_public: bool

    class Config:
        from_attributes: bool = True


class NewLexiconSchema(BaseModel):
    name: str = Field(min_length=3, max_length=50)
    description: Optional[str] = None
    source_url: Optional[str] = None

    class Config:
        from_attributes: bool = True


class LexiconMembershipSchema(BaseModel):
    is_admin: bool
    is_approved: bool
    lexicon: Optional[LexiconSchema] = None
    member: Optional["UserSchema"] = None
    nb_members: Optional[int] = None
    nb_pending_members: Optional[int] = None
    nb_entries: Optional[int] = None
    nb_pending_entries: Optional[int] = None


class SimpleLexiconMembershipSchema(BaseModel):
    is_admin: bool
    is_approved: bool
    member: Optional["UserSchema"] = None


class EntryToLexiconSchema(BaseModel):
    approved: bool
    rejected_by_admin: bool
    lexicon: Optional[LexiconSchema] = None


from app.schemas.user_schema import UserSchema

LexiconMembershipSchema.model_rebuild()
SimpleLexiconMembershipSchema.model_rebuild()
