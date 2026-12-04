#!/usr/bin/env bash
# Netlifyへ本番公開する。環境変数 NETLIFY_AUTH_TOKEN と NETLIFY_SITE_ID が必要。
set -euo pipefail
cd "$(dirname "$0")"
: "${NETLIFY_AUTH_TOKEN:?NETLIFY_AUTH_TOKEN が未設定です（環境の Environment variables に登録）}"
: "${NETLIFY_SITE_ID:?NETLIFY_SITE_ID が未設定です}"
mkdir -p .deploy && cp -r index.html manifest.json sw.js icons .deploy/
npx -y netlify-cli@latest deploy --prod --dir=.deploy --site="$NETLIFY_SITE_ID" --auth="$NETLIFY_AUTH_TOKEN" --message "update $(date +%Y-%m-%d)"
rm -rf .deploy
