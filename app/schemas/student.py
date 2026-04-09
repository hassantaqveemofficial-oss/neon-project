from pydantic import BaseModel, EmailStr, field_validator, ConfigDict
from typing import Optional
from datetime import datetime
import re


# ──────────────────────────────────────────────
# Base schema (shared fields)
# ──────────────────────────────────────────────
class StudentBase(BaseModel):
    name: str
    email: EmailStr
    phone: str

    @field_validator("name")
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Name cannot be empty or whitespace.")
        if len(v) < 2:
            raise ValueError("Name must be at least 2 characters long.")
        return v

    @field_validator("phone")
    @classmethod
    def phone_must_be_valid(cls, v: str) -> str:
        v = v.strip()
        if not re.match(r"^\+?[0-9\s\-\(\)]{7,20}$", v):
            raise ValueError("Phone number is not valid. Use digits, spaces, dashes, or parentheses.")
        return v


# ──────────────────────────────────────────────
# Schema for Creating a student (includes password)
# ──────────────────────────────────────────────
class StudentCreate(StudentBase):
    password: str

    @field_validator("password")
    @classmethod
    def password_must_be_strong(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters long.")
        return v


# ──────────────────────────────────────────────
# Schema for Updating a student (all fields optional)
# ──────────────────────────────────────────────
class StudentUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    password: Optional[str] = None

    @field_validator("name")
    @classmethod
    def name_must_not_be_empty(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            v = v.strip()
            if not v or len(v) < 2:
                raise ValueError("Name must be at least 2 characters long.")
        return v

    @field_validator("phone")
    @classmethod
    def phone_must_be_valid(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            v = v.strip()
            if not re.match(r"^\+?[0-9\s\-\(\)]{7,20}$", v):
                raise ValueError("Phone number is not valid.")
        return v

    @field_validator("password")
    @classmethod
    def password_must_be_strong(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and len(v) < 6:
            raise ValueError("Password must be at least 6 characters long.")
        return v


# ──────────────────────────────────────────────
# Schema for Reading/Returning student data (no password)
# ──────────────────────────────────────────────
class StudentResponse(StudentBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ──────────────────────────────────────────────
# Paginated list response
# ──────────────────────────────────────────────
class StudentListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    students: list[StudentResponse]
