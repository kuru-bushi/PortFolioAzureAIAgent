"""
環境・接続の動作確認スクリプト。
.env をルートに配置してから実行: python step1_rag/check_env.py
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

results = []

def check(label: str, ok: bool, detail: str = ""):
    status = "OK" if ok else "NG"
    results.append((status, label, detail))
    print(f"  [{status}] {label}" + (f" — {detail}" if detail else ""))


print("\n=== 1. Python パッケージ ===")
packages = [
    "azure.search.documents",
    "azure.identity",
    "openai",
    "azure.ai.evaluation",
    "promptflow",
    "anthropic",
]
for pkg in packages:
    try:
        __import__(pkg.replace("-", "_"))
        check(pkg, True)
    except ImportError as e:
        check(pkg, False, str(e))

print("\n=== 2. 環境変数 ===")
required_vars = [
    "AZURE_SUBSCRIPTION_ID",
    "AZURE_SEARCH_ENDPOINT",
    "AZURE_SEARCH_KEY",
    "OPENAI_API_KEY",  # Azure OpenAI 承認前の代替 LLM
]
optional_vars = [
    "AZURE_OPENAI_ENDPOINT",
    "AZURE_OPENAI_KEY",
    "ANTHROPIC_API_KEY",  # Step2はClaude Code VSCode拡張で対応するため不要
]
for var in required_vars:
    val = os.getenv(var, "")
    check(var, bool(val), "設定済み" if val else "未設定 — .env に追加してください")
for var in optional_vars:
    val = os.getenv(var, "")
    check(f"{var} (optional)", bool(val), "設定済み" if val else "未設定")

print("\n=== 3. Azure AI Search 接続 ===")
try:
    from azure.search.documents.indexes import SearchIndexClient
    from azure.core.credentials import AzureKeyCredential

    endpoint = os.getenv("AZURE_SEARCH_ENDPOINT", "")
    key = os.getenv("AZURE_SEARCH_KEY", "")
    if endpoint and key:
        client = SearchIndexClient(endpoint=endpoint, credential=AzureKeyCredential(key))
        indexes = list(client.list_index_names())
        check("Azure AI Search 接続", True, f"インデックス数: {len(indexes)}")
    else:
        check("Azure AI Search 接続", False, "AZURE_SEARCH_ENDPOINT / AZURE_SEARCH_KEY が未設定")
except Exception as e:
    check("Azure AI Search 接続", False, str(e))

print("\n=== 4. Anthropic API (optional / Step2はClaude Code VSCode拡張で代替) ===")
try:
    import anthropic
    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    if api_key:
        client = anthropic.Anthropic(api_key=api_key)
        msg = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=10,
            messages=[{"role": "user", "content": "hi"}],
        )
        check("Anthropic API (optional)", True, "レスポンス確認 OK")
    else:
        check("Anthropic API (optional)", False, "未設定 — Step2はClaude Code VSCode拡張で代替")
except Exception as e:
    check("Anthropic API (optional)", False, str(e))

print("\n=== 5. Azure OpenAI (optional) ===")
try:
    from openai import AzureOpenAI
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    key = os.getenv("AZURE_OPENAI_KEY", "")
    if endpoint and key:
        client = AzureOpenAI(
            azure_endpoint=endpoint,
            api_key=key,
            api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-01"),
        )
        models = client.models.list()
        check("Azure OpenAI 接続 (optional)", True, "接続 OK")
    else:
        check("Azure OpenAI 接続 (optional)", False, "未設定（申請中の場合はスキップ可）")
except Exception as e:
    check("Azure OpenAI 接続 (optional)", False, str(e))

# サマリー
ng = [r for r in results if r[0] == "NG"]
print(f"\n{'='*40}")
print(f"結果: {len(results) - len(ng)}/{len(results)} 項目 OK")
if ng:
    print("要対応:")
    for _, label, detail in ng:
        print(f"  - {label}: {detail}")
sys.exit(0 if not [r for r in ng if "(optional)" not in r[1]] else 1)
