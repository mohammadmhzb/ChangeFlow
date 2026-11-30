"""Pydantic models for User."""

from pydantic import BaseModel, EmailStr

from changeflow.models.enums import UserRole


class UserBase(BaseModel):
    """Base user model."""
    username: str
    email: EmailStr


class UserCreate(UserBase):
    """Model for creating a new user."""
    password: str


class UserResponse(UserBase):
    """Model for responding with user data."""
    id: str
    roles: list[UserRole]
    created_at: datetime
    
    class Config:
        from_attributes = True
