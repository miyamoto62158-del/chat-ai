from unittest.mock import Mock, patch

import httpx
import pytest
from openai import APITimeoutError

from backend.app.services.azure_openai import (
    AzureOpenAIConfigurationError,
    AzureOpenAIRequestError,
    AzureOpenAIService,
    AzureOpenAISettings,
)


VALID_ENVIRONMENT = {
    "AZURE_OPENAI_ENDPOINT": "https://example.openai.azure.com/",
    "AZURE_OPENAI_DEPLOYMENT": "chat-deployment",
    "AZURE_OPENAI_API_VERSION": "2024-10-21",
    "AZURE_OPENAI_API_KEY": "test-key",
}


def test_settings_read_required_values_and_default_timeout() -> None:
    settings = AzureOpenAISettings.from_environment(VALID_ENVIRONMENT)

    assert settings.endpoint == "https://example.openai.azure.com"
    assert settings.deployment == "chat-deployment"
    assert settings.timeout_seconds == 30


def test_settings_reject_missing_values_without_exposing_credentials() -> None:
    with pytest.raises(AzureOpenAIConfigurationError) as error:
        AzureOpenAISettings.from_environment({})

    assert "AZURE_OPENAI_API_KEY" in str(error.value)
    assert "test-key" not in str(error.value)


@pytest.mark.parametrize(
    "endpoint",
    ["http://example.openai.azure.com", "not-a-url", "https://"],
)
def test_settings_require_https_endpoint(endpoint: str) -> None:
    environment = {**VALID_ENVIRONMENT, "AZURE_OPENAI_ENDPOINT": endpoint}

    with pytest.raises(AzureOpenAIConfigurationError):
        AzureOpenAISettings.from_environment(environment)


@pytest.mark.parametrize("timeout", ["0", "-1", "nan", "inf", "invalid"])
def test_settings_reject_non_positive_or_invalid_timeout(timeout: str) -> None:
    environment = {
        **VALID_ENVIRONMENT,
        "AZURE_OPENAI_TIMEOUT_SECONDS": timeout,
    }

    with pytest.raises(AzureOpenAIConfigurationError):
        AzureOpenAISettings.from_environment(environment)


def test_service_uses_deployment_and_passes_retrieved_context() -> None:
    client = Mock()
    client.chat.completions.create.return_value.choices = [
        Mock(message=Mock(content="根拠に基づく回答"))
    ]
    service = AzureOpenAIService(
        AzureOpenAISettings.from_environment(VALID_ENVIRONMENT), client=client
    )

    answer = service.generate_grounded_answer("攻略方法は？", "参照できる攻略情報")

    assert answer == "根拠に基づく回答"
    call = client.chat.completions.create.call_args.kwargs
    assert call["model"] == "chat-deployment"
    assert "参照できる攻略情報" in call["messages"][1]["content"]
    assert "提供された参考情報だけ" in call["messages"][0]["content"]


@pytest.mark.parametrize(
    ("question", "context"),
    [("", "context"), ("  ", "context"), ("question", ""), ("question", "  ")],
)
def test_service_requires_question_and_retrieved_context(
    question: str, context: str
) -> None:
    service = AzureOpenAIService(
        AzureOpenAISettings.from_environment(VALID_ENVIRONMENT), client=Mock()
    )

    with pytest.raises(ValueError):
        service.generate_grounded_answer(question, context)


def test_service_logs_and_wraps_sdk_failures(caplog: pytest.LogCaptureFixture) -> None:
    client = Mock()
    client.chat.completions.create.side_effect = APITimeoutError(
        request=httpx.Request("POST", "https://example.openai.azure.com")
    )
    service = AzureOpenAIService(
        AzureOpenAISettings.from_environment(VALID_ENVIRONMENT), client=client
    )

    with pytest.raises(AzureOpenAIRequestError, match="リクエストに失敗"):
        service.generate_grounded_answer("質問", "根拠")

    assert "APITimeoutError" in caplog.text
    assert "test-key" not in caplog.text


def test_service_rejects_empty_sdk_answer() -> None:
    client = Mock()
    client.chat.completions.create.return_value.choices = [
        Mock(message=Mock(content="  "))
    ]
    service = AzureOpenAIService(
        AzureOpenAISettings.from_environment(VALID_ENVIRONMENT), client=client
    )

    with pytest.raises(AzureOpenAIRequestError, match="回答を取得"):
        service.generate_grounded_answer("質問", "根拠")


def test_service_rejects_response_without_choices() -> None:
    client = Mock()
    client.chat.completions.create.return_value.choices = []
    service = AzureOpenAIService(
        AzureOpenAISettings.from_environment(VALID_ENVIRONMENT), client=client
    )

    with pytest.raises(AzureOpenAIRequestError, match="回答を取得"):
        service.generate_grounded_answer("質問", "根拠")


def test_service_configures_sdk_timeout_and_retries() -> None:
    settings = AzureOpenAISettings.from_environment(
        {**VALID_ENVIRONMENT, "AZURE_OPENAI_TIMEOUT_SECONDS": "12"}
    )

    with patch("backend.app.services.azure_openai.AzureOpenAI") as azure_client:
        AzureOpenAIService(settings)

    azure_client.assert_called_once_with(
        azure_endpoint=settings.endpoint,
        api_key=settings.api_key,
        api_version=settings.api_version,
        timeout=12,
        max_retries=0,
    )
