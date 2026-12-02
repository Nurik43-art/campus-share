from typing import List, Optional

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas.booking import (
    BookingCreate,
    BookingResponse,
    BookingStatus,
    BookingStatusUpdate,
)
from app.services.booking_service import BookingService

router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.get("", response_model=List[BookingResponse])
def get_bookings(
    item_id: Optional[int] = None,
    borrower_id: Optional[int] = None,
    status_filter: Optional[BookingStatus] = None,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    return BookingService.list_bookings(session, current_user, item_id, borrower_id, status_filter)


@router.get("/{booking_id}", response_model=BookingResponse)
def get_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    return BookingService.get_booking(session, booking_id, current_user)


@router.post("", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(
    payload: BookingCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    return BookingService.create_booking(session, payload, current_user)


@router.patch("/{booking_id}/status", response_model=BookingResponse)
def change_booking_status(
    booking_id: int,
    payload: BookingStatusUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    return BookingService.update_booking_status(session, booking_id, payload, current_user)
