from sqlalchemy import (
    Integer,
    String,
    DateTime,
    ForeignKey,
    func
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.user import User


class Document(Base):

    __tablename__ = "documents"

    # Primary key
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    # Foreign key
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    # PDF filename
    filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    # PDF storage path
    file_path: Mapped[str] = mapped_column(
        String(500),
        nullable=False
    )

    # Processing status
    status: Mapped[str] = mapped_column(
        String(30),
        default="pending"
    )

    # Upload time
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    # Relationship with user
    user: Mapped["User"] = relationship(
        back_populates="documents"
    )