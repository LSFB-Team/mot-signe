from uuid import uuid4
from typing import Annotated, Optional
from pydantic import BaseModel, Field, EmailStr, field_validator

NAME_REGEX = r"^[A-Za-zÀ-ÖØ-öø-ÿ'’ \-]+$"


class UserSchema(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex, max_length=36)
    username: str = Field(min_length=3, max_length=50)
    email: Annotated[str, EmailStr] = Field(max_length=2048)
    firstname: Optional[str] = Field(
        default=None, min_length=3, max_length=50, pattern=NAME_REGEX
    )
    lastname: Optional[str] = Field(
        default=None, min_length=3, max_length=50, pattern=NAME_REGEX
    )
    lexicons: Optional[list["LexiconMembershipSchema"]] = Field(default=None)
    email_verified: bool


class PublicUserSchema(BaseModel):
    """What other users may see about a user (no email, no memberships)."""

    id: str
    username: str
    firstname: Optional[str] = None
    lastname: Optional[str] = None


class UserInDBSchema(UserSchema):
    hashed_password: str


class NewUserSchema(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: Annotated[str, EmailStr] = Field(max_length=2048)
    firstname: str | None = Field(
        default=None, min_length=3, max_length=50, pattern=NAME_REGEX
    )
    lastname: str | None = Field(
        default=None, min_length=3, max_length=50, pattern=NAME_REGEX
    )
    password: str = Field(min_length=3)

    @field_validator("username", "email", mode="before")
    @classmethod
    def strip_and_lower(cls, raw: str):
        return raw.strip().lower()

    @field_validator("firstname", "lastname", "password", mode="before")
    @classmethod
    def strip(cls, raw: str):
        if raw is None or raw == "":
            return None
        return raw.strip()


class UpdateUserSchema(BaseModel):
    firstname: Optional[str] = Field(min_length=3, max_length=50, pattern=NAME_REGEX)
    lastname: Optional[str] = Field(min_length=3, max_length=50, pattern=NAME_REGEX)

    @field_validator("firstname", "lastname", mode="before")
    @classmethod
    def strip(cls, raw: str):
        if raw is None or raw == "":
            return None
        return raw.strip()


class UpdatePasswordSchema(BaseModel):
    old_password: str = Field(min_length=3)
    new_password: str = Field(min_length=3)

    @field_validator("old_password", "new_password", mode="before")
    @classmethod
    def strip(cls, raw: str):
        return raw.strip()


from app.schemas.lexicon_schema import LexiconMembershipSchema
UserSchema.model_rebuild()
