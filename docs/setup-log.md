# セットアップログ — Azure AI Agent ポートフォリオ

プロジェクトで行った設定・決定事項を時系列で記録するナレッジドキュメント。
Azure プロジェクトの横展開・再現に活用する。

---

## 2026-06-13

### [1] リポジトリ初期化
- GitHub リポジトリ `kuru-bushi/PortFolioAzureAIAgent` を作成
- Initial commit (README.md のみ)
- ブランチ: `main`

### [2] プロジェクト方針の決定
- **目的**: Azure 上で AI エージェントを構築・評価・改善する学習プロジェクト
- **方針**: 手間を最小化。公式テンプレートを優先的に使用する

#### 学習ステップ定義
| Step | 内容 | ブランチ |
|------|------|---------|
| 1 | Azure テンプレートで RAG 構築 + エージェント精度評価・改善 | `step1/rag-baseline` |
| 2 | Claude で評価データ自動生成 → 評価改善サイクル × 3回 | `step2/eval-cycle` |
| 3 | Web フロントエンド導入 + Azure バックエンド連携 | `step3/web-integration` |

#### 採用 Azure テンプレート・サービス
| 用途 | 選定サービス / テンプレート |
|------|---------------------------|
| RAG パイプライン | `azure-samples/azure-search-openai-demo` |
| ベクター検索 | Azure AI Search |
| LLM | Azure OpenAI Service (GPT-4o) |
| 評価 | Azure AI Evaluation SDK (`azure-ai-evaluation`) |
| オーケストレーション | Prompt Flow (Azure AI Foundry) |
| Web (Step 3) | Azure Static Web Apps + Azure Functions |
| IaC | Azure Bicep |

### [3] CLAUDE.md 作成
- プロジェクトルール・ブランチ戦略・テンプレート方針・MCP ルールを記載
- `CLAUDE.md` をリポジトリルートに配置

### [4] ドキュメント構成の整備
- `docs/` フォルダをプロジェクトルートに作成
- `docs/setup-log.md`: 本ファイル（時系列ナレッジログ）
- `docs/rules.md`: 運用ルール（「〇〇のときは〇〇する」形式）
- CLAUDE.md をスリム化し、詳細は各 docs ファイルへ委譲
- **ルール変更**: イシュー管理を Linear MCP → GitHub Issues に変更

#### イシュー管理の決定経緯
- リポジトリが GitHub 上にあるため GitHub Issues を使用する
- `gh` CLI（未インストール）または GitHub Web UI で管理
- `gh` CLI のインストール推奨: `brew install gh && gh auth login`
- Claude は `gh` CLI を使ってイシューの作成・更新を行う

---

### [5] プロジェクト方針の文言変更
- **変更前**: 「手間を最小限にしながら動作確認できることを最優先とする」
- **変更後**: 「他の開発者が似たことをやっており、流用できそうなことは流用する」
- **理由**: 類似実装の流用を明示する方針に変更。コード・テンプレート・設計ともに先行事例を積極的に参照する姿勢を示す

### [6] Azure MCP Server 調査・方針決定
- **方式**: ローカルサブプロセス型（専用アプリ不要、Claude Desktop / VS Code から使用）
- **仕組み**: Claude → Azure MCP Server（ローカル起動） → Azure HTTPS。Anthropic サーバーには Azure 情報が届かない
- **設定**: `.mcpb` ファイルを Claude Desktop にドラッグ＆ドロップするだけ（2026年時点）
- **VS Code 2026**: Azure MCP Server がビルトイン統合済み
- **このプロジェクトでの使い分け**: リソース作成は `az cli` + Bicep が主体。MCP はリソース確認・デバッグの補助に使う
- 詳細ルール → `docs/rules.md` の「MCP 活用ルール」セクション

### [7] Step 1 ブランチ + Python 環境の整備
- ブランチ `step1/rag-baseline` を作成
- `step1_rag/requirements.txt` を作成（Python 3.13 仮想環境用）
- `step1_rag/.venv/` に仮想環境を作成し、全パッケージをインストール済み
- `.gitignore` を追加（`.venv/`・`.env`・`__pycache__/` 等を除外）
- **注意**: `azure-openai` というパッケージは存在しない。Azure OpenAI は `openai` パッケージで対応（`AzureOpenAI` クライアントを使用）

