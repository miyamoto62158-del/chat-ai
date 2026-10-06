import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from .services.azure_openai import (
    AzureOpenAIConfigurationError,
    AzureOpenAIRequestError,
    AzureOpenAIService,
    AzureOpenAISettings,
)
from .services.helpdesk_search import (
    AzureSearchConfigurationError,
    AzureSearchSettings,
    HelpdeskSearchError,
    HelpdeskSearchService,
)


origins = [
    origin.strip()
    for origin in os.getenv(
        "BACKEND_CORS_ORIGINS", "http://localhost:3000"
    ).split(",")
    if origin.strip()
]

app = FastAPI(title="IT Helpdesk Assistant API", version="0.2.0")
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
    source: str | None = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[ChatSource]


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    try:
        search_settings = AzureSearchSettings.from_environment()
        search_service = HelpdeskSearchService(settings=search_settings)
        documents = search_service.search(request.message)
    except AzureSearchConfigurationError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except HelpdeskSearchError as error:
        raise HTTPException(status_code=502, detail=str(error)) from error

    sources = [
        ChatSource(
            title=document["title"],
            url=document.get("source_url"),
            category=document.get("category"),
            updated_at=document.get("updated_at"),
            source=document.get("source"),
        )
        for document in documents
    ]
    if not documents:
        return ChatResponse(
            answer="登録されたFAQからは、質問に関する情報を確認できませんでした。",
            sources=[],
        )

    context = "\n\n".join(
        f"タイトル: {document['title']}\n"
        f"分類: {document.get('category', '')}\n"
        f"内容: {document['content']}\n"
        f"出典: {document.get('source', '')}"
        for document in documents
    )
    openai_variables = (
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_DEPLOYMENT",
        "AZURE_OPENAI_API_VERSION",
        "AZURE_OPENAI_API_KEY",
    )
    has_openai_configuration = any(
        os.getenv(name, "").strip() for name in openai_variables
    )
    if has_openai_configuration:
        try:
            openai_settings = AzureOpenAISettings.from_environment()
            answer = AzureOpenAIService(openai_settings).generate_grounded_answer(
                request.message, context
            )
        except AzureOpenAIConfigurationError as error:
            raise HTTPException(status_code=503, detail=str(error)) from error
        except AzureOpenAIRequestError as error:
            raise HTTPException(
                status_code=502,
                detail="回答生成に失敗しました。時間をおいて再度お試しください。",
            ) from error
    else:
        answer = "関連するFAQを検索しました。該当する手順を確認してください。\n\n" + "\n\n".join(
            f"【{document['title']}】\n{document['content']}"
            for document in documents
        )

    return ChatResponse(
        answer=answer,
        sources=sources,
    )
