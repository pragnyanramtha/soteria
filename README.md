# Soteria

A browser extension that makes AI read boring privacy policies. This system analyzes privacy policies and presents them through an intuitive interface with actionable insights.

<img width="11034" height="22765" alt="Mermaid Chart - Create complex, visual diagrams with text -2026-01-08-080404" src="https://github.com/user-attachments/assets/cd9dd860-5a63-4ae9-93b1-e85a9940bb3b" />


## 🚀 Features

- **Privacy Policy Analysis** - AI-powered analysis of privacy policies
- **Score** - Easy-to-understand 0-100 privacy score
- **Red Flags Detection** - Highlights concerning privacy practices
- **Action Items** - Personalized recommendations with one-click email templates
- **Smart Discovery** - Automatically finds privacy policies on any website
- **Caching** - Results are cached for instant repeat visits
- **API Key Pooling** - Automatic key rotation for rate limit resilience

### 🌐 Google Cloud Platform (GCP) Integration

**Enterprise-Grade Infrastructure with Full GCP Support:**

| Service | Feature | Status |
|---------|---------|--------|
| 🗄️ **Cloud Storage** | Distributed caching across regions | ✅ Implemented |
| 🔐 **Secret Manager** | Secure credential management | ✅ Implemented |
| 📊 **Cloud Logging** | Production monitoring & analytics | ✅ Implemented |
| 🔄 **Pub/Sub** | Async task processing | ✅ Implemented |
| 🎯 **Vertex AI** | Semantic embeddings & ML models | ✅ Implemented |
| 🔥 **Firebase** | Real-time database & analytics | ✅ Implemented |
| 🔍 **Custom Search** | Intelligent policy discovery | ✅ Implemented |
| 🚀 **Cloud Run** | Serverless deployment ready | ✅ Implemented |

---

## 📝 What's New - GCP Integration

**Version 2.0 - Full Google Cloud Platform Support**

### New Files Added

- **`service_gcp.py`** (427 lines) - Unified GCP services manager
  - Cloud Storage distributed cache
  - Secret Manager integration
  - Cloud Logging for production monitoring
  - Pub/Sub async task processing
  - Vertex AI embeddings

- **`service_firebase.py`** (315 lines) - Firebase integration
  - Realtime Database storage
  - Custom analytics events
  - User authentication & settings
  - Real-time data sync

- **`service_google_search.py`** (115 lines) - Enhanced policy discovery
  - Google Custom Search API integration
  - Site-specific policy search
  - Privacy contact email finder

- **`Dockerfile`** - Cloud Run ready container
- **`cloudbuild.yaml`** - Automated CI/CD pipeline
- **`.env.gcp`** - Complete GCP configuration template

### Updated Files

- **`requirements.txt`** (+15 packages)
  - google-cloud-storage
  - google-cloud-logging
  - google-cloud-pubsub
  - google-cloud-secret-manager
  - firebase-admin
  - google-cloud-aiplatform
  - And more GCP libraries

---

## Architecture

- **Frontend**: React-based Chrome extension (Manifest V3)
- **Backend**: Python FastAPI service (deployable on Google Cloud Run)
- **AI**: Gemini-first LLM with multi-model fallback
- **Storage**: Local JSON cache + **Google Cloud Storage** (optional)
- **Database**: Firebase Realtime Database (optional)
- **Logging**: Google Cloud Logging (optional)

### GCP Services Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Soteria Backend (FastAPI)               │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Google Cloud Platform Integration            │  │
│  ├──────────────────────────────────────────────────────┤  │
│  │                                                      │  │
│  │  📦 Cloud Storage    → Distributed caching          │  │
│  │  🔑 Secret Manager   → Secure credentials           │  │
│  │  📊 Cloud Logging    → Production monitoring         │  │
│  │  📤 Pub/Sub         → Async task processing          │  │
│  │  🎯 Vertex AI       → Semantic embeddings            │  │
│  │  🔥 Firebase        → Real-time analytics            │  │
│  │  🔍 Custom Search   → Policy discovery               │  │
│  │  🚀 Cloud Run       → Serverless deployment          │  │
│  │                                                      │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Prerequisites

