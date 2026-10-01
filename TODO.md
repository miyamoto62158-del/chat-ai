# 城プロ攻略チャット TODO

## Status

* [ ] MVP完成
* [ ] RAG完成
* [ ] 攻略チャット完成
* [ ] 編成推薦完成
* [ ] AI Agent完成
* [ ] Azureデプロイ完成
* [ ] CI/CD完成
* [ ] RAG評価完成
* [ ] ポートフォリオ公開準備完了

---

# Phase 0：プロジェクト準備

## 0-1 Repository確認

* [x] リポジトリ構成を確認
* [x] PROJECT_SPEC.mdを確認
* [x] AGENTS.mdを確認
* [x] TODO.mdを確認
* [x] Git状態を確認
* [x] 開発環境の起動を確認

Next.jsとFastAPIの起動、およびBackend health endpointへの接続を確認済み。

完了条件：

* プロジェクト構成を説明できる
* 開発環境を起動できる

---

## 0-2 基本フォルダ構成

想定：

```text
shiropro-ai/
├─ frontend/
├─ backend/
├─ data/
├─ scripts/
├─ tests/
├─ docs/
├─ docker/
├─ .env.example
├─ .gitignore
├─ AGENTS.md
├─ PROJECT_SPEC.md
├─ TODO.md
└─ README.md
```

* [x] フォルダ構成作成
* [x] `.gitignore`作成
* [x] `.env.example`作成
* [x] README初期作成

---

# Phase 1：Frontend

## 1-1 Next.js

* [x] Next.jsプロジェクト作成
* [x] TypeScript設定
* [x] ESLint設定
* [x] 起動確認

完了条件：

ブラウザからNext.jsの画面を表示できる。

---

## 1-2 Chat UI

* [x] チャット画面作成
* [x] ユーザー入力欄
* [x] 送信ボタン
* [x] AI回答表示
* [x] Loading表示
* [x] Error表示

完了条件：

ダミー回答でチャットUIを動作させられる。

---

# Phase 2：Backend

## 2-1 FastAPI

* [x] FastAPIプロジェクト作成
* [x] `/health`作成
* [x] 起動確認
* [x] CORS設定

完了条件：

FrontendからBackendへアクセスできる。

---

## 2-2 Chat API

Endpoint：

```text
POST /api/chat
```

Request例：

```json
{
  "message": "このステージを攻略するには？"
}
```

* [x] Request schema
* [x] Response schema
* [x] API実装
* [x] エラー処理
* [x] API test

---

# Phase 3：Azure OpenAI

## 3-1 Azure設定

* [ ] Azure OpenAI利用環境準備
* [ ] Endpoint設定
* [ ] Deployment設定
* [ ] API認証設定

秘密情報はコードに書かない。

接続先のAzureリソース・deployment・APIキーは未提供のため、実環境の準備と接続確認は未完了。環境変数の設定方法はREADME.mdを参照。

---

## 3-2 LLM接続

* [x] Azure OpenAI client作成
* [ ] Chat APIから呼び出す（Azure AI SearchとのRAG統合後に実施）
* [x] エラー処理
* [x] Timeout処理
* [x] ログ確認

完了条件：

ユーザーの質問にAzure OpenAIが回答できる。

---

# Phase 4：RAG

## 4-1 データ設計

対象：

* [ ] 城娘
* [ ] ステージ
* [ ] 敵
* [ ] 武器
* [ ] 施設
* [ ] 攻略情報
* [ ] 初心者向け情報

---

## 4-2 データ収集方法決定

* [ ] 利用可能なデータソース確認
* [ ] 利用規約確認
* [ ] robots.txt確認
* [ ] 著作権確認
* [ ] API利用条件確認

問題のあるデータ収集方法は採用しない。

---

## 4-3 データ前処理

* [ ] Text extraction
* [ ] 不要文字除去
* [ ] データ正規化
* [ ] Metadata設計
* [ ] Chunk設計

Metadata例：

```text
title
category
character_id
stage_id
source
source_url
updated_at
```

---

# Phase 5：Azure AI Search

## 5-1 Search Service

* [ ] Azure AI Search作成
* [ ] Index設計
* [ ] Field設計
* [ ] Search設定

---

## 5-2 Embedding

* [ ] Embedding方式決定
* [ ] Embedding生成
* [ ] Vector field設定
* [ ] データ登録

---

## 5-3 Retrieval

* [ ] Keyword search
* [ ] Vector search
* [ ] Hybrid search検討
* [ ] Top-K設定
* [ ] Retrieval結果確認

完了条件：

質問に対して関連する攻略情報を取得できる。

---

# Phase 6：RAG回答

## 6-1 Prompt設計

* [ ] System prompt
* [ ] Retrieved context挿入
* [ ] Groundingルール
* [ ] 「情報がない場合」の処理
* [ ] 情報源表示

---

## 6-2 Chat APIとRAG統合

基本：

```text
User
 ↓
FastAPI
 ↓
Azure AI Search
 ↓
Relevant Documents
 ↓
Azure OpenAI
 ↓
Answer + Sources
```

* [ ] RAG統合
* [ ] Context length対策
* [ ] Error handling
* [ ] Source metadata返却

---

# Phase 7：情報源表示

* [ ] Source title
* [ ] Source URL
* [ ] Source category
* [ ] Updated date
* [ ] UI表示

回答例：

