# クラウドのClaude Codeへ移す手順

所要時間：最初の1回だけ20〜30分。2回目からは「直して」「公開して」と言うだけ。

## 1　GitHubにリポジトリを作る
1. https://github.com で「New repository」
2. 名前：`hozon-nensu`（何でもよい）、**Private（非公開）**を選ぶ
3. 「uploading an existing file」から、このZIPを解凍した中身をすべてアップロードする
   （index.html、CLAUDE.md、SETUP_ja.md、deploy.sh、netlify.toml、.gitignore、testsフォルダ）
   ※ .gitignore は見えないことがあります。なくても動きます。

## 2　Claude Code（クラウド）でリポジトリを開く
1. https://claude.ai/code を開く
2. GitHubとつなぐ（初回だけ）
3. リポジトリ一覧から `hozon-nensu` を選ぶ

## 3　Netlifyのトークンを作る
1. https://app.netlify.com にログイン
2. 右上のアイコン →「User settings」→「Applications」→「Personal access tokens」→「New access token」
3. 名前は `claude-code` など。できた文字列をコピー（**他の人に見せない**）

## 4　環境（Environment）を設定する
claude.ai/code の環境の選択画面で、使う環境を開いて編集します。
1. **Network access**：「Custom」を選び、「Also include default（Trustedの許可先も残す）」にチェック
2. **Allowed domains** に1行ずつ書く
   ```
   api.netlify.com
   *.netlify.com
   *.netlify.app
   ```
3. **Environment variables** に書く
   ```
   NETLIFY_AUTH_TOKEN=（3でコピーした文字列）
   NETLIFY_SITE_ID=4b3c0aa6-cb4d-4dee-b3c7-e1e877d9758b
   ```
   ※ 環境変数は、この環境を使う人には見えます。自分だけで使う環境にしてください。

## 5　試す
Claude Codeで次のように話しかけます。
- 「テストして」→ 動作確認（tests/test_app.py）
- 「公開して」→ Netlifyに公開
- 公開後、スマホで https://yoshihara-hozon-nensu.netlify.app を開き、ホーム画面に追加

## うまくいかないとき
- **403で止まる**：4の許可ドメインが足りません。エラーに出たドメインを Allowed domains に足してください。
- **トークンのエラー**：3のトークンを作り直して、4の環境変数を入れ直してください。
- **職場（LGWAN）のパソコンでは行わない**でください。家のパソコンかスマホで。
