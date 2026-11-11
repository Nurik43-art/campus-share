from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, model_validator

BookingStatus = Literal["pending", "approved", "rejected", "returned", "cancelled"]


class BookingCreate(BaseModel):
    item_id: int = Field(..., gt=0)
    borrower_id: int = Field(..., gt=0)
    start_date: date
    end_date: date
    purpose: str = Field(..., min_length=5, max_length=250, examples=["Need for Digital Logic lab project"])

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("end_date cannot be earlier than start_date")
        if (self.end_date - self.start_date).days > 14:
            raise ValueError("Maximum borrowing duration is 14 days")
        return self


class BookingStatusUpdate(BaseModel):
    status: BookingStatus
    actor_user_id: int = Field(
        ...,
        gt=0,
        description="ID of the user performing the action",
    )


class BookingResponse(BaseModel):
    id: int
    item_id: int
    borrower_id: int
    start_date: date
    end_date: date
    status: BookingStatus
    purpose: str
