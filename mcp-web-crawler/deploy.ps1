# Deploy MCP Web Crawler to Google Cloud Run using Cloud Build (Windows PowerShell)
# Usage: .\deploy.ps1

$ErrorActionPreference = "Stop"

$PROJECT_ID = "flurf-492117"
$REGION = "us-central1"
$SERVICE_ACCOUNT_KEY = "C:\Users\ADITHYA AS\Downloads\flurf-492117-56bf1cebc98f.json"

Write-Host "=== Authenticating with service account ===" -ForegroundColor Cyan
gcloud auth activate-service-account --key-file="$SERVICE_ACCOUNT_KEY"
gcloud config set project $PROJECT_ID

Write-Host "=== Submitting build to Cloud Build ===" -ForegroundColor Cyan
gcloud builds submit --config cloudbuild.yaml --substitutions _REGION=$REGION .

Write-Host "=== Deployment complete ===" -ForegroundColor Green
gcloud run services describe mcp-web-crawler --region $REGION --format="value(status.url)"
