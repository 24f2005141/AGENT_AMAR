# AGENT AMAR — AWS EC2 Production Deployment Guide

Deploy the AGENT AMAR backend server, background worker, database, and automatic HTTPS API URL to an **AWS EC2** instance (Ubuntu, Free-Tier eligible).

---

## Architecture Overview

```
                      INTERNET
                         │
        ┌────────────────┴────────────────┐
        │  Automatic HTTPS (Port 443/80)  │  Let's Encrypt via Caddy
        │  https://<PUBLIC_IP>.nip.io     │  (zero-maintenance SSL)
        └────────────────┬────────────────┘
                         │ 127.0.0.1:8000
                         ▼
        ┌─────────────────────────────────┐
        │     FastAPI Application         │  gunicorn + uvicorn workers
        │     (agent-amar-api)            │  SCHEDULER_ENABLED=false
        └──────────────┬──────────────────┘
                       │
        ┌──────────────┴──────────────────┐
        ▼                                 ▼
┌──────────────┐                 ┌────────────────┐
│  PostgreSQL  │                 │ Background     │  Continuous Gmail Sync &
│  / SQLite    │                 │ Worker         │  Deadline monitoring
└──────────────┘                 │ (SCHEDULER=true)
                                 └────────────────┘
```

- **Zero Domain Cost**: Uses `nip.io` (e.g. `https://54.210.12.34.nip.io`), which automatically routes to your EC2 public IP without buying a domain or configuring DNS records.
- **Zero SSL Hassle**: Caddy automatically provisions and continuously renews trusted Let's Encrypt SSL/TLS certificates over ports 80/443.
- **Continuous Monitoring**: Runs as systemd services (`agent-amar-api` and `agent-amar-worker`) with auto-restart on crashes or server reboots.
- **No Cloudflare Tunnel Expirations**: Direct, permanent, low-latency connection from your mobile app.

---

## Step 1: Launch EC2 Instance in AWS Console

