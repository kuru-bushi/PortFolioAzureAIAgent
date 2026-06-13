# 要件定義 — Azure AI Agent ポートフォリオ

各ステップの目標・スコープ・完了条件を定義する。

---

## Step 1: 最小 RAG 構築 + 評価基盤

### 目標
Azure 上に最小構成の RAG パイプラインを構築し、品質を数値で計測できる状態にする。

### スコープ

| 項目 | 内容 |
|------|------|
| ドキュメントドメイン | 後で決定。初期はサンプル PDF（公開資料等）で動作確認 |
| インデックス | Azure AI Search（ベクター検索 + セマンティックランキング） |
| Embedding | Azure OpenAI text-embedding-ada-002 または text-embedding-3-small |
| 回答生成 | Azure OpenAI GPT-4o |
| チャンキング | 固定サイズ（chunk_size=512, overlap=50）でベースライン確立 |
| 評価指標 | Groundedness / Relevance / Coherence / Fluency（azure-ai-evaluation SDK） |

### RAG パイプライン構成

```
[PDF/ドキュメント]
    ↓ チャンキング + Embedding
[Azure AI Search インデックス]
    ↓ ベクター検索
[関連チャンク取得]
    ↓ プロンプト組み立て
[Azure OpenAI GPT-4o]
    ↓
[回答]
```

### 「分析できる状態」の定義
- 評価スクリプト（Python）で Q&A セットを流し込み、4指標をスコア出力できること
- メトリクスを JSON/CSV で保存できること（Step 2 との比較用ベースライン）

### 完了条件
- [ ] Azure AI Search インデックス作成・ドキュメント投入済み
- [ ] RAG パイプラインの Python スクリプトが動作する
- [ ] 評価スクリプトを実行するとメトリクスが出力される
- [ ] ベースラインメトリクスを `step1_rag/docs/baseline_metrics.json` に保存

---

## Step 2: 評価データ生成 + 改善サイクル

### 目標
評価データを用いて RAG の品質を測定・改善し、改善効果を数値で示す。

### スコープ

| 項目 | 内容 |
|------|------|
| 評価データ生成 | **Claude Code（VSCode拡張）** がドキュメントを読みQ&Aを生成・保存（APIキー不要） |
| 既存データ | 手動作成の Q&A セット（オプション）と合わせて使用可 |
| 改善対象 | チャンキング戦略・検索パラメータ・プロンプト・ハイブリッド検索 |
| サイクル数 | 最低 3 サイクル（評価 → 分析 → 改善 → 再評価） |

### 評価データ生成フロー（Claude Code 使用、APIキー不要）

```
[インデックス済みチャンク（テキストファイル）]
    ↓ Claude Code（VSCode 拡張）が読み込み
[Q&A ペアを対話的に生成 → JSON ファイルに保存]
    ↓
[評価データセット（JSON）]
    ↓ azure-ai-evaluation SDK（Python スクリプト）
[メトリクス計測]
```

- **Anthropic Console APIキーは不要**。Claude Code の認証をそのまま使う
- Claude Code が `step2_eval_cycle/eval_data.json` を直接生成・編集する

### 改善候補（サイクルごとに 1〜2 項目を変更）

| 改善項目 | 変更内容の例 |
|---------|------------|
| チャンキング | chunk_size・overlap を調整 |
| 検索パラメータ | top-k・スコア閾値を調整 |
| 検索方式 | ベクターのみ → ハイブリッド（ベクター + キーワード）へ |
| プロンプト | System prompt のフォーマット・コンテキスト提示方法を改善 |
| Reranking | セマンティックランカーの有効化 |

### 完了条件
- [ ] Claude Code が評価用 Q&A データセットを `step2_eval_cycle/eval_data.json` に生成
- [ ] 3 サイクル以上の改善を実施し、メトリクスが向上している
- [ ] 改善前後のメトリクス比較レポートを `step2_eval_cycle/docs/improvement_report.md` に保存

---

## Step 3: Web システムデプロイ + RAG 連携

### 目標
独自実装の Web フロントエンドを Azure にデプロイし、Step 1 の RAG と連携させる。

### スコープ

| 項目 | 内容 |
|------|------|
| フロントエンド | React または Next.js（独自実装） |
| バックエンド API | Python FastAPI → Azure Functions |
| RAG 連携 | Step 1 の Azure AI Search インデックスを再利用 |
| ホスティング | Azure Static Web Apps（フロント） + Azure Functions（API） |

### システム構成

```
[ユーザーブラウザ]
    ↓ HTTPS
[Azure Static Web Apps]
（React / Next.js）
    ↓ API リクエスト
[Azure Functions]
（Python FastAPI）
    ↓
[Azure AI Search]（Step 1 のインデックス）
    ↓
[Azure OpenAI GPT-4o]
    ↓
[回答をブラウザへ返却]
```

### デプロイフロー（ローカルビルド → Azure 展開）

```
1. ローカル開発・動作確認
   └ npm run dev（フロント） + func start（バックエンド）

2. ローカルビルド
   └ npm run build

3. Azure へデプロイ
   └ az staticwebapp deploy（または GitHub Actions）

4. 動作確認
   └ デプロイ URL でチャット動作・RAG 連携を確認
```

### 完了条件
- [ ] チャット UI がブラウザで動作する（質問入力 → 回答表示）
- [ ] バックエンド API が Step 1 の RAG パイプラインを呼び出す
- [ ] ローカルビルド → Azure デプロイの手順が `step3_web/docs/deploy.md` に記載されている
- [ ] デプロイ済みの Azure URL で動作確認済み

---

## 共通制約

| 項目 | 方針 |
|------|------|
| IaC | Azure Bicep でリソース定義（手動ポチポチ禁止） |
| 機密情報 | `.env` に記載、`.gitignore` で除外、`.env.example` を必ず用意 |
| コスト管理 | 検証完了後は不要リソースを停止・削除 |
| ブランチ | 各 Step のブランチで作業し、完了後に PR → main マージ |
