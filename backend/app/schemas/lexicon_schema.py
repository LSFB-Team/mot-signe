from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class LexiconSchema(BaseModel):
    id: str
    name: str = Field(min_length=3, max_length=50)
    description: Optional[str] = None
    source_url: Optional[str] = None
    # Only given to the administrators of the lexicon.
    invitation_code: Optional[str] = None
    is_public: bool

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def from_entity(cls, entity, with_invitation_code: bool) -> "LexiconSchema":
        """Builds the schema of a `Lexicon` entity, hiding its invitation code unless allowed."""
        schema = cls.model_validate(entity)
        if not with_invitation_code:
            schema.invitation_code = None
        return schema


class NewLexiconSchema(BaseModel):
    name: str = Field(min_length=3, max_length=50)
    description: Optional[str] = None
    source_url: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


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
    member: Optional["PublicUserSchema"] = None


class EntryToLexiconSchema(BaseModel):
    approved: bool
    rejected_by_admin: bool
    lexicon: Optional[LexiconSchema] = None


from app.schemas.user_schema import UserSchema, PublicUserSchema

LexiconMembershipSchema.model_rebuild()
SimpleLexiconMembershipSchema.model_rebuild()
