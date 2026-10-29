from sqlalchemy.orm import mapped_column, Mapped, relationship
from sqlalchemy import String, Boolean
from . import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    email: Mapped[str] = mapped_column(String(2048), unique=True)
    firstname: Mapped[str] = mapped_column(String(50), nullable=True)
    lastname: Mapped[str] = mapped_column(String(50), nullable=True)
    hashed_password = mapped_column(String(72))
    email_verified = mapped_column(Boolean, default=False)

    lexicons = relationship("UserToLexicon", back_populates="user")
    lexicon_entries = relationship("LexiconEntry", back_populates="author")
