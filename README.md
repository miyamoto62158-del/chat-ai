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
