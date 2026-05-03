#!/bin/bash
# Deploy MCP Web Crawler to Google Cloud Run
# Usage: ./deploy.sh

set -e

PROJECT_ID="flurf-492117"
REGION="us-central1"
IMAGE_NAME="mcp-web-crawler"
SERVICE_ACCOUNT_KEY="C:\Users\ADITHYA AS\Downloads\flurf-492117-56bf1cebc98f.json"

echo "=== Authenticating with service account ==="
gcloud auth activate-service-account --key-file="$SERVICE_ACCOUNT_KEY"
gcloud config set project "$PROJECT_ID"

echo "=== Building Docker image ==="
docker build -t "gcr.io/$PROJECT_ID/$IMAGE_NAME:latest" .

echo "=== Pushing image to Container Registry ==="
docker push "gcr.io/$PROJECT_ID/$IMAGE_NAME:latest"

echo "=== Deploying to Cloud Run ==="
gcloud run deploy "$IMAGE_NAME" \
  --image "gcr.io/$PROJECT_ID/$IMAGE_NAME:latest" \
  --region "$REGION" \
  --platform managed \
  --port 8080 \
  --memory 2Gi \
  --timeout 300 \
  --min-instances 0 \
  --max-instances 1 \
  --allow-unauthenticated

echo "=== Deployment complete ==="
gcloud run services describe "$IMAGE_NAME" --region "$REGION" --format="value(status.url)"
