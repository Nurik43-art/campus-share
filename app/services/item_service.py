from typing import List, Optional
from fastapi import HTTPException, status
from app.database import db
from app.schemas.item import ItemCreate, ItemUpdate


class ItemService:
    @staticmethod
    def list_items(
        category: Optional[str] = None,
        available_only: bool = False,
        max_deposit: Optional[float] = None,
        search: Optional[str] = None,
    ) -> List[dict]:
        items = list(db.items.values())
        if category:
            items = [i for i in items if i["category"] == category]
        if available_only:
            items = [i for i in items if i["is_available"]]
        if max_deposit is not None:
            items = [i for i in items if i["deposit_kzt"] <= max_deposit]
        if search:
            q = search.lower()
            items = [
                i for i in items
                if q in i["title"].lower() or q in i["description"].lower()
            ]
        return items

    @staticmethod
    def get_item(item_id: int) -> dict:
        item = db.items.get(item_id)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Item with ID {item_id} not found",
            )
        return item

    @staticmethod
    def create_item(payload: ItemCreate) -> dict:
        if payload.owner_id not in db.users:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Owner (User ID {payload.owner_id}) does not exist",
            )
        db.item_seq += 1
        new_item = {
            "id": db.item_seq,
            "title": payload.title,
            "description": payload.description,
            "category": payload.category,
            "condition": payload.condition,
            "owner_id": payload.owner_id,
            "is_available": True,
            "deposit_kzt": payload.deposit_kzt,
        }
        db.items[db.item_seq] = new_item
        return new_item

    @staticmethod
    def update_item(item_id: int, owner_id: int, payload: ItemUpdate) -> dict:
        item = ItemService.get_item(item_id)
        if item["owner_id"] != owner_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the item owner can update this listing",
            )
        update_data = payload.model_dump(exclude_unset=True)
        if "is_available" in update_data and update_data["is_available"] is True:
            active_approved = any(
                b["item_id"] == item_id and b["status"] == "approved"
                for b in db.bookings.values()
            )
            if active_approved:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Cannot mark item as available while it has an active approved booking",
                )
        item.update(update_data)
        return item

    @staticmethod
    def delete_item(item_id: int, owner_id: int) -> None:
        item = ItemService.get_item(item_id)
        if item["owner_id"] != owner_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the item owner can delete this listing",
            )
        active_bookings = [
            b for b in db.bookings.values()
            if b["item_id"] == item_id and b["status"] in ("pending", "approved")
        ]
        if active_bookings:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Cannot delete item with pending or approved bookings",
            )
        del db.items[item_id]
