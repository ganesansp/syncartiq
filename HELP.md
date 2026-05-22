# SynCartIQ — Production Reference

> For local development URLs and start commands see [HELP-LOCAL.md](HELP-LOCAL.md)

---

## Google Cloud Run Services

| Service | URL |
|---|---|
| **Storefront** | https://ecommerce-web-iuun5wm2ha-el.a.run.app |
| **AI Assistant** | https://ai-web-iuun5wm2ha-el.a.run.app |
| **Ecommerce API** | https://ecommerce-api-iuun5wm2ha-el.a.run.app |
| **AI API** | https://ai-api-iuun5wm2ha-el.a.run.app |
| **Admin Panel** | https://ecommerce-web-iuun5wm2ha-el.a.run.app/admin |
| **API Docs** | https://ecommerce-api-iuun5wm2ha-el.a.run.app/docs |
| **AI Docs** | https://ai-api-iuun5wm2ha-el.a.run.app/ai/docs |

---

## Logins

### Admin Panel

| Field | Value |
|---|---|
| Username | `admin` |
| Password | `syncartiq2025` |

### Seed User

| Field | Value |
|---|---|
| Email | `srameshdking@gmail.com` |
| Password | `Secret123!` |

---

## GCP Project

| Field | Value |
|---|---|
| Project ID | `syncartiq` |
| Region | `asia-south1` |
| Service Account | `syncartiq-cloudrun@syncartiq.iam.gserviceaccount.com` |
| Artifact Registry | `asia-south1-docker.pkg.dev/syncartiq/syncartiq` |

---

## Google Cloud Console

| Console Page | Link |
|---|---|
| **Cloud Run services** | https://console.cloud.google.com/run?project=syncartiq |
| **BigQuery** | https://console.cloud.google.com/bigquery?project=syncartiq |
| **Cloud Storage (images)** | https://console.cloud.google.com/storage/browser/syncartiq-product-images |
| **Secret Manager** | https://console.cloud.google.com/security/secret-manager?project=syncartiq |
| **Cloud Build history** | https://console.cloud.google.com/cloud-build/builds?project=syncartiq |
| **OAuth credentials** | https://console.cloud.google.com/apis/credentials?project=syncartiq |
| **Artifact Registry** | https://console.cloud.google.com/artifacts?project=syncartiq |

---

## BigQuery

| Dataset | Purpose |
|---|---|
| `syncartiq_ecommerce` | Production — read by the web app |
| `synthetic_fmcg_gan` | GAN-generated staging data |

**Region:** `asia-south1`

### Key tables

`products` · `categories` · `product_reviews` · `app_users` · `customer_profiles` · `customer_addresses` · `orders` · `order_items` · `order_status_history` · `carts` · `cart_items` · `payment_methods` · `shipping_methods`

---

## Cloud Storage

| Bucket | Purpose |
|---|---|
| `syncartiq-product-images` | Product images (uploaded from Amazon CDN) |

Public URL pattern: `https://storage.googleapis.com/syncartiq-product-images/products/<sha>.jpg`

---

## Google OAuth

| Field | Value |
|---|---|
| Client ID | `443817894289-esiit954adtm3l7lkc8crsluattro8av.apps.googleusercontent.com` |
| Authorized Origins | Cloud Run URLs + localhost:3000 · localhost:3001 |

Add new origins at: https://console.cloud.google.com/apis/credentials?project=syncartiq

---

## Secret Manager

| Secret name | Used by |
|---|---|
| `syncartiq-jwt-secret` | Ecommerce API + AI API |
| `syncartiq-google-client-secret` | Ecommerce API (OAuth) |
| `syncartiq-google-api-key` | AI API (Gemini) |
| `syncartiq-langfuse-public-key` | AI API (Langfuse tracing) |
| `syncartiq-langfuse-secret-key` | AI API (Langfuse tracing) |

---

## AI Observability — Langfuse

| Field | Value |
|---|---|
| Dashboard | https://cloud.langfuse.com |
| Keys location | `syncartiq-ai-assistant/backend/.env` |

---

## AI Model

| Field | Value |
|---|---|
| Model | `gemini-2.5-flash` |
| Provider | Google Gemini API (not Vertex AI) |
| ADK version | `google-adk>=1.0.0` |

---

## Deploy

```bash
./deploy.sh                   # full deploy (build + push + deploy all 4 services)
./deploy.sh --skip-build      # redeploy without rebuilding images
./deploy.sh --skip-secrets    # skip writing secrets to Secret Manager
```