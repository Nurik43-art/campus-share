from typing import List, Optional
from fastapi import APIRouter, Query, status
from app.schemas.item import ItemCreate, ItemUpdate, ItemResponse, ItemCategory
from app.services.item_service import ItemService

router = APIRouter(prefix="/items", tags=["Items"])


@router.get("", response_model=List[ItemResponse])
def get_items(
    category: Optional[ItemCategory] = None,
    available_only: bool = False,
    max_deposit: Optional[float] = Query(None, ge=0),
    search: Optional[str] = None,
):
    return ItemService.list_items(category, available_only, max_deposit, search)


@router.get("/{item_id}", response_model=ItemResponse)
def get_item(item_id: int):
    return ItemService.get_item(item_id)


@router.post("", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate):
    return ItemService.create_item(payload)


@router.patch("/{item_id}", response_model=ItemResponse)
def update_item(
    item_id: int,
    payload: ItemUpdate,
    owner_id: int = Query(..., gt=0, description="Owner user ID for authorization check"),
):
    return ItemService.update_item(item_id, owner_id, payload)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(
    item_id: int,
    owner_id: int = Query(..., gt=0, description="Owner user ID for authorization check"),
):
    ItemService.delete_item(item_id, owner_id)
