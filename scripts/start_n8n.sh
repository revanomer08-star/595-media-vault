#!/bin/bash
export PATH="$HOME/595_media_engine/node20/bin:$PATH"
export N8N_USER_FOLDER="$HOME/595_media_engine/n8n_data"
export N8N_PORT=5678
export N8N_HOST=127.0.0.1
export N8N_SECURE_COOKIE=false
export EXECUTIONS_DATA_PRUNE=true
export EXECUTIONS_DATA_MAX_AGE=48
export EXECUTIONS_DATA_PRUNE_MAX_COUNT=1000
"$HOME/595_media_engine/n8n_app/node_modules/.bin/n8n" start
