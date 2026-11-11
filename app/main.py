from fastapi import FastAPI
from app.routers import items, bookings, users_reviews

app = FastAPI(
    title="CampusShare REST API",
    description="Peer-to-peer university equipment and textbook sharing platform.",
    version="1.0.0",
)

app.include_router(items.router)
app.include_router(bookings.router)
app.include_router(users_reviews.router)


@app.get("/", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "service": "CampusShare API",
        "docs_url": "/docs",
    }
