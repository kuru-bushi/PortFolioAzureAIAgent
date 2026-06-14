"""
Step 1 — RAG パイプライン
質問を受け取り、Azure AI Search で関連パッセージを検索し GPT-4o で回答する。

実行:
  python step1_rag/rag_pipeline.py "Who was Abraham Lincoln?"
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizedQuery
from azure.core.credentials import AzureKeyCredential

load_dotenv(Path(__file__).parent.parent / ".env")

SEARCH_ENDPOINT = os.environ["AZURE_SEARCH_ENDPOINT"]
SEARCH_KEY      = os.environ["AZURE_SEARCH_KEY"]
INDEX_NAME      = os.environ.get("AZURE_SEARCH_INDEX_NAME", "rag-index")
OPENAI_API_KEY  = os.environ["OPENAI_API_KEY"]

EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL      = "gpt-4o"
TOP_K           = 3

SYSTEM_PROMPT = """You are a helpful assistant that answers questions based only on the provided context.
If the answer cannot be found in the context, say "I don't know based on the provided information."
Always cite the context you used."""


def search(client: SearchClient, openai_client: OpenAI, question: str) -> list[dict]:
    embedding = openai_client.embeddings.create(
        model=EMBEDDING_MODEL, input=question
    ).data[0].embedding

    vector_query = VectorizedQuery(
        vector=embedding, k_nearest_neighbors=TOP_K, fields="content_vector"
    )
    results = client.search(search_text=None, vector_queries=[vector_query], select=["id", "content"])
    return [{"id": r["id"], "content": r["content"]} for r in results]


def generate(openai_client: OpenAI, question: str, contexts: list[dict]) -> str:
    context_text = "\n\n".join(
        f"[{i+1}] {c['content']}" for i, c in enumerate(contexts)
    )
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Context:\n{context_text}\n\nQuestion: {question}"},
    ]
    response = openai_client.chat.completions.create(
        model=CHAT_MODEL, messages=messages, temperature=0
    )
    return response.choices[0].message.content


def run(question: str) -> dict:
    credential = AzureKeyCredential(SEARCH_KEY)
    search_client = SearchClient(endpoint=SEARCH_ENDPOINT, index_name=INDEX_NAME, credential=credential)
    openai_client = OpenAI(api_key=OPENAI_API_KEY)

    contexts = search(search_client, openai_client, question)
    answer = generate(openai_client, question, contexts)

    return {"question": question, "answer": answer, "contexts": contexts}


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Was Abraham Lincoln the sixteenth President of the United States?"
    result = run(question)
    print(f"\nQ: {result['question']}")
    print(f"\nA: {result['answer']}")
    print(f"\n--- 検索されたパッセージ ({len(result['contexts'])}件) ---")
    for i, ctx in enumerate(result["contexts"]):
        print(f"[{i+1}] {ctx['content'][:120]}...")
