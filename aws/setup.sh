#!/bin/bash
# ==============================================================================
# AGENT AMAR — Interactive / Manual EC2 Setup Script
# Run this directly on your Ubuntu EC2 instance:
#   sudo bash setup.sh
# ==============================================================================

set -euo pipefail

if [ "$EUID" -ne 0 ]; then
  echo "Please run as root (sudo bash setup.sh)"
  exit 1
fi

echo "=== AGENT AMAR Server Setup ==="

# 1. Detect Public IP & configure domain
echo "Detecting Public IP address..."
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
echo "Public Domain: https://${DOMAIN}"

# 2. Package installation
apt-get update -y
apt-get install -y --no-install-recommends \
    curl wget git jq tar unzip build-essential \
    python3 python3-pip python3-venv python3-dev libpq-dev \
    postgresql postgresql-contrib \
    debian-keyring debian-archive-keyring apt-transport-https

# 3. Caddy
if ! command -v caddy &>/dev/null; then
    curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
    curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | tee /etc/apt/sources.list.d/caddy-stable.list
    apt-get update -y
    apt-get install -y caddy
fi

# 4. PostgreSQL
systemctl start postgresql
systemctl enable postgresql
DB_PASSWORD=$(openssl rand -hex 16)
sudo -u postgres psql -c "DO \$\$ BEGIN IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'sorted') THEN CREATE ROLE sorted WITH LOGIN PASSWORD '$DB_PASSWORD'; END IF; END \$\$;"
sudo -u postgres psql -c "DO \$\$ BEGIN IF NOT EXISTS (SELECT FROM pg_database WHERE datname = 'sorted') THEN CREATE DATABASE sorted OWNER sorted; END IF; END \$\$;"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE sorted TO sorted;"

# 5. Directories & Virtualenv
mkdir -p /opt/agent_amar/backend
mkdir -p /var/log/agent-amar
mkdir -p /var/log/caddy
chown -R ubuntu:ubuntu /opt/agent_amar /var/log/agent-amar
chown -R caddy:caddy /var/log/caddy

if [ ! -d "/opt/agent_amar/venv" ]; then
    su - ubuntu -c "python3 -m venv /opt/agent_amar/venv"
    su - ubuntu -c "/opt/agent_amar/venv/bin/pip install --upgrade pip setuptools wheel"
fi

# 6. Caddyfile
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

# 7. Systemd service units
cp -f /opt/agent_amar/backend/aws/agent-amar-api.service /etc/systemd/system/ 2>/dev/null || true
cp -f /opt/agent_amar/backend/aws/agent-amar-worker.service /etc/systemd/system/ 2>/dev/null || true

systemctl daemon-reload
echo "Setup finished! Once your backend code is copied, run: systemctl start agent-amar-api agent-amar-worker"
echo "Public URL: https://${DOMAIN}"
