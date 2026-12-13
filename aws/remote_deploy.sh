#!/bin/bash
set -euo pipefail

PUBLIC_IP="${1:-40.192.26.124}"
DOMAIN="${PUBLIC_IP}.nip.io"
USER="${2:-ubuntu}"
ENV_FILE="/opt/agent_amar/backend/.env"
if [[ ! -f "$ENV_FILE" ]]; then
    echo "Create $ENV_FILE with the backend configuration before deploying." >&2
    exit 1
fi

echo "=== Running Remote Deploy on EC2 ($PUBLIC_IP) ==="

# 1. Ensure swap exists (1G)
if [ ! -f /swapfile ]; then
    echo "--> Configuring 1G swapfile..."
    fallocate -l 1G /swapfile || dd if=/dev/zero of=/swapfile bs=1M count=1024
    chmod 600 /swapfile
    mkswap /swapfile
    swapon /swapfile || true
fi

# 2. Create directories
echo "--> Creating directories..."
mkdir -p /opt/agent_amar/backend /var/log/agent-amar /var/log/caddy
chown -R "${USER}:${USER}" /opt/agent_amar /var/log/agent-amar
chown -R caddy:caddy /var/log/caddy

# 3. Extract backend archive
echo "--> Extracting backend archive..."
if [ -f "/home/${USER}/backend_deploy.tar.gz" ]; then
    tar -xzf "/home/${USER}/backend_deploy.tar.gz" -C /opt/agent_amar/backend/
    chown -R "${USER}:${USER}" /opt/agent_amar/backend
    rm -f "/home/${USER}/backend_deploy.tar.gz"
fi

# 4. Configure PostgreSQL
echo "--> Configuring PostgreSQL role and database..."
systemctl start postgresql
# Generate a fresh URL-safe password on the server for this deployment.
db_password="$(openssl rand -hex 32)"
{
    printf '%s\n' "SELECT 'CREATE ROLE sorted LOGIN' WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'sorted')" '\gexec'
    printf "ALTER ROLE sorted WITH LOGIN PASSWORD '%s';\n" "$db_password"
} | sudo -u postgres psql -v ON_ERROR_STOP=1 >/dev/null
sudo -u postgres psql -c "SELECT 1 FROM pg_database WHERE datname = 'sorted'" | grep -q 1 || sudo -u postgres psql -c "CREATE DATABASE sorted OWNER sorted;"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE sorted TO sorted;"
PGPASSWORD="$db_password" psql -h 127.0.0.1 -U sorted -d sorted -c "SELECT 1;" > /dev/null
database_url="postgresql+psycopg://sorted:${db_password}@127.0.0.1:5432/sorted"
unset db_password
echo "--> PostgreSQL connection verified!"

# 5. Virtualenv & Dependencies
echo "--> Setting up Python virtual environment..."
if [ ! -d "/opt/agent_amar/venv" ]; then
    python3 -m venv /opt/agent_amar/venv
    /opt/agent_amar/venv/bin/pip install --upgrade pip setuptools wheel
fi

echo "--> Installing dependencies..."
if [ -f "/opt/agent_amar/backend/requirements-prod.txt" ]; then
    /opt/agent_amar/venv/bin/pip install --no-cache-dir -r /opt/agent_amar/backend/requirements-prod.txt
else
    /opt/agent_amar/venv/bin/pip install --no-cache-dir -r /opt/agent_amar/backend/requirements.txt
fi

# 6. Environment configuration (.env)
echo "--> Configuring .env..."
chmod 600 "$ENV_FILE"
if [ -f "$ENV_FILE" ]; then
    sed -i "s|^API_PUBLIC_BASE_URL=.*|API_PUBLIC_BASE_URL=https://${DOMAIN}|g" "$ENV_FILE"
    sed -i "s|^GOOGLE_REDIRECT_URI=.*|GOOGLE_REDIRECT_URI=https://${DOMAIN}/api/v1/auth/google/callback|g" "$ENV_FILE"
    sed -i "s|^ALLOWED_HOSTS=.*|ALLOWED_HOSTS=${DOMAIN},127.0.0.1,localhost|g" "$ENV_FILE"
    sed -i "s|^CORS_ALLOW_ORIGINS=.*|CORS_ALLOW_ORIGINS=*|g" "$ENV_FILE"
    sed -i "s|^FIREBASE_AUTH_DOMAIN=.*|FIREBASE_AUTH_DOMAIN=|g" "$ENV_FILE"
fi

DATABASE_URL="$database_url" python3 - "$ENV_FILE" <<'PYTHON'
import os
import sys
from pathlib import Path

path = Path(sys.argv[1])
lines = path.read_text().splitlines()
lines = [line for line in lines if not line.startswith("DATABASE_URL=")]
lines.append("DATABASE_URL=" + os.environ["DATABASE_URL"])
path.write_text("\n".join(lines) + "\n")
PYTHON

# 7. Database Migrations
echo "--> Running Alembic database migrations..."
cd /opt/agent_amar/backend
PYTHONPATH=. /opt/agent_amar/venv/bin/alembic upgrade head

# 8. Migrate SQLite data if present
if [ -f "/opt/agent_amar/backend/agent_amar.db" ] && [ -f "/opt/agent_amar/backend/aws/migrate_sqlite_to_postgres.py" ]; then
    echo "--> Migrating data from existing SQLite to PostgreSQL..."
    DATABASE_URL="$database_url" PYTHONPATH=. /opt/agent_amar/venv/bin/python /opt/agent_amar/backend/aws/migrate_sqlite_to_postgres.py \
        --sqlite-path /opt/agent_amar/backend/agent_amar.db || true
fi

# 8b. Synchronize PostgreSQL autoincrement sequences
echo "--> Synchronizing PostgreSQL autoincrement sequences..."
PYTHONPATH=. /opt/agent_amar/venv/bin/python -c "
from app.db.session import get_engine, _sync_postgres_sequences
_sync_postgres_sequences(get_engine())
" || true

# 9. Caddyfile configuration
echo "--> Updating /etc/caddy/Caddyfile..."
cat << EOF > /etc/caddy/Caddyfile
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

# 10. Systemd services
echo "--> Installing systemd services..."
if [ -f "/opt/agent_amar/backend/aws/agent-amar-api.service" ]; then
    cp -f /opt/agent_amar/backend/aws/agent-amar-api.service /etc/systemd/system/
fi
if [ -f "/opt/agent_amar/backend/aws/agent-amar-worker.service" ]; then
    cp -f /opt/agent_amar/backend/aws/agent-amar-worker.service /etc/systemd/system/
fi

systemctl daemon-reload
echo "--> Restarting services..."
systemctl restart caddy
systemctl restart agent-amar-api
systemctl restart agent-amar-worker
systemctl enable caddy agent-amar-api agent-amar-worker

echo "--> Verifying local service health..."
sleep 3
curl -fsS http://127.0.0.1:8000/health || echo "API service is starting up..."

echo "=== Remote Deploy Completed Successfully ==="
