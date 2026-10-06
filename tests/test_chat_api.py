import asyncio

import httpx
import pytest

from backend.app.main import app


async def _request(method: str, url: str, **kwargs: object) -> httpx.Response:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport, base_url="http://testserver"
    ) as client:
        return await client.request(method, url, **kwargs)


@pytest.fixture(autouse=True)
def clear_azure_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in (
        "AZURE_SEARCH_ENDPOINT",
        "AZURE_SEARCH_INDEX",
        "AZURE_SEARCH_API_KEY",
        "AZURE_OPENAI_ENDPOINT",
        "AZURE_OPENAI_DEPLOYMENT",
        "AZURE_OPENAI_API_VERSION",
        "AZURE_OPENAI_API_KEY",
    ):
        monkeypatch.delenv(name, raising=False)


def test_chat_searches_local_faq_and_returns_source() -> None:
    response = asyncio.run(
        _request("POST", "/api/chat", json={"message": "VPNに接続できない"})
    )

    assert response.status_code == 200
    body = response.json()
    assert "VPN" in body["answer"]
    assert body["sources"][0]["title"] == "社外からVPNに接続できない"
    assert body["sources"][0]["source"] == "サンプル社内IT FAQ"


def test_chat_reports_when_no_faq_matches() -> None:
    response = asyncio.run(
        _request("POST", "/api/chat", json={"message": "有給休暇の申請方法"})
    )

    assert response.status_code == 200
    assert response.json()["sources"] == []
    assert "確認できません" in response.json()["answer"]


def test_chat_uses_azure_openai_only_with_retrieved_context(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from backend.app.services.azure_openai import AzureOpenAIService

    captured: dict[str, str] = {}

    def generate(self: object, question: str, context: str) -> str:
        captured["question"] = question
        captured["context"] = context
        return "根拠付きの生成回答"

    monkeypatch.setenv("AZURE_OPENAI_ENDPOINT", "https://example.openai.azure.com")
    monkeypatch.setenv("AZURE_OPENAI_DEPLOYMENT", "deployment")
    monkeypatch.setenv("AZURE_OPENAI_API_VERSION", "2024-10-21")
    monkeypatch.setenv("AZURE_OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(AzureOpenAIService, "generate_grounded_answer", generate)

    response = asyncio.run(
        _request("POST", "/api/chat", json={"message": "不審メールの報告方法"})
    )

    assert response.status_code == 200
    assert response.json()["answer"] == "根拠付きの生成回答"
    assert captured["question"] == "不審メールの報告方法"
    assert "不審なメール" in captured["context"]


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
