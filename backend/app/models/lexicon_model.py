from sqlalchemy.orm import mapped_column, Mapped, relationship
from sqlalchemy import String, Boolean, Text
from . import Base


class Lexicon(Base):
    __tablename__ = "lexicons"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    description: Mapped[str] = mapped_column(Text)
    source_url: Mapped[str] = mapped_column(String(2048), nullable=True)
    is_public: Mapped[bool] = mapped_column(Boolean)
    invitation_code: Mapped[str] = mapped_column(String(50), unique=True)

    lexicon_entries = relationship("EntryToLexicon", back_populates="lexicon")
    members = relationship("UserToLexicon", back_populates="lexicon")
