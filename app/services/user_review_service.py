from typing import List
from fastapi import HTTPException, status
from app.database import db
from app.schemas.user import UserCreate, UserUpdate
from app.schemas.review import ReviewCreate


class UserReviewService:
    @staticmethod
    def list_users() -> List[dict]:
        return list(db.users.values())

    @staticmethod
    def get_user(user_id: int) -> dict:
        user = db.users.get(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with ID {user_id} not found",
            )
        return user

    @staticmethod
    def create_user(payload: UserCreate) -> dict:
        for u in db.users.values():
            if u["email"].lower() == payload.email.lower():
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="A user with this email already exists",
                )
            if u["student_id"] == payload.student_id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="A user with this student ID already exists",
                )

        db.user_seq += 1
        new_user = {
            "id": db.user_seq,
            "name": payload.name,
            "email": payload.email,
            "student_id": payload.student_id,
            "rating": 0.0,
            "reviews_count": 0,
        }
        db.users[db.user_seq] = new_user
        return new_user

    @staticmethod
    def update_user(user_id: int, payload: UserUpdate) -> dict:
        user = UserReviewService.get_user(user_id)
        update_data = payload.model_dump(exclude_unset=True)
        if "email" in update_data:
            for uid, u in db.users.items():
                if uid != user_id and u["email"].lower() == update_data["email"].lower():
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Email is already taken by another user",
                    )
        user.update(update_data)
        return user

    @staticmethod
    def create_review(payload: ReviewCreate) -> dict:
        booking = db.bookings.get(payload.booking_id)
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Booking with ID {payload.booking_id} not found",
            )
        if booking["borrower_id"] != payload.reviewer_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the borrower of this booking can leave a review",
            )
        if booking["status"] != "returned":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Reviews can only be submitted after the item is returned",
            )
        if any(r["booking_id"] == payload.booking_id for r in db.reviews.values()):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A review for this booking already exists",
            )

        item = db.items[booking["item_id"]]
        owner = db.users[item["owner_id"]]

        db.review_seq += 1
        new_review = {
            "id": db.review_seq,
            "booking_id": payload.booking_id,
            "item_id": item["id"],
            "reviewer_id": payload.reviewer_id,
            "rating": payload.rating,
            "comment": payload.comment,
            "condition_on_return": payload.condition_on_return,
        }
        db.reviews[db.review_seq] = new_review

        item["condition"] = payload.condition_on_return
        total_score = owner["rating"] * owner["reviews_count"] + payload.rating
        owner["reviews_count"] += 1
        owner["rating"] = round(total_score / owner["reviews_count"], 2)

        return new_review

    @staticmethod
    def list_item_reviews(item_id: int) -> List[dict]:
        if item_id not in db.items:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Item with ID {item_id} not found",
            )
        return [r for r in db.reviews.values() if r["item_id"] == item_id]
