#!/bin/bash
# ==============================================================================
# AGENT AMAR — AWS EC2 Automated UserData Provisioning Script
# Ubuntu 22.04 / 24.04 LTS
# ==============================================================================

set -euo pipefail
exec > >(tee -a /var/log/agent-amar-install.log) 2>&1
echo "=== Starting AGENT AMAR EC2 Provisioning at $(date) ==="

export DEBIAN_FRONTEND=noninteractive

# 1. Detect Public IP & configure nip.io domain via AWS IMDSv2
echo "[1/7] Detecting EC2 Public IP address..."
TOKEN=$(curl -sS -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 21600" || true)
if [ -n "$TOKEN" ]; then
    PUBLIC_IP=$(curl -sS -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/public-ipv4 || true)
else
    PUBLIC_IP=$(curl -sS http://169.254.169.254/latest/meta-data/public-ipv4 || true)
fi

if [ -z "$PUBLIC_IP" ]; then
    PUBLIC_IP=$(curl -sS https://ifconfig.me || curl -sS https://api.ipify.org || echo "127.0.0.1")
fi

DOMAIN="${PUBLIC_IP}.nip.io"
echo "Public IP: $PUBLIC_IP"
echo "Public Domain: https://$DOMAIN"

# 2. System updates and essential packages
echo "[2/7] Installing base dependencies, Python 3, PostgreSQL, and build utilities..."
apt-get update -y
apt-get install -y --no-install-recommends \
    curl \
    wget \
    git \
    jq \
    tar \
    unzip \
    build-essential \
    python3 \
    python3-pip \
    python3-venv \
    python3-dev \
    libpq-dev \
    postgresql \
    postgresql-contrib \
    debian-keyring \
    debian-archive-keyring \
    apt-transport-https

# 3. Install official Caddy Web Server (for automatic Let's Encrypt HTTPS)
echo "[3/7] Installing Caddy Web Server..."
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | tee /etc/apt/sources.list.d/caddy-stable.list
apt-get update -y
apt-get install -y caddy

# 4. Configure local PostgreSQL database
echo "[4/7] Configuring PostgreSQL database..."
systemctl start postgresql
systemctl enable postgresql

DB_PASSWORD=$(openssl rand -hex 16)
sudo -u postgres psql -c "DO \$\$ BEGIN IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'sorted') THEN CREATE ROLE sorted WITH LOGIN PASSWORD '$DB_PASSWORD'; END IF; END \$\$;"
sudo -u postgres psql -c "DO \$\$ BEGIN IF NOT EXISTS (SELECT FROM pg_database WHERE datname = 'sorted') THEN CREATE DATABASE sorted OWNER sorted; END IF; END \$\$;"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE sorted TO sorted;"

# 5. Prepare application directories & virtualenv
echo "[5/7] Preparing application structure in /opt/agent_amar..."
mkdir -p /opt/agent_amar/backend
mkdir -p /var/log/agent-amar
mkdir -p /var/log/caddy
chown -R ubuntu:ubuntu /opt/agent_amar
chown -R ubuntu:ubuntu /var/log/agent-amar
chown -R caddy:caddy /var/log/caddy

su - ubuntu -c "python3 -m venv /opt/agent_amar/venv"
su - ubuntu -c "/opt/agent_amar/venv/bin/pip install --upgrade pip setuptools wheel"

# Write default starter .env with generated PostgreSQL URL and domain
cat <<EOF > /opt/agent_amar/backend/.env
APP_ENV=production
APP_NAME=AGENT_AMAR
DATABASE_URL=postgresql+psycopg://sorted:${DB_PASSWORD}@127.0.0.1:5432/sorted
DATABASE_ECHO=false
API_PUBLIC_BASE_URL=https://${DOMAIN}
GOOGLE_REDIRECT_URI=https://${DOMAIN}/api/v1/auth/google/callback
ALLOWED_HOSTS=${DOMAIN},127.0.0.1,localhost
CORS_ALLOW_ORIGINS=*
SCHEDULER_ENABLED=false
DATA_ENCRYPTION_ENABLED=true
DATA_ENCRYPTION_KEY=
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
OPENROUTER_API_KEY=
LLM_PROVIDER=openrouter
LLM_MODEL=anthropic/claude-3.5-sonnet
EOF
chown ubuntu:ubuntu /opt/agent_amar/backend/.env
chmod 600 /opt/agent_amar/backend/.env

# 6. Configure Caddy reverse proxy for automated HTTPS
echo "[6/7] Configuring Caddy HTTPS reverse proxy..."
cat <<EOF > /etc/caddy/Caddyfile
${DOMAIN} {
    encode zstd gzip

    reverse_proxy 127.0.0.1:8000 {
        header_up Host {host}
        header_up X-Real-IP {remote_host}
        header_up X-Forwarded-For {remote_host}
        header_up X-Forwarded-Proto {scheme}
    }

    header {
        Strict-Transport-Security "max-age=31536000; includeSubDomains; preload"
        X-Content-Type-Options "nosniff"
        X-Frame-Options "DENY"
        Referrer-Policy "strict-origin-when-cross-origin"
    }

    log {
        output file /var/log/caddy/agent-amar-access.log {
            roll_size 20mb
            roll_keep 5
        }
    }
}
EOF

systemctl restart caddy
systemctl enable caddy

# 7. Configure Systemd Services
echo "[7/7] Registering systemd services..."
cat <<EOF > /etc/systemd/system/agent-amar-api.service
[Unit]
Description=AGENT AMAR FastAPI Application Server
After=network.target postgresql.service
Wants=postgresql.service

[Service]
Type=simple
User=ubuntu
Group=ubuntu
WorkingDirectory=/opt/agent_amar/backend
Environment="PATH=/opt/agent_amar/venv/bin:/usr/local/bin:/usr/bin:/bin"
EnvironmentFile=/opt/agent_amar/backend/.env
Environment="SCHEDULER_ENABLED=false"
ExecStart=/opt/agent_amar/venv/bin/gunicorn app.main:app \
    --worker-class uvicorn.workers.UvicornWorker \
    --workers 2 \
    --bind 127.0.0.1:8000 \
    --timeout 120 \
    --graceful-timeout 30 \
    --access-logfile /var/log/agent-amar/api-access.log \
    --error-logfile /var/log/agent-amar/api-error.log
Restart=always
RestartSec=5
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
EOF

cat <<EOF > /etc/systemd/system/agent-amar-worker.service
[Unit]
Description=AGENT AMAR Background Worker (Gmail Monitoring & Deadline Scheduler)
After=network.target postgresql.service agent-amar-api.service
Wants=postgresql.service

[Service]
Type=simple
User=ubuntu
Group=ubuntu
WorkingDirectory=/opt/agent_amar/backend
Environment="PATH=/opt/agent_amar/venv/bin:/usr/local/bin:/usr/bin:/bin"
EnvironmentFile=/opt/agent_amar/backend/.env
Environment="SCHEDULER_ENABLED=true"
ExecStart=/opt/agent_amar/venv/bin/python -m worker
Restart=always
RestartSec=10
StandardOutput=append:/var/log/agent-amar/worker.log
StandardError=append:/var/log/agent-amar/worker.log

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable agent-amar-api || true
systemctl enable agent-amar-worker || true

# Dynamic Login Banner (MOTD)
cat <<EOF > /etc/motd
================================================================================
  AGENT AMAR Backend Server (AWS EC2)
  Public HTTPS Endpoint: https://${DOMAIN}
  Health check:          https://${DOMAIN}/health
  API Docs:              https://${DOMAIN}/docs
  System logs:           sudo journalctl -u agent-amar-api -f
  Worker logs:           sudo journalctl -u agent-amar-worker -f
================================================================================
EOF

echo "=== AGENT AMAR EC2 Provisioning Complete at $(date) ==="
echo "Endpoint: https://${DOMAIN}"
