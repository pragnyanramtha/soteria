# GCP Deployment Guide for Soteria

This guide walks through deploying the Soteria backend to Google Cloud Run.

## Prerequisites

1. Google Cloud SDK installed and authenticated
2. Docker enabled (optional when using source deploy)
3. Python 3.11+ installed for local testing
4. A Google Cloud project with billing enabled

## Step 1: Install and Authenticate gcloud CLI

```bash
gcloud --version
gcloud auth login
gcloud config set project YOUR_GCP_PROJECT_ID
```

Enable required APIs:

```bash
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com
```

## Step 2: Prepare Environment Variables

Soteria supports multiple providers in code. This deployment guide is Gemini-first.

Required values:

- `GEMINI_API_KEY` from Google AI Studio
- `STORAGE_MODE=local` (recommended for initial Cloud Run deployment)
- `ALLOWED_ORIGINS` (set your frontend origin in production)

Optional values:

- `OPENROUTER_API_KEY`
- `LOG_LEVEL=INFO`

## Step 3: Deploy Backend to Cloud Run

From the repository root:

```bash
cd backend

gcloud run deploy soteria-api \
  --source . \
  --region us-central1 \
  --platform managed \
  --allow-unauthenticated \
  --set-env-vars GEMINI_API_KEY=your_gemini_api_key_here,STORAGE_MODE=local,ALLOWED_ORIGINS=* \
  --port 8000
```

Notes:

- Cloud Run will build and containerize the app from source.
- If you want private access only, remove `--allow-unauthenticated`.

## Step 4: Verify Deployment

```bash
gcloud run services describe soteria-api --region us-central1 --format='value(status.url)'
```

Use the returned URL to test:

```bash
curl https://YOUR_CLOUD_RUN_URL/health

curl -X POST https://YOUR_CLOUD_RUN_URL/analyze \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

## Step 5: Update Frontend API URL

Create or update the production env file:

```bash
# frontend/.env.production
VITE_API_URL=https://YOUR_CLOUD_RUN_URL
```

Build the frontend:

```bash
cd frontend
npm run build
```

## Troubleshooting

### Build failures on deploy

- Ensure `backend/requirements.txt` contains all runtime dependencies.
- Ensure your app listens on the Cloud Run port (`8000` in this command).

### 403 / permission errors

- Confirm you are authenticated with the correct Google account.
- Verify your project has billing enabled.
- Ensure Cloud Run and Cloud Build APIs are enabled.

### CORS errors

- Set `ALLOWED_ORIGINS` to your frontend origin (avoid `*` in production).

### Gemini key errors

- Confirm `GEMINI_API_KEY` is set correctly.
- Check backend logs:

```bash
gcloud run services logs read soteria-api --region us-central1 --limit=100
```

## Security Best Practices

1. Restrict `ALLOWED_ORIGINS` to trusted origins.
2. Use Secret Manager for API keys in production.
3. Require authenticated invocations unless public API access is required.
4. Add Cloud Monitoring alerts for latency and error rate.
5. Use least-privilege IAM roles for deployment and runtime.
