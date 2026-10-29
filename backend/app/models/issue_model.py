from datetime import datetime

from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import String, Text, Integer, DateTime, Boolean
from . import Base


class Issue(Base):
    __tablename__ = "issues"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    email: Mapped[str] = mapped_column(String(2048), nullable=True)
    type: Mapped[str] = mapped_column(String(36))
    frequency: Mapped[str] = mapped_column(String(36))
    comment: Mapped[str] = mapped_column(Text())
    created_at: Mapped[datetime] = mapped_column(DateTime())
    completed: Mapped[bool] = mapped_column(Boolean())
