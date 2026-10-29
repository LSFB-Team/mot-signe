from pydantic import BaseModel


class CorpusLexiconEntry(BaseModel):
    gloss: str
    gif_filename: str
    keywords: tuple[str, ...]
