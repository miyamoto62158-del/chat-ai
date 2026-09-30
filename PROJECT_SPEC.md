# 城プロ攻略チャット - PROJECT SPEC

## 1. Project Overview

### Project Name

城プロ攻略チャット

英語名：

ShiroPro AI

### Target Game

御城プロジェクト：RE

### Project Purpose

「御城プロジェクト：RE」の攻略情報を検索・参照し、ユーザーの質問に対してAIが根拠付きで回答するWebアプリを開発する。

単純なLLMチャットボットではなく、

* LLM
* RAG
* Azure AI Search
* Azure OpenAI
* Python
* FastAPI
* Next.js
* React
* TypeScript
* API
* AI Agent / Tool Calling
* Microsoft Azure
* Docker
* GitHub
* CI/CD

を組み合わせた実用的なAIアプリケーションとして構築する。

このプロジェクトは、AI・クラウド・バックエンド・フロントエンド・RAG開発の実務スキルを示すポートフォリオとして使用する。

---

# 2. Main User Experience

ユーザーはWeb画面から自然言語で質問できる。

例：

```text
このステージを攻略するには？

このステージにはどの城娘がおすすめ？

この手持ちならどんな編成にすればいい？

初心者なら誰を育てるべき？

この敵に有効な城娘は？

この武器は誰に装備するのがおすすめ？
```

AIは検索した攻略情報やゲームデータを根拠として回答する。

可能な限り回答には参考情報を表示する。

---

# 3. Core Concept

このアプリの中心機能はRAG。

基本フロー：

```text
User
  ↓
Next.js / React
  ↓
FastAPI
  ↓
質問内容を解析
  ↓
Azure AI Search
  ↓
関連する攻略情報を検索
  ↓
検索結果をContextとして取得
  ↓
Azure OpenAI
  ↓
回答生成
  ↓
回答 + 参考情報
  ↓
User
```

単純な、

```text
User → LLM → Answer
```

という構成にはしない。

---

# 4. Technology Stack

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

将来的に必要に応じてAzure DevOpsも検討する。

## Infrastructure as Code

* Terraform

Terraformは初期MVP完成後に導入する。

---

# 5. System Architecture

基本アーキテクチャ：

```text
                   User
                    │
                    ▼
          ┌─────────────────┐
          │ Next.js / React  │
          │ TypeScript       │
          └────────┬────────┘
                   │
                   ▼
          ┌─────────────────┐
          │ FastAPI          │
          │ Python           │
          └────────┬────────┘
                   │
          ┌────────┴─────────┐
          │                  │
          ▼                  ▼
┌─────────────────┐  ┌──────────────────┐
│ Azure AI Search │  │ Azure OpenAI     │
│ RAG             │  │ LLM              │
└────────┬────────┘  └────────┬─────────┘
         │                    │
         └─────────┬──────────┘
                   ▼
             AI Response
                   │
                   ▼
                 User
```

---

# 6. RAG Architecture

## Data Flow

攻略情報などのデータを以下の流れで登録する。

```text
Data Source
    ↓
Text Extraction
    ↓
Cleaning
    ↓
Normalization
    ↓
Chunking
    ↓
Embedding
    ↓
Azure AI Search
```

ユーザーが質問すると、

```text
Question
    ↓
Embedding / Search
    ↓
Relevant Chunks
    ↓
Context
    ↓
Azure OpenAI
    ↓
Grounded Answer
```

となる。

---

# 7. Data Categories

RAG・構造化データとして、以下を扱う。

## Character

城娘情報。

例：

* 名前
* レアリティ
* 武器種
* 属性
* 特技
* 計略
* 性能
* 適性
* 入手方法

---

## Stage

ステージ情報。

例：

* ステージ名
* 難易度
* 敵
* マップ特徴
* ギミック
* 攻略方法
* 推奨編成

---

## Enemy

敵情報。

例：

* 敵名
* 特徴
* 攻撃方法
* 弱点
* 対策

---

## Weapon

武器情報。

例：

* 武器名
* 武器種
* 攻撃力
* 効果
* 適性のある城娘

---

## Facility

施設情報。

---

## Strategy

攻略情報。

例：

* ステージ攻略
* 初心者向け攻略
* 編成例
* 敵対策
* 育成方針

---

# 8. Data Collection Policy

外部サイトのデータを利用する場合は、以下を確認する。

* 著作権
* 利用規約
* robots.txt
* API利用条件
* 再利用条件

第三者サイトの文章を無断で大量コピーしてRAGデータベースに登録しない。

可能な限り、

* 自作データ
* 利用許可されたデータ
* 公式に公開されている情報
* API等で利用可能なデータ

を使用する。

---

# 9. Grounding Policy

AIは検索結果を根拠として回答する。

優先順位：

