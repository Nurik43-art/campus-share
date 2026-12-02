"""Optional, repeatable demo data: python -m scripts.seed."""
from sqlalchemy import select

from app.database import SessionLocal
from app.models import Item, User
from app.security import hash_password

DEMO_USERS = [
    ("Campus Admin", "admin@uni.edu.kz", "240103000", "AdminPass123!", "admin"),
    ("Alikhan Bokeikhan", "alikhan@uni.edu.kz", "240103001", "StudentPass123!", "user"),
    ("Dana Nurgali", "dana@uni.edu.kz", "240103002", "StudentPass123!", "user"),
    ("Timur Kassymov", "timur@uni.edu.kz", "240103003", "StudentPass123!", "user"),
]


def main():
    with SessionLocal.begin() as session:
        users_by_email = {}
        for name, email, student_id, password, role in DEMO_USERS:
            user = session.scalar(select(User).where(User.email == email))
            if user is None:
                user = User(
                    name=name,
                    email=email,
                    student_id=student_id,
                    password_hash=hash_password(password),
                    role=role,
                    is_active=True,
                )
                session.add(user)
                session.flush()
            elif user.password_hash == "!":
                user.password_hash = hash_password(password)
                user.role = role
            users_by_email[email] = user

        owner = users_by_email["alikhan@uni.edu.kz"]
        title = "Introduction to Algorithms (CLRS, 4th Ed.)"
        if not session.scalar(select(Item.id).where(Item.owner_id == owner.id, Item.title == title)):
            session.add(
                Item(
                    title=title,
                    description="Hardcover textbook in great condition, no markings.",
                    category="textbooks",
                    condition="like_new",
                    owner_id=owner.id,
                    deposit_kzt=5000,
                )
            )
    print(
        "Demo accounts and item are ready.\n"
        "  Admin:   admin@uni.edu.kz / AdminPass123!\n"
        "  Student: alikhan@uni.edu.kz / StudentPass123!\n"
        "  Student: dana@uni.edu.kz / StudentPass123!\n"
        "  Student: timur@uni.edu.kz / StudentPass123!"
    )


if __name__ == "__main__":
    main()
