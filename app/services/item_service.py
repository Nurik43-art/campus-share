from fastapi import HTTPException, status
from sqlalchemy import func, or_, select

from app.models import Booking, Item, User
from app.services.common import get_record, write_operation


class ItemService:
    @staticmethod
    def list_items(session, category=None, available_only=False, max_deposit=None, search=None, owner_id=None):
        query = select(Item).order_by(Item.id)
        if owner_id is not None:
            query = query.where(Item.owner_id == owner_id)
        if category:
            query = query.where(Item.category == category)
        if available_only:
            query = query.where(Item.is_available.is_(True))
        if max_deposit is not None:
            query = query.where(Item.deposit_kzt <= max_deposit)
        if search:
            query = query.where(
                or_(
                    func.lower(Item.title).contains(search.lower(), autoescape=True),
                    func.lower(Item.description).contains(search.lower(), autoescape=True),
                )
            )
        return list(session.scalars(query))

    @staticmethod
    def get_item(session, item_id: int):
        return get_record(session, Item, item_id)

    @staticmethod
    @write_operation
    def create_item(session, payload, current_user: User):
        item = Item(**payload.model_dump(), owner_id=current_user.id)
        session.add(item)
        session.flush()
        return item

    @staticmethod
    @write_operation
    def update_item(session, item_id: int, payload, current_user: User):
        item = get_record(session, Item, item_id, lock=True)
        if item.owner_id != current_user.id and current_user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the item owner or an administrator can update this listing",
            )
        data = payload.model_dump(exclude_unset=True)
        if data.get("is_available") is True and session.scalar(
            select(Booking.id).where(Booking.item_id == item_id, Booking.status == "approved").limit(1)
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Cannot mark item as available while it has an active approved booking",
            )
        for key, value in data.items():
            setattr(item, key, value)
        return item

    @staticmethod
    @write_operation
    def delete_item(session, item_id: int, current_user: User):
        item = get_record(session, Item, item_id, lock=True)
        if item.owner_id != current_user.id and current_user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the item owner or an administrator can delete this listing",
            )
        if session.scalar(select(Booking.id).where(Booking.item_id == item_id).limit(1)):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Cannot delete item with booking history",
            )
        session.delete(item)
