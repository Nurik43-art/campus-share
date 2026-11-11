from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=60, examples=["Aruzhan Sadykova"])
    email: EmailStr = Field(..., examples=["aruzhan@uni.edu.kz"])
    student_id: str = Field(
        ...,
        pattern=r"^\d{9}$",
        description="Must be exactly 9 digits",
        examples=["240103099"],
    )


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=60)
    email: Optional[EmailStr] = None


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    student_id: str
    rating: float
    reviews_count: int
