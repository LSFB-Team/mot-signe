from sqlalchemy.orm import mapped_column, Mapped, relationship
from sqlalchemy import String, Text
from . import Base


class Word(Base):
    __tablename__ = "words"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    word: Mapped[str] = mapped_column(String(128))
    normalized: Mapped[str] = mapped_column(String(128))
    definition: Mapped[str] = mapped_column(Text, nullable=True)

    lexicon_entries = relationship(
        "LexiconEntry", secondary="entries_to_words", back_populates="words"
    )
