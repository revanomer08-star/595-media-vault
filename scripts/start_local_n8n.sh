#!/bin/bash
source ~/595_media_engine/.env
export PATH="$HOME/595_media_engine/n8n_app/node20/bin:$PATH"
export N8N_PORT=5678
export N8N_PROTOCOL=http
export N8N_HOST=127.0.0.1
export N8N_USER_FOLDER="$HOME/595_media_engine/n8n_data"
export EXECUTIONS_DATA_PRUNE=true
export EXECUTIONS_DATA_PRUNE_MAX_COUNT=30
export N8N_CONCURRENCY_PRODUCTION_LIMIT=1
export N8N_DEFAULT_BINARY_DATA_MODE=filesystem
export WEBHOOK_URL="${PUBLIC_ENGINE_URL:-http://127.0.0.1:5678}/"

pkill -f "n8n_app" || true
sleep 1
nohup "$HOME/595_media_engine/n8n_app/node20/bin/node" "$HOME/595_media_engine/n8n_app/node_modules/.bin/n8n" start > "$HOME/595_media_engine/logs/n8n_5678.log" 2>&1 &
sleep 8
python3 -c 'import urllib.request; print("N8N_5678_HTTP_STATUS:", urllib.request.urlopen("http://127.0.0." + "1:5678/healthz").status)'
