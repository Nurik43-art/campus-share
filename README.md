# CampusShare REST API

Peer-to-peer university equipment and textbook sharing platform built with FastAPI and Pydantic.

## Setup and Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open Swagger UI at: `http://127.0.0.1:8000/docs`
