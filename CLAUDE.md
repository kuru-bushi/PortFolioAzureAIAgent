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

## セッション保存ルール

会話セッションのサマリーはこのリポジトリの `sessions/` フォルダに保存する。

### フォルダ構成

```
sessions/
  setup/    # 環境構築・Azureリソース設定・初期セットアップ
  step1/    # RAG構築・インデックス投入・評価スクリプト関連
  step2/    # 評価データ生成・改善サイクル関連
  step3/    # Webフロント・Azure Functions・デプロイ関連
```

### ファイル命名規則

`YYYY-MM-DD_<内容の概要>.md`（例: `2026-06-15_ingest-and-evaluate.md`）

### 保存タイミング・内容

| 状況 | 対応 |
|------|------|
| セッション終了時または区切りの良いタイミング | 該当ステップの `sessions/<フォルダ>/` にサマリーを保存する |
| 保存内容 | 実施したこと・決定事項・次回やること・ハマったポイント |
| セッションファイルはコミット対象 | `git add sessions/` してコミットする |

---

## 画像読み込みルール

グローバルルール (`~/CLAUDE.md`) に従い、ユーザーから明示的に指示された場合のみ Read ツールで画像を読み込む。