1. Azure AI Searchで取得した情報
2. 構造化されたゲームデータ
3. 必要に応じたLLMの一般知識

検索結果に十分な情報がない場合、AIは推測で断定しない。

例：

```text
取得できた攻略情報からは、この条件を確認できません。
```

などと回答する。

---

# 10. Source Display

回答には可能な限り参照情報を表示する。

例：

```text
回答：

このステージでは……

参考情報：

・○○ステージ攻略
・○○城娘データ
・○○攻略情報
```

可能であれば、

* Source title
* URL
* Category
* Updated date

を表示する。

---

# 11. Character Recommendation

城娘推薦はLLMだけで決定しない。

基本フロー：

```text
User Request
      ↓
条件抽出
      ↓
Character Search
      ↓
候補抽出
      ↓
条件判定 / スコアリング
      ↓
候補
      ↓
Azure OpenAI
      ↓
自然言語による説明
```

例えば、

```text
このステージにおすすめの城娘は？
```

という質問に対して、

LLMが自身の知識だけで回答するのではなく、

1. ステージ情報検索
2. 敵情報検索
3. 城娘情報検索
4. 条件に合う城娘抽出
5. 推薦理由生成

という処理を行う。

---

# 12. Party Recommendation

将来的にユーザーの手持ち城娘から編成を推薦する。

API：

```text
POST /api/recommend-party
```

入力例：

```json
{
  "stage_id": "example-stage",
  "character_ids": [
    "character_001",
    "character_002",
    "character_003"
  ]
}
```

処理：

```text
Stage
  ↓
Enemy / Map Information
  ↓
User Characters
  ↓
Candidate Selection
  ↓
Party Recommendation
  ↓
LLM Explanation
```

推薦ロジックと説明生成を分離する。

---

# 13. AI Agent

MVP完成後、Tool Callingを導入する。

最初はSingle Agent + Toolsとする。

Multi-Agent構成は必要性が明確になった場合のみ検討する。

## Planned Tools

```text
search_rag()
search_character()
search_stage()
search_enemy()
search_weapon()
search_strategy()
get_user_characters()
recommend_party()
```

Agentは質問内容に応じて必要なToolを呼び出す。

例：

```text
User:
このステージにおすすめの編成は？

↓

Agent

↓

search_stage()

↓

search_enemy()

↓

get_user_characters()

↓

recommend_party()

↓

Azure OpenAI

↓

回答
```

---

# 14. API Design

## Chat

```text
POST /api/chat
```

質問を受け取り、RAG + LLMによる回答を返す。

---

## Search

```text
POST /api/search
```

攻略情報を検索する。

---

## Characters

```text
GET /api/characters
```

城娘一覧・検索。

```text
GET /api/characters/{id}
```

城娘詳細。

---

## Stages

```text
GET /api/stages
```

ステージ一覧・検索。

---

## Party Recommendation

```text
POST /api/recommend-party
```

編成を推薦する。

---

# 15. Frontend Screens

## Chat

メイン画面。

機能：

* 質問入力
* AI回答
* Loading
* Error
* 参考情報表示

---

## Character Search

機能：

* 城娘検索
* 絞り込み
* 詳細表示

---

## Stage Search

機能：

* ステージ検索
* 難易度
* 敵
* 攻略情報

---

## Party Recommendation

機能：

* 手持ち入力
* ステージ選択
* 推薦編成
* 推薦理由

---

# 16. Security

APIキーなどの秘密情報をコードに直接記述しない。

ローカル：

```text
.env
```

本番：

Azure Key Vault等を利用する。

GitHubには、

```text
.env
```

をcommitしない。

`.gitignore`に秘密情報を含むファイルを登録する。

---

# 17. Docker

FrontendとBackendをDockerで動作可能にする。

想定：

```text
docker/
frontend/
backend/
```

最終的には開発環境をDockerで再現できるようにする。

---

# 18. GitHub Development

GitHubをソースコード管理・開発管理の中心とする。

基本フロー：

```text
Issue
  ↓
Branch
  ↓
Implementation
  ↓
Test
  ↓
Pull Request
  ↓
Review
  ↓
Merge
```

AI Coding Agentを利用した開発もこの流れに組み込む。

---

# 19. AI-Assisted Development

GitHub Copilot / Copilot Coding Agentを開発AIとして利用する。

AIには、

* Issueの実装
* コード生成
* テスト作成
* バグ修正
* リファクタリング
* Pull Request作成

などを行わせる。

ただし、AIが作成したコードを無条件に採用しない。

テスト・コードレビュー・動作確認を行う。

---

# 20. CI/CD

GitHub Actionsを利用する。

Pull Request時：

```text
Lint
 ↓
Type Check
 ↓
Unit Test
 ↓
Build
```

問題がなければMergeする。