- **Python 3.11+** - [Download Python](https://www.python.org/downloads/)
- **Node.js 18+** - [Download Node.js](https://nodejs.org/)
- **Gemini API Key** - [Get free API key](https://aistudio.google.com/)

## Quick Start

### 1. Clone the Repository

```bash
git clone git@github.com:pragnyanramtha/soteria.git
cd soteria
```

### 2. Configure API Credentials

1. Copy the example environment file:
   ```bash
   cp .env.example backend/.env
   ```

2. Edit `backend/.env` and add your Gemini API key:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

3. Get your API key from [Google AI Studio](https://aistudio.google.com/)

### 3. Install Dependencies

**Backend:**
```bash
cd backend
pip install -r requirements.txt
```

**Frontend:**
```bash
cd frontend
npm install
```

### 4. Start Development Environment

You need to run these commands in **separate terminal windows**:

**Terminal 1 - Backend API:**
```bash
cd backend
uvicorn main:app --reload --port 8000
```

**Terminal 2 - Extension Build:**
```bash
cd frontend
npm run dev
```

### 5. Load Extension in Chrome

1. Open Chrome and navigate to `chrome://extensions/`
2. Enable "Developer mode" (toggle in top-right corner)
3. Click "Load unpacked"
4. Select the `frontend/dist` directory
5. The extension icon should appear in your browser toolbar

## Project Structure

```
soteria/
├── frontend/              # Chrome extension (React + TypeScript)
│   ├── src/
│   │   ├── content/       # Content scripts for page scraping
│   │   └── popup/         # Popup UI components
│   │       └── components/
│   │           ├── Settings.tsx    # User settings modal
│   │           ├── TrafficLight.tsx
│   │           ├── Summary.tsx
│   │           ├── RedFlags.tsx
│   │           └── ActionItems.tsx
│   └── dist/              # Built extension (generated)
├── backend/               # FastAPI backend
│   ├── main.py            # API endpoints
│   ├── service_llm.py     # Gemini-first LLM integration
│   ├── service_discovery.py # Privacy policy discovery
│   ├── api_key_manager.py # API key pooling & rotation
│   ├── cache.py           # Cache manager (local)
│   ├── cache_cosmos.py    # Optional legacy Cosmos cache module
│   ├── models.py          # Pydantic data models
│   ├── keys.json          # API key pool storage
│   ├── cache.json         # Local cache (generated)
│   ├── function_app.py    # Optional serverless entry point
│   └── host.json          # Optional serverless config
├── shared/                # Shared TypeScript types
└── .env.example           # Environment template
```

## Usage

1. Visit any website (e.g., google.com, facebook.com)
2. Click the Soteria extension icon
3. The extension will:
   - Detect privacy policy links on the page
   - Extract and analyze the policy text
   - Display a traffic-light score (Green/Yellow/Red)
   - Show key concerns and recommended actions
4. Click **Settings** (gear icon) to add your name and API key

## User Settings

Click the **gear icon** in the extension header to configure:

- **Your Name**: Used to personalize email templates (replaces `[Your Name]`)
- **Gemini API Key**: Optional - use your own key for faster analysis

Your settings are stored locally in the browser and never sent to external servers (except the API key which is sent to the selected LLM provider for authentication).

## Development

### Backend Development

The backend runs on `http://localhost:8000` with hot-reload enabled.

**API Endpoints:**
- `POST /analyze` - Analyze privacy policy text
- `GET /health` - Health check
- `GET /discover_policy` - Discover policy URL for a domain

**Testing:**
```bash
cd backend
pytest tests/ -v
```

### Extension Development

The extension builds to `frontend/dist/` with hot-reload.

**Building for production:**
```bash
cd frontend
npm run build
```

**Testing:**
```bash
cd frontend
npm test
```

**Run all tests:**
```bash
cd frontend
npm run test:all
```

## Configuration

### Environment Variables (Backend)

Copy `.env.example` to `backend/.env` and configure:

```env
# Gemini API Configuration (REQUIRED)
GEMINI_API_KEY=your_gemini_api_key_here

# Storage Configuration
STORAGE_MODE=local              # local
CACHE_TTL_DAYS=30               # Cache expiration in days

# Optional
GOOGLE_SEARCH_API=your_key      # Fallback for policy discovery
ALLOWED_ORIGINS=*               # CORS configuration
LOG_LEVEL=INFO                  # DEBUG, INFO, WARNING, ERROR
```

### API Key Rotation

The backend supports automatic API key rotation:

1. **User keys** (from extension settings) are added to the pool
2. **Pool keys** are stored in `backend/keys.json`
3. On **429 rate limit errors**, the system rotates to the next key
4. Falls back to `.env` API keys only if pool is empty

---

## 🌐 Google Cloud Platform (GCP) Setup Guide

### Quick Start with GCP

**1. Copy GCP configuration template:**
```bash
cp .env.gcp backend/.env
```

**2. Configure your GCP resources** (see detailed sections below)

**3. Install GCP-enabled backend:**
```bash
cd backend
pip install -r requirements.txt
```

### GCP Services Configuration

#### 🔐 **Secret Manager** - Secure Credential Management

Safely store and retrieve API keys without environment variables:

```python
# In your backend code - automatic integration
from service_gcp import gcp_manager

# Retrieve secrets securely
gemini_key = await gcp_manager.secrets.get_secret("gemini-api-key")
openrouter_key = await gcp_manager.secrets.get_secret("openrouter-api-key")
```

**Setup:**
```env
GCP_PROJECT_ID=your-gcp-project-id
GCP_SECRETS_ENABLED=true
GCP_SECRET_GEMINI_API_KEY=soteria-gemini-key
GCP_SECRET_OPENROUTER_API_KEY=soteria-openrouter-key
```

**Commands:**
```bash
# Create secrets in Google Cloud Console or use gcloud
gcloud secrets create soteria-gemini-key --data-file=- <<< "your-gemini-key"
gcloud secrets create soteria-openrouter-key --data-file=- <<< "your-openrouter-key"
```

---

#### 🗄️ **Cloud Storage** - Distributed Cache

Replace local JSON cache with globally distributed Google Cloud Storage:

```python
from service_gcp import gcp_manager

# Automatic cache integration
cached = await gcp_manager.storage.get("policy-hash-123")
await gcp_manager.storage.set("policy-hash-123", analysis_result)
```

**Setup:**
```env
GCP_PROJECT_ID=your-gcp-project-id
GCP_CACHE_BUCKET=soteria-cache-${PROJECT_ID}
GCP_CACHE_TTL_DAYS=30
```

**Bucket creation:**
```bash
gsutil mb gs://soteria-cache-${PROJECT_ID}
gsutil lifecycle set - gs://soteria-cache-${PROJECT_ID} <<< '{
  "lifecycle": [{
    "action": {"type": "Delete"},
    "condition": {"age": 30}
  }]
}'
```

---

#### 📊 **Cloud Logging** - Production Monitoring

Monitor analysis performance and errors in real-time:

```python
from service_gcp import gcp_manager

# Automatic logging
await gcp_manager.logging.log_analysis(
    url="https://example.com/privacy",
    score=85,
    duration_ms=1234.5
)

# Error tracking
await gcp_manager.logging.log_error(
    error_message="Failed to analyze policy",
    context={"url": "..."}
)
```

**Setup:**
```env
GCP_PROJECT_ID=your-gcp-project-id
GCP_LOGGING_ENABLED=true
GCP_LOG_NAME=soteria-analysis
```

**View logs:**
```bash
gcloud logging read "resource.type=cloud_run_revision" --limit=50 --format=json
```

---

#### 📤 **Pub/Sub** - Async Task Processing

Process analyses asynchronously with Pub/Sub queuing:

```python
from service_gcp import gcp_manager

# Queue analysis task
await gcp_manager.pubsub.publish_analysis_task(
    url="https://example.com",
    task_id="task-uuid-123"
)

# Publish result when complete
await gcp_manager.pubsub.publish_analysis_result(
    task_id="task-uuid-123",
    result=analysis_result
)
```

**Setup:**
```env
GCP_PROJECT_ID=your-gcp-project-id
GCP_PUBSUB_ENABLED=true
GCP_PUBSUB_INPUT_TOPIC=soteria-analysis-tasks
GCP_PUBSUB_OUTPUT_TOPIC=soteria-analysis-results
```

**Create topics:**
```bash
gcloud pubsub topics create soteria-analysis-tasks
gcloud pubsub topics create soteria-analysis-results
gcloud pubsub subscriptions create soteria-analysis-worker \
  --topic=soteria-analysis-tasks
```

---

#### 🎯 **Vertex AI Embeddings** - Semantic Analysis

Find similar privacy policies using AI embeddings:

```python
from service_gcp import gcp_manager

# Generate embedding for policy
embedding = await gcp_manager.embeddings.embed_text(
    policy_text="This is the privacy policy text..."
)

# Find similar policies
similar = await gcp_manager.embeddings.find_similar_policies(
    embedding=embedding,
    threshold=0.85
)
```

**Setup:**
```env
GCP_PROJECT_ID=your-gcp-project-id
VERTEX_AI_ENABLED=true
VERTEX_AI_EMBEDDING_MODEL=text-embedding-004
```

---

#### 🔥 **Firebase** - Real-time Database & Analytics

Store analysis results and track user engagement with Firebase:

```python
from service_firebase import firebase_manager

# Store analysis
await firebase_manager.realtime_db.store_analysis_result(
    policy_url="https://example.com/privacy",
    result=analysis_result
)

# Log analytics event
await firebase_manager.analytics.log_analysis_event(
    policy_url="https://example.com",
    score=85,
    red_flags_count=3,
    duration_ms=1234.5
)

# Store user preferences
await firebase_manager.realtime_db.store_user_settings(
    user_id="firebase-uid",
    settings={"theme": "dark", "language": "en"}
)
```

**Setup:**
```env
FIREBASE_ENABLED=true
FIREBASE_PROJECT_ID=your-firebase-project-id
FIREBASE_DATABASE_URL=https://your-project.firebaseio.com
FIREBASE_CREDENTIALS_PATH=./firebase-key.json
```

**Get Firebase credentials:**
```bash
# Download service account from Firebase Console
# Settings → Service Accounts → Generate New Private Key
# Save as firebase-key.json
```

---

#### 🔍 **Custom Search API** - Intelligent Policy Discovery

Enhanced privacy policy discovery using Google Search:

```python
from service_google_search import google_search_service

# Search for privacy policy on domain
result = await google_search_service.search_site_privacy_policy(
    url="https://example.com"
)
# Returns: {"title": "...", "url": "...", "snippet": "..."}

# Find privacy contact email
email = await google_search_service.search_company_privacy_email(
    company_name="Example Company"
)
```

**Setup:**
```env
GOOGLE_SEARCH_API_KEY=your-google-search-api-key
GOOGLE_SEARCH_ENGINE_ID=your-custom-search-engine-id
```

**Get credentials:**
1. [Create Custom Search Engine](https://cse.google.com/cse/create/new)
2. [Get API Key](https://console.cloud.google.com/apis/credentials)
3. Add to `.env`

---

### Project Structure (Updated)

```
soteria/
├── frontend/                    # Chrome extension (React + TypeScript)
│   ├── src/
│   │   ├── content/            # Content scripts for page scraping
│   │   └── popup/              # Popup UI components
│   └── dist/                   # Built extension (generated)
│
├── backend/                    # FastAPI backend
│   ├── main.py                 # API endpoints
│   ├── service_llm.py          # Gemini-first LLM integration
│   ├── service_discovery.py    # Privacy policy discovery
│   ├── service_gcp.py          # 🌐 GCP services (NEW)
│   ├── service_google_search.py # 🔍 Google Search API (NEW)
│   ├── service_firebase.py     # 🔥 Firebase integration (NEW)
│   ├── api_key_manager.py      # API key pooling & rotation
│   ├── cache.py                # Cache manager (local)
│   ├── models.py               # Pydantic data models
│   ├── Dockerfile              # 🐳 Cloud Run deployment (NEW)
│   ├── requirements.txt        # Updated with GCP packages
│   └── tests/
│
├── cloudbuild.yaml             # 🚀 Cloud Run CI/CD pipeline (NEW)
├── .env.gcp                    # GCP configuration template (NEW)
├── .env.example                # Local development template
└── README.md                   # This file!
```

---

## 🔄 Local Development vs. GCP Production

Soteria supports both local development and cloud production:

### Local Development (No GCP)

```bash
# Install dependencies (no GCP packages needed)
cd backend
pip install -r requirements.txt

# Run locally
export GEMINI_API_KEY=your_key
uvicorn main:app --reload --port 8000
```

**What's used:**
- Local JSON cache (`cache.json`)
- Environment variable configuration
- Local file logging

---

### GCP Production (Full Stack)

```bash
# Install all dependencies including GCP
cd backend
pip install -r requirements.txt

# Deploy to Cloud Run
export GCP_PROJECT_ID=your-project
gcloud run deploy soteria-api --source . --region us-central1 ...
```

**What's used:**
- ☁️ Cloud Storage distributed cache
- 🔐 Secret Manager for credentials
- 📊 Cloud Logging for production monitoring
- 📤 Pub/Sub for async processing
- 🔥 Firebase for real-time data
- 🎯 Vertex AI for embeddings

---

### Graceful Fallbacks

All GCP services have graceful fallbacks for local development:

```python
# This works everywhere (with or without GCP)
from service_gcp import gcp_manager

# If GCP is not configured:
# - Uses local cache instead of Cloud Storage
# - Uses environment variables instead of Secret Manager
# - No logging overhead if Cloud Logging disabled
# - Works perfectly for local development!

if gcp_manager.is_enabled():
    # Use cloud services
    await gcp_manager.storage.set(key, data)
else:
    # Use local fallback
    cache_manager.set(key, data)
```

---

## Troubleshooting

### Backend won't start
- Verify Python 3.11+ is installed: `python --version`
- Check that all dependencies are installed: `pip install -r backend/requirements.txt`
- Ensure `.env` file exists with valid Gemini API key (GCP services optional)

### Extension won't load
- Verify Node.js 18+ is installed: `node --version`
- Check that dependencies are installed: `cd frontend && npm install`
- Ensure the extension is built: `npm run dev` or `npm run build`
- Check Chrome console for errors

### "Could not analyze policy" error
- Verify the backend is running on `http://localhost:8000`
- Check backend logs for errors
- Verify Gemini API key is correct
- Test the backend directly: `curl http://localhost:8000/health`

### Rate limit errors
- Add your own API key in extension settings
- Wait a few seconds and retry
- The system will automatically rotate to backup keys if available
- On GCP: increase Cloud Run concurrency limits

### Cache not working (Local)
- Check that `backend/cache.json` is being created
- Verify file permissions allow read/write
- Check backend logs for cache-related errors

### GCP Services not working
- Verify `GCP_PROJECT_ID` is set in `.env`
- Check that your service account has proper permissions
- Run: `gcloud auth application-default login`
- View GCP logs: `gcloud logging read --limit=50`

### Cloud Storage bucket access denied
```bash
# Grant IAM permissions
gsutil iam ch serviceAccount:soteria@${PROJECT_ID}.iam.gserviceaccount.com:objectCreator gs://soteria-cache-${PROJECT_ID}
gsutil iam ch serviceAccount:soteria@${PROJECT_ID}.iam.gserviceaccount.com:objectViewer gs://soteria-cache-${PROJECT_ID}
```

### Firebase authentication not working
- Verify `firebase-key.json` is in the correct location
- Check permissions on the file
- Ensure Firebase project is initialized
- Download new key from Firebase Console if needed

## Deployment

### 🚀 Google Cloud Run (Production) - Recommended

**Fully managed, serverless deployment with GCP integration:**

#### Prerequisites
```bash
# Install Google Cloud SDK
gcloud init
gcloud auth application-default login
```

#### Quick Deploy (1 command)

```bash
# Set your GCP project
export PROJECT_ID=your-gcp-project-id
gcloud config set project $PROJECT_ID

# Deploy directly
gcloud run deploy soteria-api \
  --source backend \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars=\
GCP_PROJECT_ID=$PROJECT_ID,\
GCP_REGION=us-central1,\
GCP_CACHE_BUCKET=soteria-cache-$PROJECT_ID,\
GEMINI_API_KEY=your_gemini_key_here,\
LOG_LEVEL=INFO \
  --memory=512Mi \
  --cpu=1 \
  --timeout=60 \
  --quiet
```

#### Automated CI/CD (Cloud Build)

Use included `cloudbuild.yaml` for automated deployments:

```bash
# Deploy from git (auto-builds and deploys on push)
gcloud builds submit --config cloudbuild.yaml

# View build logs
gcloud builds log --stream
```

#### With GCP Services (Full Stack)

```bash
# 1. Create Cloud Storage bucket for cache
gsutil mb gs://soteria-cache-$PROJECT_ID

# 2. Create Pub/Sub topics
gcloud pubsub topics create soteria-analysis-tasks
gcloud pubsub topics create soteria-analysis-results

# 3. Deploy with all GCP services enabled
gcloud run deploy soteria-api \
  --source backend \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars=\
GCP_PROJECT_ID=$PROJECT_ID,\
GCP_REGION=us-central1,\
GCP_CACHE_BUCKET=soteria-cache-$PROJECT_ID,\
GCP_STORAGE_ENABLED=true,\
GCP_LOGGING_ENABLED=true,\
GCP_PUBSUB_ENABLED=true,\
GEMINI_API_KEY=your_gemini_key_here \
  --memory=512Mi \
  --cpu=1 \
  --min-instances=1 \
  --max-instances=100 \
  --quiet
```

#### Get Cloud Run URL

```bash
# Retrieve your API URL
gcloud run services describe soteria-api --region us-central1 --format='value(status.url)'

# Update your extension's VITE_API_URL
export API_URL=$(gcloud run services describe soteria-api --region us-central1 --format='value(status.url)')
```

#### Monitor Deployment

```bash
# View logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=soteria-api" --limit=50

# View metrics
gcloud monitoring dashboards create --config-from-file=<(cat <<EOF
{
  "displayName": "Soteria API",
  "mosaicLayout": {
    "columns": 12,
    "tiles": [
      {
        "width": 6,
        "height": 4,
        "widget": {
          "title": "Cloud Run Requests/sec",
          "xyChart": {
            "dataSets": [{
              "timeSeriesQuery": {
                "timeSeriesFilter": {
                  "filter": "resource.type=\"cloud_run_revision\" resource.labels.service_name=\"soteria-api\""
                }
              }
            }]
          }
        }
      }
    ]
  }
}
EOF
)

# Check service status
gcloud run services describe soteria-api --region us-central1
```

---

### Local Deployment (Development)

1. **Install Google Cloud SDK**:
   ```bash
   gcloud --version
   ```

2. **Deploy backend** (without GCP services):
   ```bash
   cd backend
   gcloud run deploy soteria-api-local --source . --region us-central1 --allow-unauthenticated --set-env-vars GEMINI_API_KEY=your_gemini_api_key_here,STORAGE_MODE=local,ALLOWED_ORIGINS=*
   ```

3. **Update extension** to use the deployed URL instead of localhost

## Contributing

This project was created for the Microsoft Imagine Cup. Contributions are welcome!

**To contribute GCP features:**
1. Add new service to appropriate service module (`service_gcp.py` or `service_firebase.py`)
2. Add configuration to `.env.gcp`
3. Update README with usage examples
4. Submit PR with tests

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For issues and questions, please open an issue on GitHub.

---

# Contributions 

- pragnyanramtha

Open a pull request and become a contributor!
