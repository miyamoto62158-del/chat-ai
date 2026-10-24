# 社内ITヘルプデスクRAGアシスタント TODO

## Status

- [ ] RAG MVP完成
- [ ] Azure AI Search連携完成
- [ ] Azure OpenAIによる根拠付き回答完成
- [ ] Docker起動確認
- [ ] CI/CD完成
- [ ] RAG評価完成
- [ ] ポートフォリオ公開準備完了

## Completed

- [x] Next.js / TypeScript / ESLint初期設定
- [x] FastAPI `/health` とCORS
- [x] `POST /api/chat` request/response schema、入力検証、API test
- [x] Azure OpenAI client基盤（context必須、timeout、エラー処理）
- [x] Azure環境変数を秘密情報なしで設定する例

## Current: Helpdesk Assistant and RAG MVP

- [x] プロジェクトテーマを社内ITヘルプデスクへ変更
- [x] 架空・自作の社内IT FAQサンプルを作成
- [x] Azure未設定時に使うローカルキーワード検索
- [x] Azure AI Search用index作成・FAQ登録スクリプト
- [x] 検索結果を根拠にChat APIが応答し、出典を返す
- [x] FAQが見つからない場合は確認できないと回答
- [x] Frontendのテーマ、データソース表示、個人情報注意を更新
- [x] Azure AI Search設定、FAQ登録、開発方法をREADMEへ記載
- [ ] Azure AI Search設定をPortalで確認し、FAQをindexへ登録
- [ ] 有効なAzure AI Search接続情報で実検索を確認
- [ ] 有効なAzure OpenAI接続情報でRAG生成を確認

## Next

- [ ] Retrieval relevance用の小さな評価データセットを作成
- [ ] 検索精度・groundedness・回答品質を評価
- [ ] Docker開発環境を整備
- [ ] GitHub ActionsでBackend test、Frontend lint/buildを実行
- [ ] ポートフォリオ用README、画面例、構成図を整備
- [ ] Azure Static Web Apps Free / App Service F1へ公開し、公開URLから動作確認

## Data and Safety

- [ ] 実在組織で利用する場合は、FAQ内容を承認済み情報に置き換える
- [ ] 個人情報・認証情報・機密情報がFAQ、テスト、ログにないことを確認する
- [ ] 外部データを使う場合は利用規約、著作権、robots.txt、再利用条件を確認する

## Definition of Done

- 実装と必要なテストが完了している
- ローカル設定で秘密情報なしに開発・テストできる
- エラー・検索結果なし・出典表示を確認している
- READMEとTODOを更新している
- Git差分に秘密情報が含まれない
