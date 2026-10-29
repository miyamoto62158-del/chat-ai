# 社内ITヘルプデスクRAGアシスタント

社内IT FAQや運用手順を検索し、見つかった根拠と出典を示して回答するポートフォリオ用アプリです。FrontendはNext.js、BackendはFastAPIで、検索にはAzure AI Searchを利用できます。

同梱FAQは架空組織向けのサンプルです。実在企業の規程や手順ではありません。パスワード、認証コード、個人情報、機密情報をチャットに入力しないでください。

## デモ動画
チャットの動作デモです。
質問への回答と、参照情報の表示を確認できます。

https://github.com/user-attachments/assets/b692ae0a-b6d9-423f-8459-f852a12d4011


## 仕組み

FAQの登録は最初に一度行う準備作業です。チャットを使うたびに、BackendがFAQを検索します。

```text
【最初に一度：FAQ登録】
data/helpdesk_faq.json
  └─ scripts/index_helpdesk_faq.py（Admin keyを使用）
       └─ Azure AI Search の helpdesk-faq index にFAQを登録

【質問のたび：検索と回答】
ブラウザー（Next.js）
  └─ FastAPI Backend（起動時にQuery keyを設定）
       └─ Azure AI Search（helpdesk-faqを検索）
            └─ 検索結果・出典をチャットに返す
```

Azure OpenAIは任意です。設定されている場合だけ、検索で見つかったFAQを根拠に回答文を生成します。検索結果がないときにLLMだけで社内手順を作って回答することはありません。Azure OpenAIを設定しなくても、検索できればFAQの内容を回答として表示します。

## 用語

| 用語 | 意味 |
|---|---|
| Searchサービス | Azure上で検索を提供するリソース。Azure Portalのデプロイ名とは異なります。 |
| エンドポイント | Searchサービスへの接続URL。Searchリソースの「概要」にあるURLを使います。通常は`https://<サービス名>.search.windows.net`形式です。 |
| インデックス | 検索対象FAQを格納する場所。このアプリでは`helpdesk-faq`です。 |
| Admin key（管理者キー） | インデックスの作成・更新やFAQ登録に使う強い権限のキーです。アプリの通常検索には使いません。 |
| Query key | FAQの検索だけに使うキーです。Backendの実行時に設定します。管理者キーとは別です。 |
| Backend | FastAPIで動くサーバー。ここでは自分のPC上で起動し、Azure AI Searchへ検索を依頼します。 |
| Frontend | ブラウザーに表示されるチャット画面です。 |
| PowerShellの環境変数 | `$env:名前 = "値"`で設定する値です。設定したPowerShellウィンドウと、そのウィンドウから起動するプロセスで使えます。別ウィンドウには自動で引き継がれません。 |

## ローカルだけで動かす（Azure接続なし）

必要なものはPython 3.10以降、Node.js 20.9以降、npmです。Azure未設定時は、同梱の`data/helpdesk_faq.json`をローカル検索します。

### Windows PowerShellでBackendを起動

1. PowerShellを開き、リポジトリのルートフォルダーへ移動します。
2. 次のコマンドを一行ずつ実行します。

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
uvicorn app.main:app --app-dir backend --reload --port 8000
```

仮想環境の作成が済んでいれば、最初の行は省略できます。最後のコマンドを実行したPowerShellはBackend用です。サーバーを使っている間は閉じずにそのままにします。停止するときは`Ctrl+C`を押します。

`/health`は <http://localhost:8000/health>、APIのテスト画面は <http://localhost:8000/docs> です。

### 別のPowerShellでFrontendを起動

もう一つPowerShellを開き、リポジトリの`frontend`フォルダーで実行します。

```powershell
cd frontend
npm install
npm run dev
```

ブラウザーで <http://localhost:3000> を開きます。Frontend用PowerShellも起動中はそのままにします。

Linux/macOSの場合は、Backendをリポジトリルートで次のように起動します。

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn app.main:app --app-dir backend --reload --port 8000
```

Frontendは別ターミナルで`cd frontend && npm install && npm run dev`を実行します。

## Azure AI Searchを使う（Windows PowerShell）

以下はWindowsのPowerShellを使う手順です。**Admin keyを使うFAQ登録作業と、Query keyを使うBackend起動作業は別の手順**です。キーやURLをチャットやスクリーンショットに載せないでください。

