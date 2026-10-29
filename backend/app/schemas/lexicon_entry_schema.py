from datetime import datetime
from typing import Optional

from pydantic import BaseModel, field_validator

from app.schemas.word_schema import WordSchema
from app.schemas.user_schema import UserSchema


class LexiconEntrySchema(BaseModel):
    id: str
    video_filename: str
    mime_type: str
    gloss: str | None
    created_at: datetime
    author: UserSchema | None
    words: list[WordSchema]
    editable: bool = False
    approvable: bool = False
    lexicons: Optional[list["EntryToLexiconSchema"]] = None


class NewLexiconEntrySchema(BaseModel):
    words: list[str]
    lexicon_ids: list[str]

    @classmethod
    @field_validator("words", mode="before")
    def strip_and_lowercase(cls, raw: list[str]):
        return [word.strip().lower() for word in raw]


from app.schemas.lexicon_schema import EntryToLexiconSchema

LexiconEntrySchema.model_rebuild()
