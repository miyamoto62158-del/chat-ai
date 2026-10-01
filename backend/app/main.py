import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator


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
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)

    @field_validator("message")
    @classmethod
    def message_must_not_be_blank(cls, value: str) -> str:
        message = value.strip()
        if not message:
            raise ValueError("message must not be blank")
        return message


class ChatSource(BaseModel):
    title: str
    url: str | None = None
    category: str | None = None
    updated_at: str | None = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[ChatSource]


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    return ChatResponse(
        answer=(
            "質問を受け付けました。現在はデモ応答です。"
            "Azure AI SearchとAzure OpenAIはまだ接続されていないため、"
            "攻略情報の検索やAIによる回答は行っていません。"
        ),
        sources=[],
    )
