#!/bin/bash
# ==============================================================================
# AGENT AMAR — One-click Bash deployment script to sync to AWS EC2
# Usage:
#   ./aws/sync_local_to_ec2.sh <EC2_HOST_OR_IP> <PATH_TO_PEM_KEY> [SSH_USER]
# ==============================================================================

set -euo pipefail

EC2_HOST="${1:-}"
KEY_PATH="${2:-}"
USER="${3:-ubuntu}"

if [ -z "$EC2_HOST" ] || [ -z "$KEY_PATH" ]; then
    echo "Usage: ./aws/sync_local_to_ec2.sh <EC2_PUBLIC_IP> <PATH_TO_KEY.pem> [USER]"
    exit 1
fi

DOMAIN="${EC2_HOST}.nip.io"
SSH_OPTS=(-i "$KEY_PATH" -o StrictHostKeyChecking=no -o ConnectTimeout=10)

echo "=== AGENT AMAR AWS EC2 Deployment ==="
echo "Target Host:   $EC2_HOST"
echo "Public Domain: https://$DOMAIN"

ARCHIVE_FILE="/tmp/backend_deploy_$$.tar.gz"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo "[1/4] Archiving backend directory..."
tar -czf "$ARCHIVE_FILE" -C "$PROJECT_ROOT/backend" \
    --exclude="venv" --exclude=".venv" --exclude="__pycache__" \
    --exclude="*.pyc" --exclude=".pytest_cache" --exclude=".git" .

echo "[2/4] Uploading package to EC2..."
scp "${SSH_OPTS[@]}" "$ARCHIVE_FILE" "$USER@$EC2_HOST:/home/$USER/backend_deploy.tar.gz"
rm -f "$ARCHIVE_FILE"

echo "[3/4] Extracting & restarting services on EC2..."
ssh "${SSH_OPTS[@]}" "$USER@$EC2_HOST" bash -c "'
set -e
sudo mkdir -p /opt/agent_amar/backend /var/log/agent-amar /var/log/caddy
sudo chown -R $USER:$USER /opt/agent_amar /var/log/agent-amar

tar -xzf /home/$USER/backend_deploy.tar.gz -C /opt/agent_amar/backend/
rm -f /home/$USER/backend_deploy.tar.gz

if [ ! -d "/opt/agent_amar/venv" ]; then
    python3 -m venv /opt/agent_amar/venv
    /opt/agent_amar/venv/bin/pip install --upgrade pip setuptools wheel
fi

/opt/agent_amar/venv/bin/pip install -r /opt/agent_amar/backend/requirements.txt

ENV_FILE=\"/opt/agent_amar/backend/.env\"
if [ -f \"\$ENV_FILE\" ]; then
    sed -i \"s|^API_PUBLIC_BASE_URL=.*|API_PUBLIC_BASE_URL=https://$DOMAIN|g\" \"\$ENV_FILE\"
    sed -i \"s|^GOOGLE_REDIRECT_URI=.*|GOOGLE_REDIRECT_URI=https://$DOMAIN/api/v1/auth/google/callback|g\" \"\$ENV_FILE\"
    sed -i \"s|^ALLOWED_HOSTS=.*|ALLOWED_HOSTS=$DOMAIN,127.0.0.1,localhost|g\" \"\$ENV_FILE\"
    sed -i \"s|^CORS_ALLOW_ORIGINS=.*|CORS_ALLOW_ORIGINS=*|g\" \"\$ENV_FILE\"
fi

if [ -f \"/opt/agent_amar/backend/aws/agent-amar-api.service\" ]; then
    sudo cp -f /opt/agent_amar/backend/aws/agent-amar-api.service /etc/systemd/system/
fi
if [ -f \"/opt/agent_amar/backend/aws/agent-amar-worker.service\" ]; then
    sudo cp -f /opt/agent_amar/backend/aws/agent-amar-worker.service /etc/systemd/system/
fi

sudo systemctl daemon-reload
sudo systemctl restart caddy agent-amar-api agent-amar-worker || true
sudo systemctl enable caddy agent-amar-api agent-amar-worker || true
'"

echo "[4/4] Verifying health..."
sleep 3
curl -fsS "https://$DOMAIN/health" || echo "Cert may still be finalizing. Please wait 15 seconds."

echo ""
echo "=== Deployment Complete ==="
echo "Live URL: https://$DOMAIN"
echo "Google OAuth Redirect URI: https://$DOMAIN/api/v1/auth/google/callback"
echo "Run Flutter App: flutter run --dart-define=API_BASE_URL=https://$DOMAIN"
