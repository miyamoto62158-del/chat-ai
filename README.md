# 社内ITヘルプデスクRAGアシスタント

社内IT FAQや運用手順を検索し、見つかった根拠と出典を示して回答するポートフォリオ用アプリです。FrontendはNext.js、BackendはFastAPIで、検索にはAzure AI Searchを利用できます。

同梱FAQは架空組織向けのサンプルです。実在企業の規程や手順ではありません。パスワード、認証コード、個人情報、機密情報をチャットに入力しないでください。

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
| Backend | FastAPIで動くサーバー。ローカル開発では自分のPC上で起動し、公開手順ではAzure App Serviceへ配置します。Azure AI Searchを設定するとFAQ検索を依頼します。 |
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

`Uploaded 5 FAQ document(s) to index 'helpdesk-faq'.`は、手順Aの最後に実行する次のコマンドが成功すると表示されます。

```powershell
.\.venv\Scripts\python.exe .\scripts\index_helpdesk_faq.py
```

この表示が既に出ている場合、FAQ登録は成功済みなので通常はこの手順を飛ばして構いません。

1. **FAQ登録用のPowerShellウィンドウ**を開き、リポジトリのルートへ移動します。以降のコマンドはこの同じウィンドウで実行します。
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

5. Admin keyを設定します。3行目で入力待ちになります。入力中はキーが画面に表示されません。**その入力待ちにAdmin keyだけを入力してEnter**してください。その後PowerShellの`PS ...>`プロンプトに戻ります。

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

1. **Backend起動用のPowerShellウィンドウ**を開き、リポジトリルートへ移動します。手順Aと別のウィンドウの場合は、環境変数を改めて設定します。環境変数はウィンドウ間で共有されません。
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

5. **さらに別のPowerShellウィンドウ**でFrontendを起動します。リポジトリルートから実行してください。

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

## Azureの無料枠で公開する（ポートフォリオ用）

この手順では、Frontendを **Azure Static Web Apps Free**、Backendを **Azure App Service Free（F1）** に公開します。個人のポートフォリオ向けの構成で、無料プランには性能・使用量の制限があり、常時稼働や本番運用は保証されません。Azureのプランや料金は変更されることがあるため、作成画面と公式の料金ページを必ず確認してください。

```text
ブラウザー
  └─ Azure Static Web Apps Free（Next.jsの静的ファイル）
       └─ HTTPSでAzure App Service F1（FastAPI）へ接続
            └─ FAQ検索（Azure AI Searchを設定しない場合は同梱FAQ）
```

Next.jsは静的ファイルとしてビルドします。チャット画面はブラウザーからBackend APIを呼び出すため、この構成で利用できます。BackendはGitHubリポジトリ全体をデプロイします。同梱FAQをBackendが参照するため、`backend/`だけを切り出してデプロイしないでください。

### 料金と無料枠について

- Azure Static Web AppsのFreeプランとApp ServiceのF1プランを選びます。作成時に必ず料金が`Free`であることを確認してください。
- 無料プランは共有リソースで、利用量やCPUなどの制限があります。App Serviceが制限に達すると応答しないことがあります。アイドル時の起動待ちや停止も含め、24時間の稼働やSLAは期待できません。
- Azure AI Searchを利用する場合は、利用可能ならF0 Freeを選べます。F0は容量・機能に制限があり、Azureサブスクリプションごとの提供条件もあります。Portalで選べない場合や有料SKUしか選べない場合は作成を中止し、料金を確認してください。
- Azure OpenAIはこの無料公開手順では設定しません。利用には料金が発生する場合があります。無料枠だけで始める場合、検索結果からFAQの回答を返す動作を確認してください。
- Azureアカウントやサブスクリプションによっては支払方法の登録が求められます。予算アラートを設定しても、アラートは課金を自動停止しません。不要なリソースは削除してください。

料金・制限の最新情報：

