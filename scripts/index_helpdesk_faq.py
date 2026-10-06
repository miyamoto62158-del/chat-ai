import json
import os
from pathlib import Path

from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchField,
    SearchFieldDataType,
    SearchIndex,
    SearchableField,
    SimpleField,
)


ROOT = Path(__file__).resolve().parents[1]
FAQ_PATH = ROOT / "data" / "helpdesk_faq.json"
INDEX_NAME = os.getenv("AZURE_SEARCH_INDEX", "helpdesk-faq")


def main() -> None:
    endpoint = os.environ["AZURE_SEARCH_ENDPOINT"].rstrip("/")
    admin_key = os.environ["AZURE_SEARCH_ADMIN_KEY"]
    credential = AzureKeyCredential(admin_key)
    index_client = SearchIndexClient(endpoint, credential)
    index = SearchIndex(
        name=INDEX_NAME,
        fields=[
            SimpleField(
                name="id",
                type=SearchFieldDataType.String,
                key=True,
                filterable=True,
            ),
            SearchableField(
                name="title",
                type=SearchFieldDataType.String,
                analyzer_name="ja.microsoft",
            ),
            SearchableField(
                name="content",
                type=SearchFieldDataType.String,
                analyzer_name="ja.microsoft",
            ),
            SimpleField(
                name="category",
                type=SearchFieldDataType.String,
                filterable=True,
                facetable=True,
            ),
            SearchableField(name="source", type=SearchFieldDataType.String),
            SimpleField(name="source_url", type=SearchFieldDataType.String),
            SimpleField(name="updated_at", type=SearchFieldDataType.String),
        ],
    )
    index_client.create_or_update_index(index)

    documents = json.loads(FAQ_PATH.read_text(encoding="utf-8"))
    search_client = SearchClient(
        endpoint=endpoint,
        index_name=INDEX_NAME,
        credential=credential,
    )
    result = search_client.upload_documents(documents=documents)
    failed = [item for item in result if not item.succeeded]
    if failed:
        raise RuntimeError(
            f"Failed to upload {len(failed)} FAQ document(s): "
            + ", ".join(item.key for item in failed)
        )
    print(f"Uploaded {len(result)} FAQ document(s) to index '{INDEX_NAME}'.")


if __name__ == "__main__":
    main()