### 準備：Azure PortalでSearch情報を確認

1. Azure PortalでSearchリソース（例：`chat-dev`）を開きます。
2. リソースの「概要」に表示されるURLをエンドポイントとして控えます。Portalのデプロイ名（例：`searchservice-...`）やサブスクリプションIDではありません。
3. リソースの「キー」画面で、FAQ登録用のプライマリまたはセカンダリAdmin keyと、検索用のQuery keyを確認します。Query keyがなければ作成します。
4. Admin keyはパスワード同様に扱います。通常のチャット検索ではQuery keyを使ってください。

### 手順A：FAQをAzureへ登録（初回、またはFAQ更新時）

既に`Uploaded 5 FAQ document(s) to index 'helpdesk-faq'.`と表示されている場合、この登録手順は成功済みなので通常は飛ばして構いません。

1. **FAQ登録用のPowerShellウィンドウ（\chat-ai）**を開き、リポジトリのルートへ移動します。以降のコマンドはこの同じウィンドウで実行します。
2. スクリプトがあることを確認します。

```powershell
Test-Path .\scripts\index_helpdesk_faq.py
```

`True`が表示されれば進めます。`False`ならリポジトリルートではないか、現在のファイル一式にスクリプトがありません。

3. 仮想環境を作成・有効化し、Backend依存ライブラリをインストールします。仮想環境を作成済みなら作成行は省略できます。

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
```

4. Searchのエンドポイントとindex名を設定します。エンドポイントはAzure PortalのSearchリソース概要にあるURLを使います。

```powershell
$env:AZURE_SEARCH_ENDPOINT = "https://<Searchサービスのエンドポイント>"
$env:AZURE_SEARCH_INDEX = "helpdesk-faq"
```

5. Admin keyを設定します。1行目入力後、入力待ちになるのでAdmin keyだけを入力してEnterしてください。その後PowerShellの`PS ...>`プロンプトに戻ります。

```powershell
$secureKey = Read-Host "Admin keyを入力してEnter" -AsSecureString
$env:AZURE_SEARCH_ADMIN_KEY = [System.Net.NetworkCredential]::new("", $secureKey).Password
```

`Read-Host`の入力待ちに、次のスクリプト実行コマンドを入力しないでください。キーを設定できたかは、値を表示せずに確認できます。

```powershell
[bool]$env:AZURE_SEARCH_ENDPOINT
[bool]$env:AZURE_SEARCH_INDEX
[bool]$env:AZURE_SEARCH_ADMIN_KEY
```

3つとも`True`なら、FAQ登録スクリプトを実行します。

```powershell
.\.venv\Scripts\python.exe .\scripts\index_helpdesk_faq.py
```

成功すると次が表示されます。

```text
Uploaded 5 FAQ document(s) to index 'helpdesk-faq'.
```

Azure PortalのSearchリソースにあるインデックス一覧またはSearch explorerでも`helpdesk-faq`を確認できます。このスクリプトはインデックスを作成または更新し、同梱FAQを登録します。別の重要なインデックス名を指定しないでください。

登録後、Admin keyはPowerShellから消して構いません。

```powershell
Remove-Item Env:AZURE_SEARCH_ADMIN_KEY
Remove-Variable secureKey
```

### 手順B：BackendからAzureを検索する（チャットを使うたび）

1. **Backend起動用のPowerShellウィンドウ（\chat-ai）**を開き、リポジトリルートへ移動します。手順Aと別のウィンドウの場合は、環境変数を改めて設定します。環境変数はウィンドウ間で共有されません。
2. 同じBackend用ウィンドウで、Searchエンドポイント、index名、Query keyを設定します。

```powershell
$env:AZURE_SEARCH_ENDPOINT = "https://<Searchサービスのエンドポイント>"
$env:AZURE_SEARCH_INDEX = "helpdesk-faq"
$env:AZURE_SEARCH_API_KEY = "Query keyをここに設定"
```

3. 値を表示せず、設定されたかを確認します。

```powershell
[bool]$env:AZURE_SEARCH_ENDPOINT
[bool]$env:AZURE_SEARCH_INDEX
[bool]$env:AZURE_SEARCH_API_KEY
```

3つとも`True`であることを確認してください。値そのものを表示するコマンドや、キーを含む画面のスクリーンショットは共有しないでください。

4. **同じBackend用ウィンドウ**でBackendを起動します。

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --app-dir backend --reload --port 8000
```

