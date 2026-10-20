from unittest.mock import Mock

import pytest

from backend.app.services.helpdesk_search import (
    AzureSearchConfigurationError,
    AzureSearchSettings,
    HelpdeskSearchService,
)


def test_search_settings_are_optional_when_environment_is_empty() -> None:
    assert AzureSearchSettings.from_environment({}) is None


def test_search_settings_require_all_values_if_partially_configured() -> None:
    with pytest.raises(AzureSearchConfigurationError, match="AZURE_SEARCH_INDEX"):
        AzureSearchSettings.from_environment(
            {"AZURE_SEARCH_ENDPOINT": "https://example.search.windows.net"}
        )


def test_search_settings_require_https_endpoint() -> None:
    with pytest.raises(AzureSearchConfigurationError, match="HTTPS"):
        AzureSearchSettings.from_environment(
            {
                "AZURE_SEARCH_ENDPOINT": "http://example.search.windows.net",
                "AZURE_SEARCH_INDEX": "helpdesk-faq",
                "AZURE_SEARCH_API_KEY": "test-key",
            }
        )


def test_local_search_ranks_matching_faqs() -> None:
    results = HelpdeskSearchService().search("VPNに接続できない")

    assert results
    assert results[0]["id"] == "vpn-cannot-connect"


def test_local_search_returns_no_unrelated_faqs() -> None:
    assert HelpdeskSearchService().search("有給休暇の申請方法") == []


def test_azure_search_uses_faq_fields_and_top_k() -> None:
    search_client = Mock()
    search_client.search.return_value = [
        {
            "id": "vpn",
            "title": "VPN FAQ",
            "content": "VPN troubleshooting",
            "category": "ネットワーク",
            "source": "FAQ",
            "source_url": None,
            "updated_at": "2026-10-06",
        }
    ]
    settings = AzureSearchSettings.from_environment(
        {
            "AZURE_SEARCH_ENDPOINT": "https://example.search.windows.net",
            "AZURE_SEARCH_INDEX": "helpdesk-faq",
            "AZURE_SEARCH_API_KEY": "query-key",
        }
    )
    results = HelpdeskSearchService(settings=settings, client=search_client).search(
        "VPNに接続できない", top=2
    )

    assert results[0]["id"] == "vpn"
    search_client.search.assert_called_once_with(
        search_text="VPNに接続できない",
        search_fields=["title", "content"],
        select=[
            "id",
            "title",
            "category",
            "content",
            "source",
            "source_url",
            "updated_at",
        ],
        top=2,
    )
