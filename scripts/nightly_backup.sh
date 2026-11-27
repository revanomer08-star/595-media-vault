#!/bin/bash
set -e
BASE="$HOME/595_media_engine"
source "$BASE/.env"

mkdir -p "$BASE/backups" "$BASE/vault_repo"
STAMP=$(date +%Y%m%d_%H%M)
RAW_TAR="$BASE/backups/vault_${STAMP}.tar.gz"
ENC_FILE="$BASE/vault_repo/vault_latest.enc"

tar -czf "$RAW_TAR" -C "$BASE" .env state scripts 2>/dev/null || true
openssl enc -aes-256-cbc -salt -pbkdf2 -in "$RAW_TAR" -out "$ENC_FILE" -pass pass:"$VAULT_PASS"

cd "$BASE/vault_repo"
if [ ! -d ".git" ]; then
    git init
    git branch -M main
    git config user.email "bot@595media.local"
    git config user.name "595-Vault-Bot"
    git remote add origin "https://${GITHUB_TOKEN}@github.com/${GITHUB_REPO}.git"
fi

echo "Last Encrypted Vault Backup: $STAMP (AES-256-CBC)" > README.md
git add .
git commit -m "Encrypted Vault Sync $STAMP" || true
git push -u origin main --force
echo "CLOUD_VAULT_SYNC_SUCCESS: $STAMP"
