# 城プロ攻略チャット

御城プロジェクト：REの攻略情報を検索し、根拠と参照情報を添えて回答するWebアプリです。Azure AI Searchを使ったRAGを中心に、Next.js、FastAPI、Azure OpenAIで構成します。

## 技術スタック

- Frontend: Next.js / React / TypeScript
- Backend: Python / FastAPI
- RAG: Azure AI Search（今後実装）
- LLM: Azure OpenAI Service（今後実装）

## 開発環境

必要なもの: Node.js 20.9以降、npm、Python 3.9以降。

### Backend

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn app.main:app --app-dir backend --reload --port 8000
```

ヘルスチェック: <http://localhost:8000/health>

### Frontend

別のターミナルで実行します。

```bash
cd frontend
npm ci
npm run dev
```

アプリ: <http://localhost:3000>

Frontendは `NEXT_PUBLIC_API_BASE_URL` を使ってBackendの `/health` に接続します。未設定時は `http://localhost:8000` を使用します。Backendの許可Originは `BACKEND_CORS_ORIGINS` で設定でき、未設定時は `http://localhost:3000` です。ローカル設定の例は `.env.example` にあります。

### Azure OpenAI 設定

`backend/app/services/azure_openai.py` にAzure OpenAIクライアントを用意しています。`.env.example` は設定項目の見本です。Azureを使うときは、このファイルを `.env` にコピーし、`xxx` の値をAzure Portalに表示される実際の値へ置き換えてください。API versionも利用するAzureリソースでサポートされる値を指定してください。`.env` は自分のPCだけに保存し、GitHubへcommitしないでください。

- `AZURE_OPENAI_ENDPOINT`: Azure OpenAIリソースのHTTPS endpoint（例: `https://xxx.openai.azure.com/`）
- `AZURE_OPENAI_DEPLOYMENT`: 作成済みモデルdeployment名（例: `xxx`）
- `AZURE_OPENAI_API_VERSION`: リソースで利用するAPI version（例は見本。実際にサポートされる版を確認）
- `AZURE_OPENAI_API_KEY`: Azure Portalから取得したキー（例の `xxx` を実キーへ置き換える）
- `AZURE_OPENAI_TIMEOUT_SECONDS`: リクエストtimeout（既定値30秒）

`.env` の値は、Backend起動前に実行環境へexportしてください。例えばbashでは `set -a; source .env; set +a` を実行後、Uvicornを起動します。Azureリソース・deployment・有効な認証情報がない状態では、実接続は確認できません。

### Chat API

`POST http://localhost:8000/api/chat` に `{"message":"質問文"}` を送信すると、`answer` と `sources` を返します。質問は1〜4000文字です。現在のChat APIはデモ応答のままで、Azure AI Searchとの検索統合が完了するまではAzure OpenAIを単独で呼び出しません。これは検索根拠なしで攻略情報を断定しないためです。APIドキュメントは <http://localhost:8000/docs> で確認できます。

Backendのテストは仮想環境で以下を実行します。

```bash
pip install -r backend/requirements-dev.txt
python -m pytest
```

## ディレクトリ構成

```text
backend/       FastAPIアプリケーション
data/          ゲームデータ・RAGデータ（今後整備）
docs/          プロジェクト文書
docker/        Docker関連ファイル（今後整備）
frontend/      Next.jsアプリケーション
scripts/       開発用スクリプト（今後整備）
tests/         テスト
```

外部サイトの情報を取り込む場合は、著作権・利用規約・robots.txt・再利用条件を事前に確認します。秘密情報はソースコードやGitに含めず、`.env` 等で管理してください。