起動中はこのウィンドウを開いたままにします。`GET /health`が`200 OK`ならBackendは起動していますが、それだけではAzure検索の成功までは確認できません。

5. **さらに別のPowerShellウィンドウ（\chat-ai）**でFrontendを起動します。リポジトリルートから実行してください。

```powershell
cd frontend
npm install
npm run dev
```

ブラウザーで <http://localhost:3000> を開き、「VPNに接続できないときは？」などを質問します。回答と出典が表示されることを確認してください。Frontendを使わず試す場合は、<http://localhost:8000/docs>を開き、`POST /api/chat`の「Try it out」に次のJSONを入力して実行します。

```json
{"message":"VPNに接続できないときは？"}
```

### うまくいったか確認する

| 確認箇所 | 成功の目安 |
|---|---|
| FAQ登録用PowerShell | `Uploaded 5 FAQ document(s) to index 'helpdesk-faq'.` |
| Searchリソースのインデックス一覧/Search explorer | `helpdesk-faq`があり、文書を検索できる |
| Backend起動用PowerShell | `Uvicorn running on http://127.0.0.1:8000`のような起動ログが出る |
| `http://localhost:8000/health` | `{"status":"ok"}` |
| `http://localhost:8000/docs`からの`POST /api/chat` | `200`と回答、`sources`が返る |
| チャット画面 | FAQに関係する質問に回答し、出典が表示される |

### エラーが出たとき

| 表示 | まず確認すること |
|---|---|
| `Test-Path`が`False` | リポジトリルートで実行しているか確認します。`scripts\index_helpdesk_faq.py`が存在する必要があります。 |
| `Required Azure AI Search settings are missing` | Backend起動用PowerShellにEndpoint、Index、Query keyの3つを設定し、その同じウィンドウからBackendを起動したか確認します。 |
| `AZURE_SEARCH_ENDPOINT must be an HTTPS URL` | PortalのSearchリソース概要にあるURLを、`https://`から正確に設定します。 |
| `POST /api/chat`が`502` | Azure Searchへの接続・検索要求が失敗しています。Endpoint、Query key、index名、リソースの状態を確認します。 |
| `POST /api/chat`が`200`でsourcesが空 | 接続はできていますが、質問に一致するFAQがありません。まずFAQに書かれている内容に近い質問を試します。 |

`.env`または`.env.example`に値を書いただけでは、現在のアプリや登録スクリプトはそのファイルを自動で読み込みません。上記の`$env:...`を、スクリプトまたはBackendを実行するPowerShellに設定してください。

## Azure OpenAI（任意）

Azure AI Searchで検索が成功した後に設定します。モデルの利用条件や料金をAzure Portalで確認してください。BackendにはAzure OpenAIのEndpoint、Deployment名、対応するAPI version、API keyが必要です。設定が一部だけだとAPIエラーになるため、利用する場合は必要な値をすべて設定します。検索結果がない場合はAzure OpenAIを呼び出しません。API keyはコード、チャット、GitHubへ貼らないでください。

## Chat APIの形式

`POST http://localhost:8000/api/chat`

Request:

```json
{"message":"VPNに接続できないときは？"}
```

Responseには`answer`と、`title`、`category`、`source`等を含む`sources`が返ります。質問は1〜4000文字です。情報が見つからない場合は未確認と明示し、sourcesは空配列になります。

## テスト

Backend（リポジトリルート）:

```powershell
pip install -r backend\requirements-dev.txt
python -m pytest
```

Frontend:

```powershell
cd frontend
npm run lint
npm run build
```

## ディレクトリ構成

```text
backend/       FastAPI app and Azure clients
data/          自作サンプルFAQ
docs/          プロジェクト文書
docker/        Docker設定（今後整備）
frontend/      Next.js app
scripts/       Azure AI Searchのindex作成・FAQ登録スクリプト
tests/         Backend API、検索、サービスのテスト
```

FAQを実在組織で使う場合は、責任者が承認した情報に置き換えてください。外部サイトの情報を使う場合は利用規約、著作権、robots.txt、API利用条件、再利用条件を確認します。robots.txtだけで再利用許可が得られるわけではありません。
