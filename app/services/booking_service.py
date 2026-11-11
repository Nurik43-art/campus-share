from typing import List, Optional
from fastapi import HTTPException, status
from app.database import db
from app.schemas.booking import BookingCreate, BookingStatusUpdate


class BookingService:
    @staticmethod
    def list_bookings(
        item_id: Optional[int] = None,
        borrower_id: Optional[int] = None,
        status_filter: Optional[str] = None,
    ) -> List[dict]:
        bookings = list(db.bookings.values())
        if item_id is not None:
            bookings = [b for b in bookings if b["item_id"] == item_id]
        if borrower_id is not None:
            bookings = [b for b in bookings if b["borrower_id"] == borrower_id]
        if status_filter is not None:
            bookings = [b for b in bookings if b["status"] == status_filter]
        return bookings

    @staticmethod
    def get_booking(booking_id: int) -> dict:
        booking = db.bookings.get(booking_id)
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Booking with ID {booking_id} not found",
            )
        return booking

    @staticmethod
    def create_booking(payload: BookingCreate) -> dict:
        item = db.items.get(payload.item_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Item with ID {payload.item_id} not found",
            )
        if payload.borrower_id not in db.users:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Borrower (User ID {payload.borrower_id}) not found",
            )
        if item["owner_id"] == payload.borrower_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Item owner cannot borrow their own item",
            )
        if not item["is_available"]:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Item is currently marked as unavailable",
            )
        for existing in db.bookings.values():
            if existing["item_id"] == payload.item_id and existing["status"] in ("pending", "approved"):
                overlaps = (
                    payload.start_date <= existing["end_date"]
                    and payload.end_date >= existing["start_date"]
                )
                if overlaps:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=(
                            f"Date conflict with existing booking #{existing['id']} "
                            f"({existing['start_date']} to {existing['end_date']})"
                        ),
                    )

        db.booking_seq += 1
        new_booking = {
            "id": db.booking_seq,
            "item_id": payload.item_id,
            "borrower_id": payload.borrower_id,
            "start_date": payload.start_date,
            "end_date": payload.end_date,
            "status": "pending",
            "purpose": payload.purpose,
        }
        db.bookings[db.booking_seq] = new_booking
        return new_booking

    @staticmethod
    def update_booking_status(booking_id: int, payload: BookingStatusUpdate) -> dict:
        booking = BookingService.get_booking(booking_id)
        item = db.items.get(booking["item_id"])
        current_status = booking["status"]
        target_status = payload.status

        if payload.actor_user_id not in db.users:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Actor User ID {payload.actor_user_id} not found",
            )

        if target_status == "cancelled":
            if payload.actor_user_id != booking["borrower_id"]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only the borrower can cancel their booking request",
                )
            if current_status != "pending":
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Only pending bookings can be cancelled by the borrower",
                )
        elif target_status in ("approved", "rejected", "returned"):
            if payload.actor_user_id != item["owner_id"]:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only the item owner can approve, reject, or mark a booking as returned",
                )
            if target_status in ("approved", "rejected") and current_status != "pending":
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Cannot transition from '{current_status}' to '{target_status}'",
                )
            if target_status == "returned" and current_status != "approved":
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Only an approved booking can be marked as returned",
                )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported status transition to '{target_status}'",
            )

        booking["status"] = target_status
        if target_status == "approved":
            item["is_available"] = False
        elif target_status == "returned":
            item["is_available"] = True

        return booking
