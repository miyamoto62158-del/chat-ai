import asyncio

import httpx

from backend.app.main import app


async def _request(method: str, url: str, **kwargs: object) -> httpx.Response:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport, base_url="http://testserver"
    ) as client:
        return await client.request(method, url, **kwargs)


def test_chat_returns_demo_answer_and_empty_sources() -> None:
    response = asyncio.run(
        _request("POST", "/api/chat", json={"message": "攻略方法を教えて"})
    )

    assert response.status_code == 200
    assert response.json() == {
        "answer": (
            "質問を受け付けました。現在はデモ応答です。"
            "Azure AI SearchとAzure OpenAIはまだ接続されていないため、"
            "攻略情報の検索やAIによる回答は行っていません。"
        ),
        "sources": [],
    }


def test_chat_rejects_empty_or_whitespace_messages() -> None:
    for message in ("", "   "):
        response = asyncio.run(
            _request("POST", "/api/chat", json={"message": message})
        )
        assert response.status_code == 422


def test_chat_rejects_messages_over_limit() -> None:
    response = asyncio.run(
        _request("POST", "/api/chat", json={"message": "a" * 4001})
    )

    assert response.status_code == 422


def test_chat_allows_frontend_origin_to_post() -> None:
    response = asyncio.run(
        _request(
            "OPTIONS",
            "/api/chat",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
            },
        )
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"
