from sqlalchemy.orm import mapped_column, Mapped, relationship
from sqlalchemy import String, ForeignKey, Boolean
from .. import Base


class UserToLexicon(Base):
    __tablename__ = "users_to_lexicons"

    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), primary_key=True
    )
    lexicon_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("lexicons.id"), primary_key=True
    )
    is_admin: Mapped[bool] = mapped_column(Boolean)
    is_approved: Mapped[bool] = mapped_column(Boolean)

    user = relationship("User", back_populates="lexicons")
    lexicon = relationship("Lexicon", back_populates="members")