将来的にはAzureへの自動デプロイを実装する。

---

# 21. Testing

以下をテスト対象とする。

## Backend

* API
* RAG
* Search
* Recommendation
* Error handling

## Frontend

* Build
* Type check
* UI behavior

## AI

* Retrieval relevance
* Groundedness
* Answer correctness
* Hallucination
* Latency

---

# 22. RAG Evaluation

RAGの品質を定量的に確認する。

最低10問、可能なら30問程度の評価用質問を作成する。

評価項目：

* Retrieval relevance
* Answer correctness
* Groundedness
* Hallucination
* Response latency

RAG改善前後で比較できるようにする。

---

# 23. Development Phases

## Phase 1

基本プロジェクト

* Next.js
* FastAPI
* GitHub

---

## Phase 2

Azure OpenAI

* Azure OpenAI接続
* Chat API

---

## Phase 3

Azure AI Search

* Index
* Embedding
* Search

---

## Phase 4

RAG

* Data ingestion
* Chunking
* Retrieval
* Grounded generation
* Source display

---

## Phase 5

Game Data

* Character
* Stage
* Enemy
* Weapon
* Strategy

---

## Phase 6

Recommendation

* Character recommendation
* Party recommendation

---

## Phase 7

AI Agent

* Tool Calling
* Single Agent
* Tool execution

---

## Phase 8

Production

* Docker
* Azure deployment
* Security
* Monitoring

---

## Phase 9

CI/CD

* GitHub Actions
* Automated test
* Automated deployment

---

## Phase 10

Evaluation

* RAG evaluation
* Performance optimization
* UX improvement

---

# 24. MVP Definition

最初のMVPでは以下を完成させる。

```text
Next.js
    ↓
FastAPI
    ↓
Azure AI Search
    ↓
RAG
    ↓
Azure OpenAI
    ↓
回答 + 参考情報
```

MVPでは高度なAI Agentや複雑な編成推薦を必須としない。

まず、

「城プロについて質問すると、検索した攻略情報を根拠としてAIが回答する」

ところまで完成させる。

---

# 25. Portfolio Goal

このプロジェクトを通して、以下の経験を説明できる状態を目指す。

### Generative AI

Azure OpenAIを利用した生成AIアプリケーション開発。

### RAG

Azure AI Searchを利用した検索拡張生成。

### Backend

Python / FastAPIによるAPI開発。

### Frontend

Next.js / React / TypeScriptによるWebアプリ開発。

### Cloud

Microsoft Azure上へのシステム構築。

### AI Agent

Tool Callingを利用したAI Agent。

### DevOps

GitHub / GitHub Actions / Dockerによる開発・CI/CD。

### Evaluation

RAGの検索精度・回答品質・Groundedness等の評価。

---

# 26. Final Architecture Goal

最終的には以下を目標とする。

```text
                         User
                           │
                           ▼
                  ┌────────────────┐
                  │ Next.js / React │
                  │ TypeScript      │
                  └───────┬────────┘
                          │
                          ▼
                  ┌────────────────┐
                  │ FastAPI        │
                  │ Python         │
                  └───────┬────────┘
                          │
                    ┌─────┴─────┐
                    │           │
                    ▼           ▼
            ┌────────────┐ ┌─────────────┐
            │ AI Agent   │ │ Game Data   │
            └─────┬──────┘ └──────┬──────┘
                  │               │
          ┌───────┴───────────────┘
          │
          ▼
   ┌─────────────────┐
   │ Azure AI Search │
   │ RAG             │
   └────────┬────────┘
            │
            ▼
   ┌─────────────────┐
   │ Azure OpenAI    │
   │ LLM             │
   └────────┬────────┘
            │
            ▼
     Grounded Answer
            │
            ▼
           User
```

---

# 27. Non-Goals

初期段階では以下を目的としない。

* 完璧な攻略データベース
* すべての城娘の完全な自動評価
* Multi-Agentの複雑な構成
* 過剰なマイクロサービス化
* 不必要なクラウドサービス追加
* 大規模なリアルタイムデータ基盤

まずMVPを完成させ、その後に必要な機能を追加する。

---

# 28. Success Criteria

以下を満たしたらプロジェクト成功とする。

* [ ] Webブラウザから質問できる
* [ ] Azure OpenAIで回答できる
* [ ] Azure AI Searchで攻略情報を検索できる
* [ ] RAGとして回答を生成できる
* [ ] 参考情報を表示できる
* [ ] Python / FastAPI APIが動作する
* [ ] Next.js / TypeScript UIが動作する
* [ ] Dockerで動作する
* [ ] GitHubで管理されている
* [ ] CI/CDが動作する
* [ ] RAG評価を実施している
* [ ] Azure上で公開できる
* [ ] プロジェクト全体を技術面接で説明できる
