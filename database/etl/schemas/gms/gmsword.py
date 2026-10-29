from pydantic import BaseModel, Field


class GmsWord(BaseModel):
    word: str
    normalized: str
    definition: str | None = Field(default=None)