- [Azure Static Web Apps のプラン](https://learn.microsoft.com/azure/static-web-apps/plans)
- [Azure Static Web Apps のクォータ](https://learn.microsoft.com/azure/static-web-apps/quotas)
- [Azure App Service のプラン](https://learn.microsoft.com/azure/app-service/overview-hosting-plans)
- [Azure App Service のクォータとメトリック](https://learn.microsoft.com/azure/app-service/web-sites-monitor)
- [Azure AI Search を無料で試す](https://learn.microsoft.com/azure/search/search-try-for-free)
- [Azure 料金計算ツール](https://azure.microsoft.com/pricing/calculator/)

### 1. 公開前の準備

1. このリポジトリの変更をGitHubへpushします。
2. GitHubにサインインできることを確認します。Azure PortalからGitHubリポジトリへのアクセス許可を求められます。
3. 同梱FAQは架空のサンプルのままにします。実在組織の情報、個人情報、パスワード、認証コードを公開しないでください。

### 2. BackendをAzure App Service F1へ公開

1. [Azure Portal](https://portal.azure.com/)で **App Services** を開き、**作成** → **Webアプリ**を選びます。**Static Web Appではありません**。
2. リソースグループを作成または選択し、Webアプリ名を入力します。名前は全世界で一意である必要があり、後でBackend URLの一部になります。
3. **発行**は`コード`、**ランタイムスタック**はPython（リポジトリでサポートするバージョン）、**オペレーティングシステム**は`Linux`を選びます。
4. **App Service プラン**の価格プランで`Free F1`を選択します。`Basic`などの有料プランになっていないことを確認してから作成します。
5. Webアプリ作成後、**デプロイセンター**でGitHubを選び、アカウント・このリポジトリ・デプロイするブランチを指定してGitHub Actionsを設定します。Azureが作成したworkflowを確認し、リポジトリの`.github/workflows/`に保存してcommitします。以降、そのブランチへのpushでデプロイされます。
6. Webアプリの **設定** → **環境変数**（または**構成** → **アプリケーション設定**）に`SCM_DO_BUILD_DURING_DEPLOYMENT`を`true`として追加し、保存します。これにより、デプロイ時にAzureが依存関係をビルドします。
7. このリポジトリのルートにある`requirements.txt`は、`backend/requirements.txt`を参照します。GitHub Actionsのworkflowでリポジトリルート全体をデプロイする設定にしてください。Frontendだけ、または`backend/`フォルダーだけをデプロイするとFAQや依存関係を読み込めません。
8. Webアプリの **設定** → **構成** → **一般設定** にある起動コマンドへ、次を設定して保存します。

   ```text
   python -m uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000
   ```

9. **概要**に表示されるURLを控えます。通常は`https://<Webアプリ名>.azurewebsites.net`です。ブラウザーで`https://<Webアプリ名>.azurewebsites.net/health`を開き、`{"status":"ok"}`が返ることを確認します。GitHub Actionsのデプロイ完了まで数分かかる場合があります。

### 3. FrontendをAzure Static Web Apps Freeへ公開

1. Azure Portalで **Static Web Apps** を開き、作成します。ホスティングプランは`Free`、ソースは`GitHub`を選びます。
2. GitHubアカウント、このリポジトリ、Backendと同じデプロイブランチを選びます。
3. ビルド設定を次のようにします。

   | 項目 | 設定 |
   |---|---|
   | Build Presets | Custom |
   | App location | `frontend` |
   | API location | 空欄 |
   | Output location | `out` |

   `frontend/next.config.ts`の`output: "export"`により、`npm run build`が静的ファイルを`frontend/out`へ出力します。Next.jsのサーバー機能やAPI Routesはこの公開構成では使いません。

4. 作成後、Azureがリポジトリに追加した`.github/workflows/azure-static-web-apps-....yml`を開き、`Build And Deploy`ステップに以下の環境変数を追加します。`<Webアプリ名>`は手順2で作成したApp Serviceの名前です。

   ```yaml
   env:
     NEXT_PUBLIC_API_BASE_URL: https://<Webアプリ名>.azurewebsites.net
   ```

   `env:`はその`Build And Deploy`ステップの項目として、`uses:`と同じインデントに置きます。このURLはブラウザーに公開される値で、APIキーなどの秘密情報ではありません。追加後workflowをcommit/pushし、GitHub Actionsの実行が成功するまで待ちます。

5. Static Web Appの **概要**に表示されるURLを開きます。通常は`https://<アプリ名>.azurestaticapps.net`です。このFrontend URLを控えます。

### 4. BackendにFrontendからの接続を許可

1. App Serviceの **設定** → **環境変数**（または**構成** → **アプリケーション設定**）を開き、次の値を追加します。

   | 名前 | 値 |
   |---|---|
   | `BACKEND_CORS_ORIGINS` | Static Web AppのURL（例：`https://<アプリ名>.azurestaticapps.net`） |

   URLの末尾に`/`を付けず、Frontendの実際のURLを指定します。プレビュー環境も使う場合は、必要なURLをカンマ区切りで追加します。`*`ですべての接続元を許可しないでください。

2. **保存**後、App Serviceを再起動します。Searchを使わず同梱FAQで試す場合、`AZURE_SEARCH_*`設定は追加しません。Azure AI Searchを使用する場合だけ、既存の「Azure AI Searchを使う」手順に従い、Query keyをアプリ設定へ追加します。Admin keyは設定しないでください。
3. ブラウザーでStatic Web Appを再読み込みし、Backend接続済みの表示と、FAQに関する質問への回答・出典を確認します。最初のアクセスではBackendの起動を待つことがあります。

### 5. 公開を更新・終了する

- 選択したGitHubブランチへpushすると、GitHub Actionsが各アプリを再ビルド・再デプロイします。Frontendの接続先を変えた場合は、Static Web Appsのworkflowにも新しい`NEXT_PUBLIC_API_BASE_URL`を設定して再デプロイします。
- 公開を終了する場合は、Azure PortalでStatic Web AppとApp Serviceをそれぞれ削除します。Azure AI SearchやAzure OpenAIを作成していた場合は、それらも別途確認して不要なら削除します。
- デプロイや接続に失敗した場合は、各リソースの**デプロイセンター**、GitHub Actionsの実行ログ、App Serviceのログストリームを確認します。Frontendが接続できない場合は、API URL、`BACKEND_CORS_ORIGINS`、両方のデプロイ状態を再確認します。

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