#### インストール済み主要パッケージ
| パッケージ | バージョン | 用途 |
|-----------|-----------|------|
| `azure-search-documents` | 12.0.0 | Azure AI Search |
| `openai` | 2.41.1 | Azure OpenAI Service |
| `azure-identity` | 1.25.3 | 認証（Managed Identity等） |
| `azure-ai-evaluation` | 1.17.0 | エージェント評価 |
| `azure-ai-projects` | 2.2.0 | Azure AI Foundry |
| `promptflow` / `promptflow-azure` | 1.18.5 | Prompt Flow |
| `azure-storage-blob` | 12.30.0 | Blob Storage |
| `azure-ai-documentintelligence` | 1.0.2 | ドキュメント解析 |

### [8] VSCode 連携設定 + 開発ツールインストール

#### インストール済みツール
| ツール | バージョン | コマンド |
|--------|-----------|---------|
| Azure CLI | 2.87.0 | `/opt/homebrew/bin/az` |
| Azure Functions Core Tools | 4.12.0 | `/opt/homebrew/bin/func` |

- **注意**: `az` / `func` はシェル起動時に PATH が通っていない場合がある。フルパスで実行するか `~/.zshrc` に `/opt/homebrew/bin` を追加する
- `brew trust azure/functions` を実行してから azure-functions-core-tools@4 をインストール（信頼されていないタップのため）

#### インストール済み VSCode 拡張機能
| 拡張機能 | 用途 |
|---------|------|
| ms-azuretools.vscode-azurefunctions | Azure Functions ローカル開発・デプロイ |
| ms-azuretools.vscode-azurestaticwebapps | Static Web Apps デプロイ（Step 3） |
| ms-azuretools.vscode-bicep | Bicep IaC 編集・検証 |
| humao.rest-client | API テスト（.http ファイル） |

#### 作成した VSCode 設定ファイル
- `.vscode/settings.json`: Python インタープリタ・フォーマット・除外設定
- `.vscode/extensions.json`: 推奨拡張機能一覧
- `.vscode/launch.json`: Step1 RAG・評価スクリプトのデバッグ設定

### [9] Azure リソース作成 + 接続確認

#### 作成済みリソース（japaneast）
| リソース | 名前 | 状態 |
|---------|------|------|
| リソースグループ | `rg-portfolio-ai` | Succeeded |
| Azure AI Search | `portfolio-aisearch-0613` | running（Free tier） |

- エンドポイント: `https://portfolio-aisearch-0613.search.windows.net`
- キー・Subscription ID は `.env` に記載済み（`.gitignore` 除外）

#### 動作確認結果（`step1_rag/check_env.py`）
| 項目 | 状態 |
|------|------|
| 全 Python パッケージ | ✅ OK |
| AZURE_SUBSCRIPTION_ID | ✅ 設定済み |
| AZURE_SEARCH_ENDPOINT / KEY | ✅ 設定済み |
| Azure AI Search 接続 | ✅ 接続成功（インデックス 0件） |
| ANTHROPIC_API_KEY | ✅ 不要（Claude Code VSCode拡張を使う方式に変更） |
| Azure OpenAI | ❌ 申請中（承認後に設定） |

#### 未解決事項
- Azure OpenAI 承認待ち。承認後に `AZURE_OPENAI_ENDPOINT` / `AZURE_OPENAI_KEY` を `.env` に設定
- それまでの代替: `OPENAI_API_KEY`（OpenAI.com）を `.env` に設定すれば LLM 部分が動く
- ANTHROPIC_API_KEY は不要（Step 2 は Claude Code VSCode拡張を使う方式に変更済み）

### [10] Step 2 設計変更 — Claude 利用方式を変更
- **変更前**: Python スクリプトが Anthropic Console API キーを使って自動生成
- **変更後**: Claude Code（VSCode 拡張）が対話的にドキュメントを読んで Q&A を生成・保存
- **理由**: Anthropic Console の API キーが不要になる。Claude Code の認証をそのまま流用
- `docs/requirements.md` の Step 2 セクションを更新済み

### [11] Step 1〜3 要件定義
- `docs/requirements.md` を新規作成し、3ステップの要件・完了条件を定義
- **Step 1**: 最小 RAG（Azure AI Search + GPT-4o）+ 評価基盤（azure-ai-evaluation）
- **Step 2**: Claude による評価データ自動生成 + 3サイクル改善
- **Step 3**: React/Next.js 独自実装フロント + Azure Functions バックエンド、ローカルビルド → Azure デプロイ
- ドキュメントドメインは Step 1 開始時に決定する

---

## ログの追記ルール

- 設定変更・設計決定・ツール追加を行ったら本ファイルに日付付きで追記する
- 「なぜそうしたか」の理由も一行添える
- 各ステップ開始時に対応するサブセクションを追加する
