from pydantic import BaseModel


class GmsLexiconEntry(BaseModel):
    id: str
    gloss: str
    video_filename: str
    source: str
    author: str
