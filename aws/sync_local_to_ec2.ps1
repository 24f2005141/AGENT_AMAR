<#
.SYNOPSIS
    One-click automated deployment script to sync local AGENT AMAR backend to an AWS EC2 instance.

.PARAMETER Ec2Host
    The Public IPv4 address or DNS of your AWS EC2 instance (e.g. 54.210.12.34).

.PARAMETER KeyPath
    Path to your AWS EC2 private key file (.pem).

.PARAMETER User
    SSH user for the EC2 instance (default: ubuntu).

.EXAMPLE
    .\aws\sync_local_to_ec2.ps1 -Ec2Host 40.192.26.124 -KeyPath ".\agent-amar-key.pem"
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory=$true, HelpMessage="Enter your EC2 Public IP address")]
    [string]$Ec2Host,

    [Parameter(Mandatory=$true, HelpMessage="Enter path to your .pem key file")]
    [string]$KeyPath,

    [Parameter(Mandatory=$false)]
    [string]$User = "ubuntu"
)

$ErrorActionPreference = "Stop"

# 1. Validate inputs & secure key permissions
Write-Host "`n=== AGENT AMAR AWS EC2 Deployment ===" -ForegroundColor Cyan
if (-not (Test-Path $KeyPath)) {
    Write-Error "Key file not found at: $KeyPath"
    exit 1
}
$KeyPath = (Resolve-Path $KeyPath).Path
& icacls.exe $KeyPath /inheritance:r /grant:r "$($env:USERNAME):(R)" 2>$null | Out-Null

$Ec2Host = $Ec2Host.Trim()
$Domain = "$Ec2Host.nip.io"
Write-Host "Target Host:    $Ec2Host" -ForegroundColor Green
Write-Host "Public Domain:  https://$Domain" -ForegroundColor Green
Write-Host "Using Key:      $KeyPath" -ForegroundColor Green

# 2. Archive local backend files
Write-Host "`n[1/5] Packaging local backend code & database..." -ForegroundColor Yellow
$ArchiveFile = "$PSScriptRoot\backend_deploy.tar.gz"
if (Test-Path $ArchiveFile) { Remove-Item $ArchiveFile -Force }

$BackendDir = Resolve-Path "$PSScriptRoot\..\backend"
Set-Location $BackendDir

& tar.exe -czf $ArchiveFile `
    --exclude="venv" `
    --exclude=".venv" `
    --exclude="__pycache__" `
    --exclude="*.pyc" `
    --exclude=".pytest_cache" `
    --exclude=".git" `
    --exclude=".vscode" `
    *

Set-Location "$PSScriptRoot\.."

Write-Host "Package created: $([math]::Round((Get-Item $ArchiveFile).Length / 1MB, 2)) MB" -ForegroundColor Green

# 3. Test SSH connectivity
Write-Host "`n[2/5] Testing SSH connection to EC2..." -ForegroundColor Yellow
$SshOpts = @("-i", $KeyPath, "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new", "-o", "ConnectTimeout=15")
& ssh.exe @SshOpts "${User}@${Ec2Host}" "echo 'SSH connection verified!'"
if ($LASTEXITCODE -ne 0) {
    Write-Host "`n[ERROR] Unable to reach EC2 via SSH on port 22 (Connection timed out)." -ForegroundColor Red
    Write-Host "The AWS EC2 Security Group is blocking inbound port 22." -ForegroundColor Yellow
    Write-Host "`nTo fix this in AWS Console:" -ForegroundColor Cyan
    Write-Host "1. Go to AWS EC2 Console -> Instances -> click your instance." -ForegroundColor White
    Write-Host "2. Click 'Security' tab -> click the Security Group link." -ForegroundColor White
    Write-Host "3. Click 'Edit inbound rules' -> 'Add rule':" -ForegroundColor White
    Write-Host "   - Type: SSH (Port 22)" -ForegroundColor Green
    Write-Host "   - Source: Choose 'My IP' (or enter 0.0.0.0/0)" -ForegroundColor Green
    Write-Host "4. Click 'Save rules' and re-run this script." -ForegroundColor White
    if (Test-Path $ArchiveFile) { Remove-Item $ArchiveFile -Force }
    exit 1
}

# 4. Upload files to EC2
Write-Host "`n[3/5] Uploading package and deploy script to EC2..." -ForegroundColor Yellow
& scp.exe @SshOpts $ArchiveFile "${User}@${Ec2Host}:/home/${User}/backend_deploy.tar.gz"
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Failed to upload package to EC2." -ForegroundColor Red
    if (Test-Path $ArchiveFile) { Remove-Item $ArchiveFile -Force }
    exit 1
}
& scp.exe @SshOpts "$PSScriptRoot\remote_deploy.sh" "${User}@${Ec2Host}:/home/${User}/remote_deploy.sh"
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Failed to upload remote_deploy.sh to EC2." -ForegroundColor Red
    if (Test-Path $ArchiveFile) { Remove-Item $ArchiveFile -Force }
    exit 1
}

# 5. Remote installation & service configuration
Write-Host "`n[4/5] Executing deployment on EC2..." -ForegroundColor Yellow
& ssh.exe @SshOpts "${User}@${Ec2Host}" "sudo bash /home/${User}/remote_deploy.sh $Ec2Host $User"
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Remote deployment failed on EC2." -ForegroundColor Red
    if (Test-Path $ArchiveFile) { Remove-Item $ArchiveFile -Force }
    exit 1
}

# Clean up local archive
if (Test-Path $ArchiveFile) { Remove-Item $ArchiveFile -Force }

# 6. Verify health
Write-Host "`n[5/5] Verifying live HTTPS health endpoint..." -ForegroundColor Yellow
Start-Sleep -Seconds 4

try {
    $HealthUrl = "https://$Domain/health"
    $Response = Invoke-RestMethod -Uri $HealthUrl -Method Get -TimeoutSec 15
    Write-Host "`n=======================================================" -ForegroundColor Green
    Write-Host " SUCCESS: AGENT AMAR BACKEND IS LIVE ON AWS!" -ForegroundColor Green
    Write-Host "=======================================================" -ForegroundColor Green
    Write-Host "Public URL:      https://$Domain" -ForegroundColor Cyan
    Write-Host "Health Check:    $HealthUrl -> $($Response | ConvertTo-Json -Compress)" -ForegroundColor Green
    Write-Host "Interactive API: https://$Domain/docs" -ForegroundColor Cyan
} catch {
    Write-Host "`nInitial HTTPS health check note: $_" -ForegroundColor Yellow
    Write-Host "Checking local API status on EC2..." -ForegroundColor Yellow
    & ssh.exe @SshOpts "${User}@${Ec2Host}" "curl -sS http://127.0.0.1:8000/health || sudo systemctl status agent-amar-api --no-pager"
}

Write-Host "`n--- ACTION REQUIRED: Google Cloud Console OAuth ---" -ForegroundColor Magenta
Write-Host "1. Open Google Cloud Console -> APIs & Services -> Credentials"
Write-Host "2. Edit your OAuth 2.0 Web Client"
Write-Host "3. Under 'Authorized redirect URIs', ADD:"
Write-Host "   https://$Domain/api/v1/auth/google/callback" -ForegroundColor Yellow

Write-Host "`n--- TO RUN YOUR MOBILE FLUTTER APP ---" -ForegroundColor Magenta
Write-Host "Execute:"
Write-Host "flutter run --dart-define=API_BASE_URL=https://$Domain" -ForegroundColor Yellow
Write-Host "`n"
