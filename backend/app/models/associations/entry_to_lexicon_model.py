from sqlalchemy.orm import mapped_column, Mapped, relationship
from sqlalchemy import String, ForeignKey, Boolean
from .. import Base


class EntryToLexicon(Base):
    __tablename__ = "entries_to_lexicons"

    entry_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("lexicon_entries.id"), primary_key=True
    )
    lexicon_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("lexicons.id"), primary_key=True
    )
    approved: Mapped[bool] = mapped_column(Boolean)
    rejected_by_admin: Mapped[bool] = mapped_column(Boolean)

    lexicon_entry = relationship("LexiconEntry", back_populates="lexicons")
    lexicon = relationship("Lexicon", back_populates="lexicon_entries")
