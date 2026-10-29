from datetime import datetime
from sqlalchemy.orm import mapped_column, Mapped, relationship
from sqlalchemy import String, ForeignKey, DateTime
from . import Base


class LexiconEntry(Base):
    __tablename__ = "lexicon_entries"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    video_filename: Mapped[str] = mapped_column(String(256), unique=True)
    gloss: Mapped[str | None] = mapped_column(String(128), nullable=True)
    mime_type: Mapped[str] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime)
    author_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"))

    words = relationship(
        "Word", secondary="entries_to_words", back_populates="lexicon_entries"
    )

    author = relationship("User", back_populates="lexicon_entries")
    lexicons = relationship("EntryToLexicon", back_populates="lexicon_entry")
