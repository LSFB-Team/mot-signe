from pydantic import BaseModel, Field
from uuid import uuid4


class WordSchema(BaseModel):
    id: str = Field(default_factory=lambda: uuid4().hex, max_length=36)
    word: str
    normalized: str
    definition: str | None
    score: float | None = None

    class Config:
        from_attributes: bool = True
