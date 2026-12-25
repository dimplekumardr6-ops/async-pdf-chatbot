from sqlalchemy import String,Integer,Boolean,DateTime,func
from sqlalchemy.orm import Mapped,mapped_column,relationship

from app.database import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.document import Document

class User(Base):
    __tablename__="users"

    #primary key
    id:Mapped[int]=mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    #Username
    username:Mapped[str]=mapped_column(
        String(100),
        nullable=False
    )

    #Email
    email:Mapped[str]=mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )
     # Hashed password
    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    # Account status
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True
    )

    # Account creation time
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    # Relationship with documents
    documents: Mapped[list["Document"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
    )