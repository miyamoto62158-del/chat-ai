# AGENTS.md

## Project

プロジェクト名：城プロ攻略チャット

対象ゲーム：御城プロジェクト：RE

目的：

ゲーム攻略情報をRAGとして検索し、LLMが根拠付きで攻略方法を回答するWebアプリを開発する。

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

攻略情報を回答する場合、可能な限りAzure AI Searchから取得した情報を根拠として使用する。

優先順位：

1. RAGで取得した情報
2. 構造化されたゲームデータ
3. 必要に応じてLLMの一般的な知識

根拠がない情報を断定しない。

情報が不足している場合は、

「取得できた情報からは確認できません」

など、確認できないことを明示する。

可能な限り回答に情報源を表示する。

---

# 5. Character / Party Recommendation

城娘や編成を推薦する場合、LLMだけで判断しない。

基本方針：

検索・構造化データ

↓

候補抽出

↓

必要に応じて計算・条件判定

↓

LLMが理由を説明

とする。

将来的に以下のToolを実装する。

* search_character
* search_stage
* search_enemy
* search_weapon
* search_strategy
* get_user_characters
* recommend_party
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

攻略サイト等のデータを取得する場合、以下を確認する。

* 利用規約
* robots.txt
* 著作権
* API利用条件
* データ再利用条件

第三者サイトの記事をそのまま大量コピーしてデータベース化しない。

可能であれば、

* 自分で作成した攻略情報
* 利用可能な公開データ
* 公式に提供されている情報
* API等で利用が許可されているデータ

を優先する。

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
4. 構造化ゲームデータ
5. 編成推薦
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

「城プロ攻略チャット」を、

「LLM APIを呼び出すだけのチャットボット」

ではなく、

「Azure AI Searchを利用したRAG + Azure OpenAI + FastAPI + Next.js + AI Agent」

として完成させる。

実際にゲーム攻略に利用できることと、エンジニアとしての技術力を示せることの両方を重視する。
