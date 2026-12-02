from typing import Optional
from datetime import date
from decimal import Decimal
import sqlalchemy as sa
from sqlalchemy import CheckConstraint, ForeignKey, String, Numeric, Date, Boolean, func, select
from sqlalchemy.orm import Mapped, mapped_column, relationship, object_session
from app.database import Base

CONDITIONS = "'new','like_new','good','fair'"
ROLES = "'user','admin'"


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("student_id ~ '^[0-9]{9}$'", name="ck_student_digits").ddl_if(dialect="postgresql"),
        CheckConstraint("length(name) BETWEEN 2 AND 60", name="ck_user_name"),
        CheckConstraint("length(student_id) = 9", name="ck_student_length"),
        CheckConstraint("email = lower(email)", name="ck_email_lower"),
        CheckConstraint(f"role IN ({ROLES})", name="ck_user_role"),
        CheckConstraint("length(password_hash) > 0", name="ck_password_hash_nonempty"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(60))
    email: Mapped[str] = mapped_column(String(320), unique=True)
    student_id: Mapped[str] = mapped_column(String(9), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="user", server_default="user")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=sa.true())
    items: Mapped[list["Item"]] = relationship(back_populates="owner", passive_deletes="all")
    bookings: Mapped[list["Booking"]] = relationship(back_populates="borrower", passive_deletes="all")

    def _rating_stats(self):
        session = object_session(self)
        return session.execute(select(func.avg(Review.rating), func.count(Review.id)).join(Booking).join(Item).where(Item.owner_id == self.id)).one()
    @property
    def rating(self):
        average, _ = self._rating_stats()
        return round(float(average or 0), 2)
    @property
    def reviews_count(self):
        return self._rating_stats()[1]

class Item(Base):
    __tablename__ = "items"
    __table_args__ = (
        CheckConstraint("deposit_kzt BETWEEN 0 AND 100000", name="ck_deposit"),
        CheckConstraint("length(title) BETWEEN 3 AND 100", name="ck_item_title"),
        CheckConstraint("length(description) BETWEEN 10 AND 500", name="ck_item_description"),
        CheckConstraint("category IN ('textbooks','electronics','calculators','musical_instruments','sports')", name="ck_category"),
        CheckConstraint(f"condition IN ({CONDITIONS})", name="ck_item_condition"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(String(500))
    category: Mapped[str] = mapped_column(String(30))
    condition: Mapped[str] = mapped_column(String(20))
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), index=True)
    is_available: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")
    deposit_kzt: Mapped[Decimal] = mapped_column(Numeric(12,2), default=0, server_default="0")
    owner: Mapped[User] = relationship(back_populates="items")
    bookings: Mapped[list["Booking"]] = relationship(back_populates="item", passive_deletes="all")

    # Read-only fields used by the frontend so it does not need admin-only /users calls.
    @property
    def owner_name(self):
        return self.owner.name
    @property
    def owner_rating(self):
        return self.owner.rating
    @property
    def owner_reviews_count(self):
        return self.owner.reviews_count

class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (
        CheckConstraint("end_date - start_date <= 14", name="ck_booking_duration").ddl_if(dialect="postgresql"),
        CheckConstraint("end_date >= start_date", name="ck_booking_dates"),
        CheckConstraint("status IN ('pending','approved','rejected','returned','cancelled')", name="ck_booking_status"),
        CheckConstraint("length(purpose) BETWEEN 5 AND 250", name="ck_booking_purpose"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("items.id", ondelete="RESTRICT"), index=True)
    borrower_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), index=True)
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), default="pending", server_default="pending", index=True)
    purpose: Mapped[str] = mapped_column(String(250))
    item: Mapped[Item] = relationship(back_populates="bookings")
    borrower: Mapped[User] = relationship(back_populates="bookings")
    review: Mapped[Optional["Review"]] = relationship(back_populates="booking", passive_deletes="all", uselist=False)

    @property
    def item_title(self):
        return self.item.title
    @property
    def item_owner_id(self):
        return self.item.owner_id
    @property
    def item_owner_name(self):
        return self.item.owner.name
    @property
    def borrower_name(self):
        return self.borrower.name
    @property
    def has_review(self):
        return self.review is not None

class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (
        CheckConstraint("rating BETWEEN 1 AND 5", name="ck_review_rating"),
        CheckConstraint("length(comment) BETWEEN 5 AND 400", name="ck_review_comment"),
        CheckConstraint(f"condition_on_return IN ({CONDITIONS})", name="ck_return_condition"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id", ondelete="RESTRICT"), unique=True)
    rating: Mapped[int]
    comment: Mapped[str] = mapped_column(String(400))
    condition_on_return: Mapped[str] = mapped_column(String(20))
    booking: Mapped[Booking] = relationship(back_populates="review")
    @property
    def item_id(self):
        return self.booking.item_id
    @property
    def reviewer_id(self):
        return self.booking.borrower_id
    @property
    def reviewer_name(self):
        return self.booking.borrower.name
