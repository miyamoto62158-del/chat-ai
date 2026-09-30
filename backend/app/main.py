import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


origins = [
    origin.strip()
    for origin in os.getenv(
        "BACKEND_CORS_ORIGINS", "http://localhost:3000"
    ).split(",")
    if origin.strip()
]

app = FastAPI(title="ShiroPro AI API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
