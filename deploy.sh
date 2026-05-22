#!/usr/bin/env bash
# deploy.sh — Deploy all SyncArtiq services to Google Cloud Run
# Uses Cloud Build for all image builds — no local Docker required.
# Usage: ./deploy.sh [--skip-secrets] [--skip-build]
set -euo pipefail

# ─── Config ───────────────────────────────────────────────────────────────────
PROJECT_ID="syncartiq"
REGION="asia-south1"
REPO="syncartiq"
REGISTRY="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPO}"
SA_NAME="syncartiq-cloudrun"
SA_EMAIL="${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"
GOOGLE_CLIENT_ID="443817894289-esiit954adtm3l7lkc8crsluattro8av.apps.googleusercontent.com"

SKIP_SECRETS=false
SKIP_BUILD=false
for arg in "$@"; do
  [[ "$arg" == "--skip-secrets" ]] && SKIP_SECRETS=true
  [[ "$arg" == "--skip-build"   ]] && SKIP_BUILD=true
done

echo "════════════════════════════════════════════════════════"
echo "  SyncArtiq — Google Cloud Run Deployment"
echo "  Project : $PROJECT_ID  |  Region : $REGION"
echo "  Builds  : Cloud Build (no local Docker needed)"
echo "════════════════════════════════════════════════════════"
echo

# ─── 1. Prerequisites ─────────────────────────────────────────────────────────
echo "[1/8] Checking prerequisites..."
command -v gcloud >/dev/null || { echo "ERROR: gcloud CLI not found. Install from https://cloud.google.com/sdk"; exit 1; }

gcloud config set project "$PROJECT_ID" --quiet

# ─── 2. Enable APIs ───────────────────────────────────────────────────────────
echo "[2/8] Enabling required GCP APIs..."
gcloud services enable \
  run.googleapis.com \
  artifactregistry.googleapis.com \
  cloudbuild.googleapis.com \
  secretmanager.googleapis.com \
  bigquery.googleapis.com \
  --quiet

# Grant Cloud Build SA permission to push to Artifact Registry and deploy Cloud Run
CB_SA="$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')@cloudbuild.gserviceaccount.com"
for role in roles/artifactregistry.writer roles/run.admin roles/iam.serviceAccountUser; do
  gcloud projects add-iam-policy-binding "$PROJECT_ID" \
    --member="serviceAccount:${CB_SA}" --role="$role" --quiet 2>/dev/null || true
done

# ─── 3. Artifact Registry ─────────────────────────────────────────────────────
echo "[3/8] Creating Artifact Registry repository (if needed)..."
gcloud artifacts repositories describe "$REPO" \
  --location="$REGION" --quiet 2>/dev/null || \
gcloud artifacts repositories create "$REPO" \
  --repository-format=docker \
  --location="$REGION" \
  --description="SyncArtiq container images" \
  --quiet

# ─── 4. Service Account ───────────────────────────────────────────────────────
echo "[4/8] Setting up Cloud Run service account..."
gcloud iam service-accounts describe "$SA_EMAIL" --quiet 2>/dev/null || \
gcloud iam service-accounts create "$SA_NAME" \
  --display-name="SyncArtiq Cloud Run SA" --quiet

for role in \
  roles/bigquery.dataEditor \
  roles/bigquery.jobUser \
  roles/secretmanager.secretAccessor; do
  gcloud projects add-iam-policy-binding "$PROJECT_ID" \
    --member="serviceAccount:${SA_EMAIL}" --role="$role" --quiet 2>/dev/null || true
done

# ─── 5. Secrets ───────────────────────────────────────────────────────────────
if [[ "$SKIP_SECRETS" == "false" ]]; then
  echo "[5/8] Storing secrets in Secret Manager..."

  store_secret() {
    local name="$1" value="$2"
    if gcloud secrets describe "$name" --quiet 2>/dev/null; then
      printf '%s' "$value" | gcloud secrets versions add "$name" --data-file=- --quiet
    else
      printf '%s' "$value" | gcloud secrets create "$name" \
        --data-file=- --replication-policy=automatic --quiet
    fi
    echo "  ✓ $name"
  }

  ECOM_ENV="syncartiq-ecommerce/backend/.env"
  AI_ENV="syncartiq-ai-assistant/backend/.env"

  JWT_SECRET=$(grep '^SECRET_KEY='              "$ECOM_ENV" | cut -d= -f2-)
  GOOGLE_SECRET=$(grep '^GOOGLE_CLIENT_SECRET=' "$ECOM_ENV" | cut -d= -f2-)
  GOOGLE_API_KEY=$(grep '^GOOGLE_API_KEY='      "$AI_ENV"  | cut -d= -f2-)
  LANGFUSE_PUB=$(grep '^LANGFUSE_PUBLIC_KEY='   "$AI_ENV"  | cut -d= -f2-)
  LANGFUSE_SEC=$(grep '^LANGFUSE_SECRET_KEY='   "$AI_ENV"  | cut -d= -f2-)

  store_secret "syncartiq-jwt-secret"              "$JWT_SECRET"
  store_secret "syncartiq-google-client-secret"    "$GOOGLE_SECRET"
  store_secret "syncartiq-google-api-key"          "$GOOGLE_API_KEY"
  [[ -n "$LANGFUSE_PUB" ]] && store_secret "syncartiq-langfuse-public-key" "$LANGFUSE_PUB"
  [[ -n "$LANGFUSE_SEC" ]] && store_secret "syncartiq-langfuse-secret-key" "$LANGFUSE_SEC"
