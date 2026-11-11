from pydantic import BaseModel, Field
from app.schemas.item import ItemCondition


class ReviewCreate(BaseModel):
    booking_id: int = Field(..., gt=0)
    reviewer_id: int = Field(..., gt=0)
    rating: int = Field(..., ge=1, le=5, description="Rating from 1 to 5 stars")
    comment: str = Field(..., min_length=5, max_length=400)
    condition_on_return: ItemCondition


class ReviewResponse(BaseModel):
    id: int
    booking_id: int
    item_id: int
    reviewer_id: int
    rating: int
    comment: str
    condition_on_return: ItemCondition
