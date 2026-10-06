# AGENTS.md

## Project

プロジェクト名：社内ITヘルプデスク・運用手順検索アシスタント

目的：

社内FAQや運用手順をRAGとして検索し、LLMが取得した根拠と出典を示して案内するWebアプリを開発する。

このプロジェクトは、以下の技術を使用したポートフォリオとしても利用する。

* LLM / Generative AI
* RAG
* API
* Python
* TypeScript
* React / Next.js
* Microsoft Azure
* Azure OpenAI Service
* Azure AI Search
* Docker
* GitHub
* CI/CD
* AI Agent / Tool Calling
* RAG Evaluation

---

# 1. Source of Truth

以下のファイルを仕様の基準とする。

1. `PROJECT_SPEC.md`

   * プロジェクト全体の仕様

2. `AGENTS.md`

   * AIエージェントの開発ルール

3. `TODO.md`

   * 現在の開発タスク

仕様変更が必要になった場合は、既存仕様を勝手に無視せず、変更理由を明確にする。

---

# 2. Technology Stack

## Frontend

* Next.js
* React
* TypeScript

## Backend

* Python
* FastAPI

## LLM

* Azure OpenAI Service

## RAG

* Azure AI Search

## Cloud

* Microsoft Azure

## Container

* Docker

## Source Control

* GitHub

## CI/CD

* GitHub Actions
* 必要に応じて Azure DevOps

## Infrastructure

* Terraformを将来的に導入する

---

# 3. Architecture

基本構成：

User

↓

Next.js / React

↓

FastAPI

↓

Azure AI Search

↓

取得した関連情報

↓

Azure OpenAI Service

↓

回答 + 参照情報

基本的にこの構成を維持する。

単純な

User → LLM → Answer

だけの構成にしてはいけない。

RAGをこのプロジェクトの主要機能として扱う。

---

# 4. RAG Rules

回答を行う場合、可能な限りAzure AI Search（ローカル開発時は同梱FAQ検索）から取得した情報を根拠として使用する。

優先順位：

1. RAGで取得した情報
2. 承認済みの構造化FAQ・運用データ
3. 必要に応じてLLMの一般的な知識

根拠がない情報を断定しない。

情報が不足している場合は、

「取得できた情報からは確認できません」

など、確認できないことを明示する。

可能な限り回答に情報源を表示する。

---

# 5. Helpdesk Answering

社内規程や運用手順を、LLMだけの知識で作り上げて回答しない。

基本方針：

検索・承認済みFAQ

↓

関連する手順の抽出

↓

適用条件・情報不足の確認

↓

取得した根拠を使ってLLMが説明

とする。

将来的に以下のToolを実装する。

* search_faq
* search_runbook
* search_approved_policy
* search_rag

---

# 6. AI Agent

最初から複雑なMulti-Agent構成にしない。

まずは、

Single Agent + Tool Calling

を基本とする。

必要性が明確になった場合のみ、Multi-Agent化を検討する。

---

# 7. Security

以下を絶対に行わない。

* APIキーをコードに直接書く
* APIキーをGitHubへcommitする
* `.env`をcommitする
* パスワードをコードに保存する
* Azure認証情報をソースコードに保存する

ローカル：

`.env`

本番：

Azure Key Vault等

を基本とする。

`.gitignore`には秘密情報を含むファイルを設定する。

---

# 8. Copyright / Data Collection

外部サイトや社内文書のデータを取得する場合、以下を確認する。

* 利用規約
* robots.txt
* 著作権
* API利用条件
* データ再利用条件

第三者サイトの記事を無断で大量コピーしたり、未承認の社内機密・個人情報をデータベース化したりしない。

可能であれば、

* 自分で作成したサンプルFAQ
* 利用可能な公開データ
* 組織が承認した運用文書
* API等で利用が許可されているデータ

を優先する。

同梱の社内FAQは架空のサンプルであることを明記し、実在組織のルールとして誤認させない。
ユーザーにはパスワード、認証コード、個人情報、機密情報を入力しないよう案内する。

---

# 9. Coding Rules

* 小さな変更を積み重ねる
* 不要なリファクタリングをしない
* 不要な依存関係を追加しない
* 既存コードを変更する前に関連箇所を確認する
* エラー処理を適切に行う
* 型を可能な限り明確にする
* README等のドキュメントも必要に応じて更新する

---

# 10. Testing

機能追加時は可能な限りテストを追加する。

最低限、

* Backend API test
* RAG retrieval test
* Frontend build test
* lint / type check

を確認する。

RAGについては将来的に、

* Retrieval relevance
* Groundedness
* Answer correctness
* Hallucination
* Latency

を評価する。

---

# 11. Git Rules

変更は小さな単位でcommitする。

例：

```text
feat: initialize Next.js frontend
feat: add FastAPI backend
feat: integrate Azure OpenAI
feat: add Azure AI Search client
feat: implement RAG retrieval
feat: add chat interface
test: add RAG retrieval tests
docs: update README
```

Git履歴を勝手に書き換えない。

force push等の破壊的操作を勝手に行わない。

---

# 12. Cloud Rules

基本クラウドはMicrosoft Azure。

AWSやGCPへ勝手に変更しない。

Azureサービスを追加する場合は、

* なぜ必要なのか
* 既存サービスで代替できないか
* コストがどの程度発生する可能性があるか

を考える。

---

# 13. Development Priority

優先順位：

1. MVP
2. RAG
3. チャットUI
4. 承認済みFAQ・運用データ
5. Retrieval Evaluation
6. Tool Calling
7. Azureデプロイ
8. CI/CD
9. RAG評価
10. 高度なAgent機能

高度な機能のためにMVP完成を遅らせない。

---

# 14. Agent Behavior

AIエージェントは、作業開始時にTODO.mdを確認する。

完了したタスクはTODO.mdで更新する。

各作業終了時に、

* 変更したファイル
* 実装内容
* 実行したテスト
* テスト結果
* 残っている問題
* 次に行うべきタスク

を簡潔に報告する。

不明点があっても、既存仕様から安全に判断できる場合は作業を進める。

ただし、

* アーキテクチャ変更
* クラウド変更
* 大きな有料サービス追加
* データ削除
* セキュリティに関係する変更
* 著作権・利用規約上の問題

については、勝手に判断せず確認する。

---

# 15. Final Goal

「社内ITヘルプデスクアシスタント」を、

「LLM APIを呼び出すだけのチャットボット」

ではなく、

「Azure AI Searchを利用したRAG + Azure OpenAI + FastAPI + Next.js + AI Agent」

として完成させる。

根拠・出典を提示した安全な案内と、エンジニアとしての技術力を説明できることの両方を重視する。
