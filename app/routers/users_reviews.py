from typing import List
from fastapi import APIRouter, status
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.schemas.review import ReviewCreate, ReviewResponse
from app.services.user_review_service import UserReviewService

router = APIRouter(tags=["Users & Reviews"])


@router.get("/users", response_model=List[UserResponse])
def get_users():
    return UserReviewService.list_users()


@router.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int):
    return UserReviewService.get_user(user_id)


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate):
    return UserReviewService.create_user(payload)


@router.patch("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, payload: UserUpdate):
    return UserReviewService.update_user(user_id, payload)


@router.post("/reviews", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
def create_review(payload: ReviewCreate):
    return UserReviewService.create_review(payload)


@router.get("/items/{item_id}/reviews", response_model=List[ReviewResponse])
def get_item_reviews(item_id: int):
    return UserReviewService.list_item_reviews(item_id)
