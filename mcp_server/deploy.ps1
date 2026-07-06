# Deploy ARES MCP Server to PCell OpenShift
# This script automates the deployment process

$ErrorActionPreference = "Stop"

Write-Host "=== ARES MCP Server - PCell Deployment ===" -ForegroundColor Cyan
Write-Host ""

# Check prerequisites
Write-Host "Checking prerequisites..." -ForegroundColor Yellow

# Check if oc is installed
try {
    $null = oc version 2>&1
    Write-Host "✓ OpenShift CLI (oc) installed" -ForegroundColor Green
} catch {
    Write-Host "✗ OpenShift CLI (oc) not found!" -ForegroundColor Red
    Write-Host "  Download from: https://pcell.ai.us.lmco.com" -ForegroundColor Yellow
    Write-Host "  See DEPLOY_TO_PCELL.md for instructions" -ForegroundColor Yellow
    exit 1
}

# Check if Docker is running
try {
    $null = docker ps 2>&1
    Write-Host "✓ Docker is running" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker is not running!" -ForegroundColor Red
    Write-Host "  Start Docker Desktop and try again" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "=== Step 1: Login to OpenShift ===" -ForegroundColor Cyan
Write-Host "Please login to OpenShift manually first:"
Write-Host "  Go to https://pcell.ai.us.lmco.com" -ForegroundColor Yellow
Write-Host "  Click your username -> Copy login command" -ForegroundColor Yellow
Write-Host "  Paste and run the 'oc login --token=...' command" -ForegroundColor Yellow
Write-Host ""
Read-Host "Press Enter after you've logged in"

# Verify login
$currentProject = oc project -q 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Not logged in to OpenShift!" -ForegroundColor Red
    Write-Host "  Please run: oc login --token=YOUR_TOKEN --server=https://api.pcell.ai.us.lmco.com:6443" -ForegroundColor Yellow
    exit 1
}

if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Login failed!" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "=== Step 2: Discover Namespace ===" -ForegroundColor Cyan
Write-Host "Available projects:"
oc projects

Write-Host ""
$NAMESPACE = Read-Host "Enter your namespace/project name"

if ([string]::IsNullOrWhiteSpace($NAMESPACE)) {
    Write-Host "✗ Namespace is required!" -ForegroundColor Red
    exit 1
}

Write-Host "Switching to project: $NAMESPACE"
oc project $NAMESPACE

if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Failed to switch to project!" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "=== Step 3: Find Image Pull Secret ===" -ForegroundColor Cyan
Write-Host "Searching for image pull secrets..."
$secrets = oc get secrets -o json | ConvertFrom-Json
$dockerSecrets = $secrets.items | Where-Object { $_.type -eq "kubernetes.io/dockerconfigjson" }

if ($dockerSecrets.Count -eq 0) {
    Write-Host "✗ No image pull secrets found!" -ForegroundColor Red
    Write-Host "  You may need to configure image registry in Panel" -ForegroundColor Yellow
    exit 1
}

Write-Host "Found image pull secrets:"
$dockerSecrets | ForEach-Object { Write-Host "  - $($_.metadata.name)" }

$SECRET_NAME = $dockerSecrets[0].metadata.name
Write-Host "Using: $SECRET_NAME" -ForegroundColor Green

Write-Host ""
Write-Host "=== Step 4: Build Docker Image ===" -ForegroundColor Cyan
Write-Host "Building ares-mcp-server:1.0.2..."
docker build -t ares-mcp-server:1.0.2 .

if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Docker build failed!" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "=== Step 5: Push to OpenShift Registry ===" -ForegroundColor Cyan
Write-Host "Logging in to OpenShift registry..."
oc registry login

$IMAGE_URL = "image-registry.openshift-image-registry.svc:5000/$NAMESPACE/ares-mcp-server:1.0.2"

Write-Host "Tagging image: $IMAGE_URL"
docker tag ares-mcp-server:1.0.2 $IMAGE_URL

Write-Host "Pushing image..."
docker push $IMAGE_URL

if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Image push failed!" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "=== Step 6: Update ksvc.yml ===" -ForegroundColor Cyan
$ksvcContent = Get-Content ksvc.yml -Raw
$ksvcContent = $ksvcContent -replace "REPLACE_WITH_YOUR_NAMESPACE", $NAMESPACE
$ksvcContent = $ksvcContent -replace "REPLACE_WITH_IMAGE_PULL_SECRET", $SECRET_NAME
$ksvcContent = $ksvcContent -replace "REPLACE_WITH_IMAGE_URL", $IMAGE_URL
$ksvcContent | Set-Content ksvc.yml

Write-Host "✓ Updated ksvc.yml with:"
Write-Host "  Namespace: $NAMESPACE"
Write-Host "  Secret: $SECRET_NAME"
Write-Host "  Image: $IMAGE_URL"

Write-Host ""
Write-Host "=== Step 7: Deploy to PCell ===" -ForegroundColor Cyan
Write-Host "Applying Knative manifest..."
oc apply -f ksvc.yml

if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Deployment failed!" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "=== Step 8: Verify Deployment ===" -ForegroundColor Cyan
Write-Host "Waiting for service to be ready..."
Start-Sleep -Seconds 5

oc get ksvc ares-stig-parser

Write-Host ""
Write-Host "Checking pods..."
oc get pods | Select-String "ares-stig-parser"

Write-Host ""
Write-Host "=== Deployment Complete! ===" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Wait 2-3 minutes for Genesis to discover your server"
Write-Host "2. Go to https://genesis.ai.us.lmco.com/tools"
Write-Host "3. Search for 'ares-stig-parser'"
Write-Host "4. Your tools (parse_ckl, parse_csv) should be visible!"
Write-Host ""
Write-Host "To view logs:" -ForegroundColor Yellow
Write-Host "  oc logs -l app=ares-stig-parser --tail=50"
Write-Host ""
Write-Host "To check status:" -ForegroundColor Yellow
Write-Host "  oc get ksvc ares-stig-parser"
