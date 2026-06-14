# 2026-06-14 Step1 RAGスクリプト追加・プッシュ

## 実施したこと

- `step1_rag/ingest.py`・`rag_pipeline.py`・`evaluate.py` を新規作成
- `step1_rag/requirements.txt` に `datasets` パッケージを追加
- `step1/rag-baseline` ブランチを初めてリモート（GitHub）にプッシュ

## 決定事項

- ダウンロード先が手順書に記載されているファイルはcommit対象外とするルールを確認
  - 今回の4ファイルは独自実装コードのためすべてcommit対象
- GitHubで別リポジトリ（`PortFoliotetestDify`）と混同していたことを確認・解消

## 次回やること

1. Azure OpenAI 承認確認（または `OPENAI_API_KEY` を `.env` に設定して代替）
2. `python step1_rag/ingest.py` でデータ投入
3. `python step1_rag/rag_pipeline.py "質問"` で動作確認
4. `python step1_rag/evaluate.py --num 50` でベースラインメトリクス取得
5. Step 1 完了後にPR → main マージ

## 確認できるURL

| 場所 | URL |
|------|-----|
| GitHubコード | https://github.com/kuru-bushi/PortFolioAzureAIAgent/tree/step1/rag-baseline |
| Azureポータル | https://portal.azure.com → リソースグループ `rg-portfolio-ai` |
| Azure AI Search | https://portfolio-aisearch-0613.search.windows.net |