```text
回答：

このステージでは……

参考情報：
・○○攻略情報
・○○ステージ情報
```

---

# Phase 8：ゲームデータ検索

## 8-1 城娘検索

API：

```text
GET /api/characters
GET /api/characters/{id}
```

* [ ] 城娘一覧
* [ ] 名前検索
* [ ] レアリティ検索
* [ ] 武器種検索
* [ ] 属性検索
* [ ] 詳細表示

---

## 8-2 ステージ検索

API：

```text
GET /api/stages
```

* [ ] ステージ一覧
* [ ] ステージ検索
* [ ] 難易度検索
* [ ] 敵情報
* [ ] 攻略情報

---

# Phase 9：編成推薦

API：

```text
POST /api/recommend-party
```

入力例：

```json
{
  "stage_id": "example",
  "character_ids": [
    "character_001",
    "character_002"
  ]
}
```

* [ ] 手持ち城娘入力
* [ ] 条件検索
* [ ] 候補抽出
* [ ] 編成ロジック
* [ ] LLMによる説明

重要：

LLMだけで編成を決定しない。

---

# Phase 10：AI Agent

## Tools

* [ ] search_rag
* [ ] search_character
* [ ] search_stage
* [ ] search_enemy
* [ ] search_weapon
* [ ] search_strategy
* [ ] get_user_characters
* [ ] recommend_party

---

## Agent Flow

```text
User
 ↓
Agent
 ↓
必要なToolを判断
 ↓
Tool実行
 ↓
結果取得
 ↓
必要なら追加Tool
 ↓
Azure OpenAI
 ↓
回答
```

* [ ] Tool schema
* [ ] Tool execution
* [ ] Error handling
* [ ] Tool結果の検証
* [ ] Agent test

---

# Phase 11：Docker

* [ ] Frontend Dockerfile
* [ ] Backend Dockerfile
* [ ] docker-compose
* [ ] 環境変数設定
* [ ] Docker起動確認

完了条件：

新しい環境でもDockerからアプリを起動できる。

---

# Phase 12：Azure Deployment

* [ ] Azure構成決定
* [ ] Frontend deployment
* [ ] Backend deployment
* [ ] Azure OpenAI接続
* [ ] Azure AI Search接続
* [ ] Environment variables
* [ ] Key Vault検討
* [ ] HTTPS
* [ ] Production test

---

# Phase 13：CI/CD

* [ ] GitHub Actions
* [ ] lint
* [ ] type check
* [ ] unit test
* [ ] build
* [ ] deployment

基本：

```text
GitHub
 ↓
Pull Request
 ↓
Tests
 ↓
Build
 ↓
Deploy
```

---

# Phase 14：Testing

## Backend

* [ ] Unit test
* [ ] API test
* [ ] Error test

## Frontend

* [ ] Build test
* [ ] Type check
* [ ] UI basic test

## RAG

* [ ] Retrieval test
* [ ] Relevant document test
* [ ] Groundedness test
* [ ] Hallucination test

---

# Phase 15：RAG Evaluation

テスト質問を最低10問作る。

可能なら30問程度まで増やす。

例：

```text
1. ○○ステージの攻略方法は？
2. ○○におすすめの城娘は？
3. この手持ちで○○を攻略できる？
4. 初心者が最初に育てるべき城娘は？
5. ○○の敵に有効な対策は？
```

評価項目：

* [ ] Retrieval relevance
* [ ] Answer correctness
* [ ] Groundedness
* [ ] Hallucination
* [ ] Response latency

---

# Phase 16：README / Portfolio

READMEに以下を掲載する。

* [ ] プロジェクト概要
* [ ] 解決する問題
* [ ] システム構成
* [ ] 技術スタック
* [ ] RAG構成
* [ ] Azure構成
* [ ] API設計
* [ ] AI Agent設計
* [ ] セキュリティ対策
* [ ] テスト
* [ ] RAG評価
* [ ] スクリーンショット
* [ ] デモ
* [ ] 開発上の工夫
* [ ] 今後の改善

---

# Phase 17：ポートフォリオ仕上げ

* [ ] UI調整
* [ ] エラー表示改善
* [ ] README完成
* [ ] Architecture Diagram
* [ ] API Documentation
* [ ] RAG Evaluation結果
* [ ] Azure構成説明
* [ ] GitHub整理
* [ ] デモURL
* [ ] 面接用説明資料

---

# Current Priority

現在は上から順番に未完了タスクを進める。

特に最初は、

1. Repository確認
2. Next.js
3. FastAPI
4. Azure OpenAI
5. Azure AI Search
6. RAG

を優先する。

編成推薦や高度なAgent機能は、基本RAGが正常に動作してから実装する。

---

# Definition of Done

各タスクは、単にコードを書いただけでは完了としない。

以下を満たしたら完了とする。

* [ ] 実装済み
* [ ] エラーがない
* [ ] 必要なテスト済み
* [ ] Git差分確認済み
* [ ] README等の必要なドキュメント更新済み
* [ ] TODOを更新済み
* [ ] 次のタスクが明確

---

# Agent Report Format

各タスク終了時は以下を報告する。

```text
## 完了したタスク

- TASK-ID:
- 内容:

## 変更ファイル

- xxx
- xxx

## テスト

- 実行内容:
- 結果:

## 問題

- なし / 内容

## 次のタスク

- TASK-ID:
```
