# Azure AI Agent ポートフォリオ — プロジェクトルール

## プロジェクト概要

Azure 上で AI エージェントを構築・評価・改善する学習プロジェクト。
他の開発者が似たことをやっており、流用できそうなことは流用する。

詳細ログ・ルールは `docs/` を参照。

---

## 学習ステップとブランチ

| Step | 内容 | ブランチ |
|------|------|---------|
| 1 | RAG 構築 + エージェント精度評価・改善 | `step1/rag-baseline` |
| 2 | Claude で評価データ自動生成 → 改善サイクル × 3回 | `step2/eval-cycle` |
| 3 | Web フロントエンド + Azure 連携 | `step3/web-integration` |

- `main` は常にクリーンに保つ。直接コミットしない。
- 完了後は PR を出してからマージする。

---

## イシュー管理

GitHub Issues を使用する (`kuru-bushi/PortFolioAzureAIAgent`)。
`gh` CLI: `brew install gh && gh auth login`
詳細ルール → [`docs/rules.md`](docs/rules.md)

---

## ドキュメント構成

```
docs/
  setup-log.md   # 時系列セットアップログ（ナレッジ）
  rules.md       # 運用ルール（「〇〇のときは〇〇する」）
step1_rag/
  docs/          # Step 1 固有のドキュメント
step2_eval_cycle/
  docs/          # Step 2 固有のドキュメント
step3_web/
  docs/          # Step 3 固有のドキュメント
```

設計変更・ルール変更は必ず対応するドキュメントに追記する。
CLAUDE.md が長くなった場合はフォルダ別ドキュメントへ移動する。

---

## 主要 Azure テンプレート

- RAG: `azure-samples/azure-search-openai-demo`
- 評価: `azure-ai-evaluation` SDK
- IaC: Azure Bicep

全テンプレート一覧 → [`docs/setup-log.md`](docs/setup-log.md)

---

## 画像読み込みルール

グローバルルール (`~/CLAUDE.md`) に従い、ユーザーから明示的に指示された場合のみ Read ツールで画像を読み込む。