else
  echo "[5/8] Skipping secrets (--skip-secrets passed)"
fi

# ─── Helper: build image via Cloud Build (no local Docker) ────────────────────
cb_build() {
  # cb_build <image-tag> <source-dir> [--build-arg KEY=VAL ...]
  local tag="$1" src="$2"; shift 2
  local image="${REGISTRY}/${tag}:latest"
  local tmpfile="/tmp/cloudbuild-${tag//\//-}-$$.yaml"

  # Write valid YAML line-by-line to avoid indentation issues
  {
    echo "steps:"
    echo "- name: 'gcr.io/cloud-builders/docker'"
    echo "  args:"
    echo "  - build"
    echo "  - -t"
    echo "  - '${image}'"
    while [[ $# -gt 0 ]]; do
      if [[ "$1" == "--build-arg" ]]; then
        echo "  - --build-arg"
        echo "  - '${2}'"
        shift 2
      else
        shift
      fi
    done
    echo "  - ."
    echo "images:"
    echo "- '${image}'"
    echo "options:"
    echo "  logging: CLOUD_LOGGING_ONLY"
  } > "$tmpfile"

  echo "  Submitting Cloud Build for ${tag}..."
  gcloud builds submit "$src" \
    --config="$tmpfile" \
    --region="$REGION"
  rm -f "$tmpfile"
  echo "  ✓ Built and pushed ${tag}"
}

# ─── 6. Build Backend Images ──────────────────────────────────────────────────
if [[ "$SKIP_BUILD" == "false" ]]; then
  echo "[6/8] Building backend images via Cloud Build..."
  cb_build "ecommerce-api" "syncartiq-ecommerce/backend"
  cb_build "ai-api"        "syncartiq-ai-assistant/backend"
else
  echo "[6/8] Skipping backend image build (--skip-build passed)"
fi

# ─── 7. Deploy Backends ───────────────────────────────────────────────────────
echo "[7/8] Deploying backends to Cloud Run..."

deploy_service() {
  local service="$1"; shift
  gcloud run deploy "$service" \
    --image="${REGISTRY}/${service}:latest" \
    --region="$REGION" \
    --platform=managed \
    --service-account="$SA_EMAIL" \
    --allow-unauthenticated \
    --min-instances=0 \
    --max-instances=5 \
    --memory=512Mi \
    --cpu=1 \
    --timeout=60 \
    --quiet \
    "$@"
  gcloud run services describe "$service" \
    --region="$REGION" --format="value(status.url)"
}

echo "  Deploying ecommerce-api..."
cat > /tmp/ecom-init.yaml <<EOF
BIGQUERY_PROJECT_ID: "${PROJECT_ID}"
BQ_DATASET: "syncartiq_ecommerce"
ALGORITHM: "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES: "10080"
GOOGLE_CLIENT_ID: "${GOOGLE_CLIENT_ID}"
TAX_RATE: "0.18"
FRONTEND_URL: "pending"
CORS_ORIGINS: '["*"]'
EOF
ECOM_API_URL=$(deploy_service "ecommerce-api" \
  --env-vars-file=/tmp/ecom-init.yaml \
  --update-secrets="SECRET_KEY=syncartiq-jwt-secret:latest,GOOGLE_CLIENT_SECRET=syncartiq-google-client-secret:latest")
rm -f /tmp/ecom-init.yaml
echo "  ✓ ecommerce-api: $ECOM_API_URL"

echo "  Deploying ai-api..."
LANGFUSE_HOST_VAL=$(grep '^LANGFUSE_HOST=' "$AI_ENV" | cut -d= -f2- || echo "https://cloud.langfuse.com")
AI_API_URL=$(deploy_service "ai-api" \
  --set-env-vars="GOOGLE_CLOUD_PROJECT=${PROJECT_ID},BQ_DATASET=syncartiq_ecommerce,JWT_ALGORITHM=HS256,ADK_MODEL=gemini-2.5-flash,GOOGLE_GENAI_USE_VERTEXAI=false,ECOMMERCE_API_URL=${ECOM_API_URL}/api/v1,CORS_ORIGINS=*,LANGFUSE_HOST=${LANGFUSE_HOST_VAL}" \
  --update-secrets="JWT_SECRET=syncartiq-jwt-secret:latest,GOOGLE_API_KEY=syncartiq-google-api-key:latest,LANGFUSE_PUBLIC_KEY=syncartiq-langfuse-public-key:latest,LANGFUSE_SECRET_KEY=syncartiq-langfuse-secret-key:latest")
echo "  ✓ ai-api: $AI_API_URL"

# ─── 8. Build + Deploy Frontends ──────────────────────────────────────────────
echo "[8/8] Building and deploying frontends via Cloud Build..."

echo "  Building ecommerce-web..."
cb_build "ecommerce-web" "syncartiq-ecommerce/frontend" \
  --build-arg "NEXT_PUBLIC_API_URL=${ECOM_API_URL}/api/v1" \
  --build-arg "NEXT_PUBLIC_AI_API_URL=${AI_API_URL}" \
  --build-arg "NEXT_PUBLIC_AI_ASSISTANT_URL=pending" \
  --build-arg "NEXT_PUBLIC_GOOGLE_CLIENT_ID=${GOOGLE_CLIENT_ID}"

ECOM_WEB_URL=$(deploy_service "ecommerce-web" \
  --min-instances=0 --max-instances=3)
echo "  ✓ ecommerce-web: $ECOM_WEB_URL"

echo "  Building ai-web..."
cb_build "ai-web" "syncartiq-ai-assistant/frontend" \
  --build-arg "NEXT_PUBLIC_AI_API_URL=${AI_API_URL}" \
  --build-arg "NEXT_PUBLIC_ECOMMERCE_API_URL=${ECOM_API_URL}/api/v1" \
  --build-arg "NEXT_PUBLIC_GOOGLE_CLIENT_ID=${GOOGLE_CLIENT_ID}"

AI_WEB_URL=$(deploy_service "ai-web" \
  --min-instances=0 --max-instances=3)
echo "  ✓ ai-web: $AI_WEB_URL"

# ─── Update CORS + rebuild ecommerce-web with real AI URL ─────────────────────
echo "  Updating CORS origins with real URLs..."

# Cloud Run services get two URL formats — include both in CORS
PROJECT_NUMBER=$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')
ECOM_WEB_URL2="https://ecommerce-web-${PROJECT_NUMBER}.${REGION}.run.app"
AI_WEB_URL2="https://ai-web-${PROJECT_NUMBER}.${REGION}.run.app"

# env-vars-file REPLACES all env vars, so include every non-secret var
cat > /tmp/ecom-cors.yaml <<EOF
BIGQUERY_PROJECT_ID: "${PROJECT_ID}"
BQ_DATASET: "syncartiq_ecommerce"
ALGORITHM: "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES: "10080"
GOOGLE_CLIENT_ID: "${GOOGLE_CLIENT_ID}"
TAX_RATE: "0.18"
FRONTEND_URL: "${ECOM_WEB_URL}"
CORS_ORIGINS: '["${ECOM_WEB_URL}","${ECOM_WEB_URL2}","${AI_WEB_URL}","${AI_WEB_URL2}"]'
EOF
gcloud run services update "ecommerce-api" \
  --region="$REGION" --env-vars-file=/tmp/ecom-cors.yaml --quiet

cat > /tmp/ai-cors.yaml <<EOF
GOOGLE_CLOUD_PROJECT: "${PROJECT_ID}"
BQ_DATASET: "syncartiq_ecommerce"
JWT_ALGORITHM: "HS256"
ADK_MODEL: "gemini-2.5-flash"
GOOGLE_GENAI_USE_VERTEXAI: "false"
ECOMMERCE_API_URL: "${ECOM_API_URL}/api/v1"
CORS_ORIGINS: "${ECOM_WEB_URL},${ECOM_WEB_URL2},${AI_WEB_URL},${AI_WEB_URL2}"
LANGFUSE_HOST: "${LANGFUSE_HOST_VAL}"
EOF
gcloud run services update "ai-api" \
  --region="$REGION" --env-vars-file=/tmp/ai-cors.yaml --quiet

rm -f /tmp/ecom-cors.yaml /tmp/ai-cors.yaml

echo "  Rebuilding ecommerce-web with final AI assistant URL..."
cb_build "ecommerce-web" "syncartiq-ecommerce/frontend" \
  --build-arg "NEXT_PUBLIC_API_URL=${ECOM_API_URL}/api/v1" \
  --build-arg "NEXT_PUBLIC_AI_API_URL=${AI_API_URL}" \
  --build-arg "NEXT_PUBLIC_AI_ASSISTANT_URL=${AI_WEB_URL}" \
  --build-arg "NEXT_PUBLIC_GOOGLE_CLIENT_ID=${GOOGLE_CLIENT_ID}"

gcloud run deploy "ecommerce-web" \
  --image="${REGISTRY}/ecommerce-web:latest" \
  --region="$REGION" --quiet

# ─── Summary ──────────────────────────────────────────────────────────────────
echo
echo "════════════════════════════════════════════════════════"
echo "  Deployment complete!"
echo "════════════════════════════════════════════════════════"
echo "  Storefront    : $ECOM_WEB_URL"
echo "  AI Assistant  : $AI_WEB_URL"
echo "  Ecommerce API : $ECOM_API_URL"
echo "  AI API        : $AI_API_URL"
echo "════════════════════════════════════════════════════════"
echo
echo "  ACTION REQUIRED — Add these to Google OAuth 2.0 Authorized Origins:"
echo "    $ECOM_WEB_URL"
echo "    $AI_WEB_URL"
echo "  Console: https://console.cloud.google.com/apis/credentials"
echo
