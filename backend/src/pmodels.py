from __future__ import annotations
from datetime import datetime
from typing import Optional
import re

from pydantic import BaseModel, field_validator, ConfigDict

BASE64_IMAGE_REGEX = re.compile(r"^data:image\/(png|jpeg|jpg);base64,")

class pUser(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: Optional[int] = None
    username: str
    email: str
    full_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    created_at: Optional[datetime] = None

class pUserWithPassword(pUser):
    model_config = ConfigDict(from_attributes=True)
    password: str

class StatusModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    status: str = "success"

class LoginSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    username: str
    password: str

class TokenSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    access_token: str
    type: str = "bearer"

class ChangePasswordSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    old_password: str
    new_password: str

class ImageBase64Schema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    base64_string: str

    @field_validator("base64_string")
    @classmethod
    def validar_base64_image(cls, v: str) -> str:
        v = v.strip()
        
        if BASE64_IMAGE_REGEX.match(v):
            return v
        if len(v) % 4 == 0 and re.match(r"^[A-Za-z0-9+/]+={0,2}$", v):
            return v
        
        raise ValueError("El string proporcionado no es una imagén Base64 válida.")

class SetAvatarSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    image_id: int

class PostSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    body: str
    user: pUser
    responded_to: Optional[PostSchema] = None
    is_post: bool

class CreatePostSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    title: str
    body: str
    responded_to: Optional[int] = None

class PaginatedPosts(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    posts: list[PostSchema]
    page: int
    total_pages: int
    total_items: int
    is_last_page: bool
    items_per_page: int = 10