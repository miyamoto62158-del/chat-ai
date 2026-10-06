import json
import logging
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import urlparse

from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import AzureError
from azure.search.documents import SearchClient


logger = logging.getLogger(__name__)
FAQ_PATH = Path(__file__).resolve().parents[3] / "data" / "helpdesk_faq.json"


class AzureSearchConfigurationError(ValueError):
    pass


class HelpdeskSearchError(RuntimeError):
    pass


@dataclass(frozen=True)
class AzureSearchSettings:
    endpoint: str
    index_name: str
    api_key: str

    @classmethod
    def from_environment(
        cls, environment: Mapping[str, str] | None = None
    ) -> "AzureSearchSettings | None":
        values = os.environ if environment is None else environment
        setting_names = (
            "AZURE_SEARCH_ENDPOINT",
            "AZURE_SEARCH_INDEX",
            "AZURE_SEARCH_API_KEY",
        )
        configured = any(values.get(name, "").strip() for name in setting_names)
        if not configured:
            return None

        missing = [
            name for name in setting_names if not values.get(name, "").strip()
        ]
        if missing:
            raise AzureSearchConfigurationError(
                f"Required Azure AI Search settings are missing: {', '.join(missing)}"
            )

        endpoint = values["AZURE_SEARCH_ENDPOINT"].strip()
        parsed_endpoint = urlparse(endpoint)
        if parsed_endpoint.scheme != "https" or not parsed_endpoint.netloc:
            raise AzureSearchConfigurationError(
                "AZURE_SEARCH_ENDPOINT must be an HTTPS URL"
            )

        return cls(
            endpoint=endpoint.rstrip("/"),
            index_name=values["AZURE_SEARCH_INDEX"].strip(),
            api_key=values["AZURE_SEARCH_API_KEY"].strip(),
        )


def _japanese_terms(text: str) -> set[str]:
    terms: set[str] = set()
    for token in re.findall(r"[a-zA-Z0-9]+|[ぁ-んァ-ヶー一-龠々]{2,}", text.lower()):
        if re.fullmatch(r"[ぁ-んァ-ヶー一-龠々]+", token):
            if len(token) < 3:
                terms.add(token)
            else:
                terms.update(token[index : index + 3] for index in range(len(token) - 2))
        else:
            terms.add(token)
    return terms


class HelpdeskSearchService:
    def __init__(
        self,
        settings: AzureSearchSettings | None = None,
        client: Any | None = None,
        faq_path: Path = FAQ_PATH,
    ) -> None:
        self._settings = settings
        self._client = client
        self._faq_path = faq_path

    def search(self, question: str, top: int = 3) -> list[dict[str, Any]]:
        if not question.strip():
            raise ValueError("Question must not be blank")
        if self._settings is not None:
            return self._search_azure(question, top)
        return self._search_local(question, top)

    def _search_azure(self, question: str, top: int) -> list[dict[str, Any]]:
        client = self._client or SearchClient(
            endpoint=self._settings.endpoint,
            index_name=self._settings.index_name,
            credential=AzureKeyCredential(self._settings.api_key),
        )
        try:
            results = client.search(
                search_text=question,
                search_fields=["title", "content"],
                select=["id", "title", "category", "content", "source", "source_url", "updated_at"],
                top=top,
            )
            return [dict(result) for result in results]
        except AzureError as error:
            logger.warning("Azure AI Search request failed (%s)", type(error).__name__)
            raise HelpdeskSearchError(
                "Azure AI Searchで検索できませんでした"
            ) from error

    def _search_local(self, question: str, top: int) -> list[dict[str, Any]]:
        documents = json.loads(self._faq_path.read_text(encoding="utf-8"))
        query_terms = _japanese_terms(question)
        ranked: list[tuple[int, dict[str, Any]]] = []
        for document in documents:
            title_terms = _japanese_terms(document["title"])
            content_terms = _japanese_terms(document["content"])
            score = len(query_terms & title_terms) * 3 + len(query_terms & content_terms)
            if score:
                ranked.append((score, document))
        ranked.sort(key=lambda item: item[0], reverse=True)
        return [document for _, document in ranked[:top]]