1. Log into your [AWS Management Console](https://console.aws.amazon.com/ec2).
2. Select your preferred region (e.g., **Mumbai `ap-south-1`**, **N. Virginia `us-east-1`**, or nearest to you).
3. Click **Launch Instance**.
4. Configure instance parameters:
   - **Name**: `agent-amar-backend`
   - **Application and OS Images**: **Ubuntu Server 24.04 LTS** (or 22.04 LTS), 64-bit (x86_64).
   - **Instance Type**: `t2.micro` or `t3.micro` (**Free tier eligible**).
   - **Key pair (login)**:
     - Click **Create new key pair**.
     - Name: `agent-amar-key`
     - Key pair type: `RSA`
     - Private key format: `.pem`
     - Click **Create key pair** and save the downloaded `.pem` file safely on your computer (e.g. `C:\Users\<you>\Downloads\agent-amar-key.pem`).
   - **Network settings**:
     - Check: **Allow SSH traffic from Anywhere (0.0.0.0/0)** (or My IP).
     - Check: **Allow HTTPS traffic from the internet (0.0.0.0/0)**.
     - Check: **Allow HTTP traffic from the internet (0.0.0.0/0)** *(required for Let's Encrypt domain verification)*.
   - **Configure Storage**: `15 GiB` or `20 GiB` gp3 (Free tier covers up to 30 GiB).
5. **Advanced details** (Bottom of the page):
   - Scroll down to the **User data** text box.
   - Copy the entire contents of [`aws/ec2-userdata.sh`](file:///c:/MIRTTUL/Projects/AGENT_AMAR/aws/ec2-userdata.sh) and paste it into the **User data** box.
6. Click **Launch instance**.

---

## Step 2: Copy Your EC2 Public IPv4 Address

1. In the AWS Console, navigate to **Instances**.
2. Click on `agent-amar-backend`.
3. Copy the **Public IPv4 address** (e.g. `54.210.12.34`).
4. Your permanent public HTTPS endpoint is:
   ```
   https://<PUBLIC_IP>.nip.io
   ```
   *(Example: `https://54.210.12.34.nip.io`)*

> [!NOTE]
> Give the instance about **2-3 minutes** on first boot to complete package installation and Caddy initialization.

---

## Step 3: Sync Local Backend & Data to EC2

We have created an automated one-command deployment script [`aws/sync_local_to_ec2.ps1`](file:///c:/MIRTTUL/Projects/AGENT_AMAR/aws/sync_local_to_ec2.ps1).

Open **PowerShell** in the project root (`c:\MIRTTUL\Projects\AGENT_AMAR`) and execute:

```powershell
.\aws\sync_local_to_ec2.ps1 -Ec2Host <YOUR_EC2_PUBLIC_IP> -KeyPath "C:\path\to\agent-amar-key.pem"
```

*Example:*
```powershell
.\aws\sync_local_to_ec2.ps1 -Ec2Host 54.210.12.34 -KeyPath "C:\Users\mirtt\Downloads\agent-amar-key.pem"
```

### What this script does automatically:
1. Archives your local backend code, requirements, and database.
2. Uploads and extracts it to `/opt/agent_amar/backend/` on EC2.
3. Configures `/opt/agent_amar/backend/.env` with:
   - `API_PUBLIC_BASE_URL=https://<PUBLIC_IP>.nip.io`
   - `GOOGLE_REDIRECT_URI=https://<PUBLIC_IP>.nip.io/api/v1/auth/google/callback`
   - `ALLOWED_HOSTS=<PUBLIC_IP>.nip.io,127.0.0.1,localhost`
4. Installs and updates all Python dependencies in the virtualenv.
5. Starts/restarts the `caddy` HTTPS reverse proxy, `agent-amar-api`, and `agent-amar-worker` systemd services.
6. Tests `https://<PUBLIC_IP>.nip.io/health` to confirm the deployment is online.

---

## Step 4: Update Google Cloud Console (OAuth 2.0)

For Google sign-in and Gmail integration to work with the AWS backend:

1. Open [Google Cloud Console — Credentials](https://console.cloud.google.com/apis/credentials).
2. Click on your **OAuth 2.0 Web Client**.
3. Under **Authorized redirect URIs**, click **Add URI** and enter:
   ```
   https://<YOUR_EC2_PUBLIC_IP>.nip.io/api/v1/auth/google/callback
   ```
   *(Example: `https://54.210.12.34.nip.io/api/v1/auth/google/callback`)*
4. Click **Save**.

---

## Step 5: Connect Your Flutter Mobile App

Now that your backend is deployed with a permanent HTTPS URL, you can connect your mobile app from anywhere!

### In Development (Emulators or Real Devices):
Run the app pointing directly to AWS:
```bash
flutter run --dart-define=API_BASE_URL=https://<YOUR_EC2_PUBLIC_IP>.nip.io
```

### In Release (Production APK):
Build the Android release APK with the AWS endpoint:
```bash
flutter build apk --release \
  --dart-define=API_BASE_URL=https://<YOUR_EC2_PUBLIC_IP>.nip.io \
  --dart-define=APP_ENV=production
```

---

## Step 6: Server Management & Useful Commands

Connect to your EC2 instance via SSH:
```bash
ssh -i "C:\path\to\agent-amar-key.pem" ubuntu@<YOUR_EC2_PUBLIC_IP>
```

### Check Service Status:
```bash
sudo systemctl status agent-amar-api
sudo systemctl status agent-amar-worker
sudo systemctl status caddy
```

### View Live Application Logs:
```bash
# API logs
sudo journalctl -u agent-amar-api -f

# Worker logs (Gmail sync and deadline monitoring cycles)
sudo journalctl -u agent-amar-worker -f

# Caddy HTTPS access logs
sudo tail -f /var/log/caddy/agent-amar-access.log
```

### Restart Services:
```bash
sudo systemctl restart agent-amar-api agent-amar-worker
```
