from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_chat_returns_demo_answer_and_empty_sources() -> None:
    response = client.post("/api/chat", json={"message": "攻略方法を教えて"})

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
        response = client.post("/api/chat", json={"message": message})
        assert response.status_code == 422


def test_chat_rejects_messages_over_limit() -> None:
    response = client.post("/api/chat", json={"message": "a" * 4001})

    assert response.status_code == 422


def test_chat_allows_frontend_origin_to_post() -> None:
    response = client.options(
        "/api/chat",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"
