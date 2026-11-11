from typing import List, Optional
from fastapi import APIRouter, status
from app.schemas.booking import (
    BookingCreate,
    BookingStatusUpdate,
    BookingResponse,
    BookingStatus,
)
from app.services.booking_service import BookingService

router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.get("", response_model=List[BookingResponse])
def get_bookings(
    item_id: Optional[int] = None,
    borrower_id: Optional[int] = None,
    status_filter: Optional[BookingStatus] = None,
):
    return BookingService.list_bookings(item_id, borrower_id, status_filter)


@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking(booking_id: int):
    return BookingService.get_booking(booking_id)


@router.post("", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(payload: BookingCreate):
    return BookingService.create_booking(payload)


@router.patch("/{booking_id}/status", response_model=BookingResponse)
def change_booking_status(booking_id: int, payload: BookingStatusUpdate):
    return BookingService.update_booking_status(booking_id, payload)
