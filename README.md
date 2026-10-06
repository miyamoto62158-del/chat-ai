# 社内ITヘルプデスク・運用手順検索アシスタント

社内IT FAQや運用手順を検索し、取得した根拠と出典を示して回答するポートフォリオ用RAGアプリです。Next.js、FastAPI、Azure AI Search、Azure OpenAIを使います。

同梱FAQは架空組織向けに作成したサンプルです。実在企業の規程や手順ではありません。アプリへパスワード、認証コード、個人情報、機密情報を入力しないでください。

## 技術スタック

- Frontend: Next.js / React / TypeScript
- Backend: Python / FastAPI
- Search / RAG: Azure AI Search（未設定時は同梱FAQをローカル検索）
- LLM: Azure OpenAI Service（設定時のみ、検索で根拠が得られた質問を生成）
- Cloud: Microsoft Azure

## ローカルで起動する（Azure不要）

必要なもの: Node.js 20.9以降、npm、Python 3.10以降。

### Backend

リポジトリのルートで実行します。

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn app.main:app --app-dir backend --reload --port 8000
```

PowerShellの場合:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
uvicorn app.main:app --app-dir backend --reload --port 8000
```

Azure Searchの環境変数が未設定なら、`data/helpdesk_faq.json`に含まれる自作サンプルFAQを検索します。`/health`は <http://localhost:8000/health>、APIドキュメントは <http://localhost:8000/docs> です。

### Frontend

別のターミナルで実行します。

```bash
cd frontend
npm install
npm run dev
```

PowerShellでも同じコマンドです。チャット画面は <http://localhost:3000> です。

## Azure AI Searchを使う

作成済みAzure AI Searchサービスと`helpdesk-faq` indexへ同梱FAQを登録します。F0など、現在のサービスの価格レベル・制限・料金をAzure Portalで確認してください。

初回index作成とFAQ登録スクリプトには**Admin key**が必要です。キーはパスワード同様に扱い、ソースコード、チャット、GitHubへ貼らないでください。

### bash

```bash
export AZURE_SEARCH_ENDPOINT="https://<your-service>.search.windows.net"
export AZURE_SEARCH_INDEX="helpdesk-faq"
export AZURE_SEARCH_ADMIN_KEY="<admin-key>"
python scripts/index_helpdesk_faq.py
```

### PowerShell

```powershell
$env:AZURE_SEARCH_ENDPOINT = "https://<your-service>.search.windows.net"
$env:AZURE_SEARCH_INDEX = "helpdesk-faq"
$env:AZURE_SEARCH_ADMIN_KEY = "<admin-key>"
python scripts/index_helpdesk_faq.py
```

Index作成・文書登録後、Chat API実行環境にはAdmin keyではなく**Query key**を設定してBackendを再起動します。

```powershell
$env:AZURE_SEARCH_API_KEY = "<query-key>"
```

`AZURE_SEARCH_ENDPOINT`、`AZURE_SEARCH_INDEX`、`AZURE_SEARCH_API_KEY`の3つがすべて設定されるとAzure AI Searchを使用します。設定が途中だけの場合や、接続に失敗した場合はエラーとなり、ローカル検索へ黙って切り替えません。

Index schemaは`helpdesk-faq`用のタイトル・本文・分類・出典・更新日です。初期実装はキーワード検索です。Embeddingやvector searchはまだ利用しません。

## Azure OpenAI（任意）

Azure OpenAIはAzure AI Searchの検索結果に基づく回答生成にだけ使います。検索結果がない場合、Azure OpenAIは呼び出されません。モデルの利用条件と料金をPortalで確認し、リソースとdeploymentを準備してから設定してください。

### bash

```bash
export AZURE_OPENAI_ENDPOINT="https://<your-resource>.openai.azure.com/"
export AZURE_OPENAI_DEPLOYMENT="<your-deployment>"
export AZURE_OPENAI_API_VERSION="<supported-api-version>"
export AZURE_OPENAI_API_KEY="<api-key>"
```

### PowerShell

```powershell
$env:AZURE_OPENAI_ENDPOINT = "https://<your-resource>.openai.azure.com/"
$env:AZURE_OPENAI_DEPLOYMENT = "<your-deployment>"
$env:AZURE_OPENAI_API_VERSION = "<supported-api-version>"
$env:AZURE_OPENAI_API_KEY = "<api-key>"
```

任意のタイムアウト設定は`AZURE_OPENAI_TIMEOUT_SECONDS`（既定値30秒）です。APIキーはコードやGitへcommitせず、作業後は環境変数を削除するかターミナルを閉じてください。本番ではAzure Key Vault等の利用を検討します。

## Chat API

`POST http://localhost:8000/api/chat`

Request:

```json
{"message":"VPNに接続できないときは？"}
```

Responseには`answer`と`title`、`category`、`source`等を持つ`sources`が含まれます。質問は1〜4000文字です。該当FAQがなければ未確認と回答し、根拠のない生成をしません。

## Tests and checks

Backend:

```bash
pip install -r backend/requirements-dev.txt
python -m pytest
```

Frontend:

```bash
cd frontend
npm run lint
npm run build
```

## Project layout

```text
backend/       FastAPI app and Azure clients
data/          self-authored sample FAQ
docs/          project documents
docker/        Docker configuration (planned)
frontend/      Next.js app
scripts/       Azure AI Search index/ingestion scripts
tests/         backend API, retrieval, and service tests
```

FAQの内容を実在組織で使う場合は、その組織の責任者が承認した情報に置き換えてください。外部サイトの情報を使う場合は利用規約、著作権、robots.txt、API利用条件、再利用条件を確認します。robots.txtだけで再利用許可が得られるわけではありません。
