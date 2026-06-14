"""
Step 1 — データ投入スクリプト
rag-mini-wikipedia の 3,200 パッセージを Azure AI Search にインデックスする。

実行:
  source step1_rag/.venv/bin/activate
  python step1_rag/ingest.py
"""
import os
import json
import time
from pathlib import Path
from dotenv import load_dotenv
from datasets import load_dataset
from openai import OpenAI
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SimpleField,
    SearchableField,
    SearchFieldDataType,
    VectorSearch,
    HnswAlgorithmConfiguration,
    VectorSearchProfile,
    SearchField,
)
from azure.core.credentials import AzureKeyCredential

load_dotenv(Path(__file__).parent.parent / ".env")

SEARCH_ENDPOINT = os.environ["AZURE_SEARCH_ENDPOINT"]
SEARCH_KEY      = os.environ["AZURE_SEARCH_KEY"]
INDEX_NAME      = os.environ.get("AZURE_SEARCH_INDEX_NAME", "rag-index")
OPENAI_API_KEY  = os.environ["OPENAI_API_KEY"]

EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIM   = 1536
BATCH_SIZE      = 100


def create_index(index_client: SearchIndexClient) -> None:
    fields = [
        SimpleField(name="id", type=SearchFieldDataType.String, key=True),
        SearchableField(name="content", type=SearchFieldDataType.String),
        SearchField(
            name="content_vector",
            type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
            searchable=True,
            vector_search_dimensions=EMBEDDING_DIM,
            vector_search_profile_name="hnsw-profile",
        ),
    ]
    vector_search = VectorSearch(
        algorithms=[HnswAlgorithmConfiguration(name="hnsw-algo")],
        profiles=[VectorSearchProfile(name="hnsw-profile", algorithm_configuration_name="hnsw-algo")],
    )
    index = SearchIndex(name=INDEX_NAME, fields=fields, vector_search=vector_search)
    index_client.create_or_update_index(index)
    print(f"インデックス '{INDEX_NAME}' を作成/更新しました")


def embed_texts(client: OpenAI, texts: list[str]) -> list[list[float]]:
    response = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
    return [item.embedding for item in response.data]


def main() -> None:
    credential = AzureKeyCredential(SEARCH_KEY)
    index_client = SearchIndexClient(endpoint=SEARCH_ENDPOINT, credential=credential)
    search_client = SearchClient(endpoint=SEARCH_ENDPOINT, index_name=INDEX_NAME, credential=credential)
    openai_client = OpenAI(api_key=OPENAI_API_KEY)

    create_index(index_client)

    print("rag-mini-wikipedia を読み込み中...")
    dataset = load_dataset("rag-datasets/rag-mini-wikipedia", "text-corpus", split="passages")
    passages = [{"id": str(row["id"]), "content": row["passage"]} for row in dataset]
    print(f"  {len(passages)} 件のパッセージを取得")

    total = 0
    for i in range(0, len(passages), BATCH_SIZE):
        batch = passages[i : i + BATCH_SIZE]
        texts = [p["content"] for p in batch]

        vectors = embed_texts(openai_client, texts)

        docs = [
            {"id": p["id"], "content": p["content"], "content_vector": v}
            for p, v in zip(batch, vectors)
        ]
        search_client.upload_documents(documents=docs)
        total += len(batch)
        print(f"  投入済み: {total}/{len(passages)}")
        time.sleep(0.3)  # レート制限対策

    print(f"\n完了: {total} 件を '{INDEX_NAME}' にインデックスしました")


if __name__ == "__main__":
    main()
