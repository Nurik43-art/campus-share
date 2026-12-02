from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas.item import ItemCategory, ItemCreate, ItemResponse, ItemUpdate
from app.services.item_service import ItemService

router = APIRouter(prefix="/items", tags=["Items"])


@router.get("", response_model=List[ItemResponse])
def get_items(
    category: Optional[ItemCategory] = None,
    available_only: bool = False,
    max_deposit: Optional[float] = Query(None, ge=0),
    search: Optional[str] = None,
    owner_id: Optional[int] = Query(None, gt=0, description="Only items listed by this user"),
    session: Session = Depends(get_db),
):
    return ItemService.list_items(session, category, available_only, max_deposit, search, owner_id)


@router.get("/{item_id}", response_model=ItemResponse)
def get_item(
    item_id: int,
    session: Session = Depends(get_db),
):
    return ItemService.get_item(session, item_id)


@router.post("", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
def create_item(
    payload: ItemCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    return ItemService.create_item(session, payload, current_user)


@router.patch("/{item_id}", response_model=ItemResponse)
def update_item(
    item_id: int,
    payload: ItemUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    return ItemService.update_item(session, item_id, payload, current_user)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_db),
):
    ItemService.delete_item(session, item_id, current_user)
