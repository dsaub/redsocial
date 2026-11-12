from datetime import datetime
from typing import List, Optional

import bcrypt
from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, Text, func, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from . import settings


_HASH_NAME = "sha256"
_HASH_ITERATIONS = 100_000
_SALT_SIZE = 16

class Base(DeclarativeBase):
    pass
class User(Base):
    __tablename__ = "user_account"
    __table_args__ = (Index("uq_user_account_email_lower", func.lower(text("email")), unique=True),)
    id: Mapped[int] = mapped_column(primary_key=True)

    username: Mapped[str] = mapped_column(String(30), nullable=False, unique=True)
    email: Mapped[str] = mapped_column(String(50), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    password_version: Mapped[int] = mapped_column(Integer, default=0)
    full_name: Mapped[str] = mapped_column(String(64), nullable=False)
    bio: Mapped[str] = mapped_column(Text, default="")
    avatar_id: Mapped[int] = mapped_column(ForeignKey("image.id"), nullable=True)
    avatar: Mapped[Optional["Image"]] = relationship(foreign_keys=[avatar_id])
    @property
    def avatar_url(self) -> Optional[str]:
        if self.avatar is not None:
            return f"{settings.CUSTOM_MEDIA_URL}/{self.avatar.image_path}"
        return None
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)
    is_staff: Mapped[bool] = mapped_column(Boolean, default=False)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False)

    posts: Mapped[List["Post"]] = relationship(back_populates = "user", cascade="all, delete-orphan")
    images: Mapped[List["Image"]] = relationship(
        back_populates="uploader",
        foreign_keys="Image.uploader_id",
    )
    def set_password(self, plain_password: str) -> None:
        password_bytes = plain_password.encode("utf-8")
        salt = bcrypt.gensalt()
        hashed_bytes = bcrypt.hashpw(password_bytes, salt)
        self.password_hash = hashed_bytes.decode("utf-8")
        if self.password_version is None:
            self.password_version = 0
        self.password_version = self.password_version + 1
    def verify_password(self, plain_password: str) -> bool:
        """Compara una contraseña en texto plano con el hash guardado en la base de datos."""
        password_bytes = plain_password.encode("utf-8")
        hash_bytes = self.password_hash.encode("utf-8")
        # Devuelve True si coinciden, False si no
        return bcrypt.checkpw(password_bytes, hash_bytes)
class Post(Base):
    __tablename__ = "user_post"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    body: Mapped[str] = mapped_column(Text, default="", nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("user_account.id"), nullable = False)
    user: Mapped["User"] = relationship(back_populates="posts")
    responded_to_id: Mapped[Optional[int]] = mapped_column(ForeignKey("user_post.id"), nullable=True)
    responded_to: Mapped[Optional["Post"]] = relationship(
        back_populates="responses",
        remote_side=[id],
    )
    responses: Mapped[List["Post"]] = relationship(back_populates="responded_to")

    @property
    def is_post(self) -> bool:
        return self.responded_to_id is None
class Image(Base):
    __tablename__ = "image"
    id: Mapped[int] = mapped_column(primary_key=True)
    image_path: Mapped[str] = mapped_column(String(255))
    uploader_id: Mapped[int] = mapped_column(ForeignKey("user_account.id"), nullable=False)
    uploader: Mapped["User"] = relationship(
        back_populates="images",
        foreign_keys=[uploader_id],
    )

class SiteSetting(Base):
    __tablename__ = "site_setting"
    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
