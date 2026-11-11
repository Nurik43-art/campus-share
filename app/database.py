from datetime import date, timedelta
from typing import Dict


class InMemoryDB:
    def __init__(self):
        self.users: Dict[int, dict] = {
            1: {
                "id": 1,
                "name": "Alikhan Bokeikhan",
                "email": "alikhan@uni.edu.kz",
                "student_id": "240103001",
                "rating": 5.0,
                "reviews_count": 1,
            },
            2: {
                "id": 2,
                "name": "Dana Nurgali",
                "email": "dana@uni.edu.kz",
                "student_id": "240103002",
                "rating": 0.0,
                "reviews_count": 0,
            },
            3: {
                "id": 3,
                "name": "Timur Kassymov",
                "email": "timur@uni.edu.kz",
                "student_id": "240103003",
                "rating": 0.0,
                "reviews_count": 0,
            },
        }
        self.items: Dict[int, dict] = {
            1: {
                "id": 1,
                "title": "Introduction to Algorithms (CLRS, 4th Ed.)",
                "description": "Hardcover textbook in great condition, no markings.",
                "category": "textbooks",
                "condition": "like_new",
                "owner_id": 1,
                "is_available": True,
                "deposit_kzt": 5000.0,
            },
            2: {
                "id": 2,
                "title": "Rode Wireless GO II Microphone",
                "description": "Dual channel wireless mic system for video projects.",
                "category": "electronics",
                "condition": "good",
                "owner_id": 1,
                "is_available": True,
                "deposit_kzt": 15000.0,
            },
            3: {
                "id": 3,
                "title": "Texas Instruments TI-84 Plus CE",
                "description": "Graphing calculator approved for calculus and statistics exams.",
                "category": "calculators",
                "condition": "new",
                "owner_id": 2,
                "is_available": True,
                "deposit_kzt": 8000.0,
            },
        }
        self.bookings: Dict[int, dict] = {
            1: {
                "id": 1,
                "item_id": 1,
                "borrower_id": 2,
                "start_date": date.today() - timedelta(days=5),
                "end_date": date.today() - timedelta(days=2),
                "status": "returned",
                "purpose": "Preparing for Algorithms midterm exam",
            }
        }
        self.reviews: Dict[int, dict] = {
            1: {
                "id": 1,
                "booking_id": 1,
                "item_id": 1,
                "reviewer_id": 2,
                "rating": 5,
                "comment": "Book was clean and owner met me at the library on time!",
                "condition_on_return": "like_new",
            }
        }
        self.user_seq = 3
        self.item_seq = 3
        self.booking_seq = 1
        self.review_seq = 1


db = InMemoryDB()
