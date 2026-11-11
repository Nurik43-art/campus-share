from typing import Literal, Optional
from pydantic import BaseModel, Field

ItemCategory = Literal["textbooks", "electronics", "calculators", "musical_instruments", "sports"]
ItemCondition = Literal["new", "like_new", "good", "fair"]


class ItemCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100, examples=["Casio FX-991EX Scientific Calculator"])
    description: str = Field(..., min_length=10, max_length=500)
    category: ItemCategory
    condition: ItemCondition
    owner_id: int = Field(..., gt=0)
    deposit_kzt: float = Field(default=0.0, ge=0.0, le=100000.0)


class ItemUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = Field(None, min_length=10, max_length=500)
    category: Optional[ItemCategory] = None
    condition: Optional[ItemCondition] = None
    deposit_kzt: Optional[float] = Field(None, ge=0.0, le=100000.0)
    is_available: Optional[bool] = None


class ItemResponse(BaseModel):
    id: int
    title: str
    description: str
    category: ItemCategory
    condition: ItemCondition
    owner_id: int
    is_available: bool
    deposit_kzt: float
