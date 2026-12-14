from datetime import datetime
from typing import Optional

from pydantic import BaseModel, field_validator

from app.schemas.word_schema import WordSchema
from app.schemas.user_schema import PublicUserSchema


class LexiconEntrySchema(BaseModel):
    id: str
    video_filename: str
    mime_type: str
    gloss: str | None
    created_at: datetime
    author: PublicUserSchema | None
    words: list[WordSchema]
    editable: bool = False
    approvable: bool = False
    lexicons: Optional[list["EntryToLexiconSchema"]] = None


class NewLexiconEntrySchema(BaseModel):
    words: list[str]
    lexicon_ids: list[str]

    @field_validator("words", mode="before")
    @classmethod
    def strip_and_lowercase(cls, raw):
        if not isinstance(raw, list):
            return raw
        return [word.strip().lower() if isinstance(word, str) else word for word in raw]


from app.schemas.lexicon_schema import EntryToLexiconSchema

LexiconEntrySchema.model_rebuild()
