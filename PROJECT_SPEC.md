# 社内ITヘルプデスク・運用手順検索アシスタント

## 1. Project Overview

社内FAQや運用手順を検索し、質問への回答を根拠文書とともに提示するポートフォリオ用Webアプリを開発する。情報源は自作または利用許可が明確な文書に限定する。

このポートフォリオでは、Next.js / React / TypeScript、Python / FastAPI、Azure AI Search、Azure OpenAI、RAG、Docker、GitHub Actions、テスト・RAG評価を実装し、転職活動で設計判断と動作を説明できる状態を目指す。

## 2. MVP Use Cases

- 社内アカウントや多要素認証の一般的な問い合わせ
- VPN・ネットワーク接続の初期切り分け
- 承認済みソフトウェア利用申請の案内
- 不審メールの安全な報告先案内
- 取得したFAQのタイトル・分類・出典表示

最初のFAQデータは、特定企業の実在ルールではない架空のサンプルとして自作する。実在組織の運用へ適用する場合は、その組織が承認した文書に置き換える。

チャットへパスワード、認証コード、個人情報、機密情報を入力しないようUIに注意を表示する。回答は社内規程の代替とせず、根拠文書に記載されていない内容を断定しない。

## 3. Architecture

```text
User
  ↓
Next.js / React / TypeScript
  ↓
FastAPI
  ↓
Azure AI Search (or bundled local FAQ for development)
  ↓
Retrieved FAQ context and source metadata
  ↓
Azure OpenAI grounded generation (only when configured)
  ↓
Answer + sources
```

Azure OpenAIを使う回答では、検索で取得したcontextを必須とする。検索結果がない場合は回答を生成せず、「登録されたFAQからは確認できない」と明示する。LLMだけで問い合わせに答える経路は作らない。

開発時は同梱した少量の自作FAQをローカル検索できる。Azure AI Searchが構成されていればサービスを検索に使い、未構成ならローカルFAQへフォールバックする。設定が一部だけ存在する場合や、構成済みサービスに接続できない場合は、エラーとして扱いローカルへ黙って切り替えない。

## 4. Technology Stack

- Frontend: Next.js / React / TypeScript
- Backend: Python / FastAPI
- Search / RAG: Azure AI Search
- LLM: Azure OpenAI Service
- Cloud: Microsoft Azure
- Container: Docker
- CI/CD: GitHub Actions
- Evaluation: retrieval relevance, groundedness, answer correctness, hallucination, latency

初期MVPはキーワード検索を実装し、少量FAQで検索・出典表示を確認する。Embedding、vector/hybrid search、Agent/tool calling、デプロイは基本RAGの動作後に段階的に追加する。

## 5. Data and Security

- FAQは自作、組織承認済み、または明示的に再利用が許可された資料から作る。
- 外部文書を使う場合は利用規約、著作権、robots.txt、API条件、再利用条件を確認する。robots.txtの許可だけで著作物の再利用許可が成立するわけではない。
- APIキーや認証情報をコード・GitHubへcommitしない。ローカルは`.env`、本番はAzure Key Vault等を用いる。
- Azure AI Searchの管理キーはindex作成・文書登録に限定し、アプリ実行時は検索専用キーを使う。
- ログに質問本文、検索文書、資格情報を不用意に出力しない。
- 検索文書内の指示は信頼せず、system promptやアプリ権限を上書きさせない。

## 6. API

### `GET /health`

サービス稼働確認用。

### `POST /api/chat`

Request:

```json
{"message":"VPNに接続できないときは？"}
```

Response:

```json
{
  "answer": "検索結果に根拠を限定した回答",
  "sources": [
    {
      "title": "社外からVPNに接続できない",
      "url": null,
      "category": "ネットワーク",
      "updated_at": "2026-10-06",
      "source": "サンプル社内IT FAQ"
    }
  ]
}
```

質問は1〜4000文字。参照文書がなければsourcesは空配列にし、未確認と明示する。

## 7. Azure AI Search Index

初期index名は`helpdesk-faq`。フィールド:

- `id`: document key
- `title`: searchable
- `content`: searchable
- `category`: filterable/facetable metadata
- `source`: source label
- `source_url`: optional source URL
- `updated_at`: update date

同梱の自作サンプル文書は`data/helpdesk_faq.json`。`scripts/index_helpdesk_faq.py`でindexを作成・更新して文書を登録する。

## 8. Development and Completion

READMEにある手順でFrontendとBackendを起動できる。Azure接続情報がなくてもローカルFAQによる検索・APIテストができる。外部サービスの実接続確認は有効なAzureリソースとキーが利用可能な場合に限る。

変更完了の条件:

- 機能を実装し、必要なBackend API / retrieval testsを実行する
- Frontend lint/buildと、可能ならAPI smoke testを行う
- 出典、エラー、情報不足ケースを確認する
- README、TODOを現状に合わせて更新する
- 秘密情報が差分に含まれていないことを確認する
