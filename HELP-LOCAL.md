# SynCartIQ — Local Development Reference

> For production URLs and Google Cloud details see [HELP.md](HELP.md)

---

## Services

| Service | URL | Notes |
|---|---|---|
| **Storefront** | http://localhost:3000 | Next.js — main shopping UI |
| **AI Assistant** | http://localhost:3001 | Next.js — standalone AI chat UI |
| **Ecommerce API** | http://localhost:8000 | FastAPI backend |
| **AI API** | http://localhost:8001 | FastAPI + Google ADK |
| **Ecommerce API Docs** | http://localhost:8000/docs | Swagger UI |
| **AI API Docs** | http://localhost:8001/ai/docs | Swagger UI |
| **Admin Panel** | http://localhost:3000/admin | Requires admin login — see below |
| **API Health** | http://localhost:8000/health | `{"status":"ok"}` |
| **AI Health** | http://localhost:8001/health | `{"status":"ok"}` |

---

## Logins

### Admin Panel

| Field | Value |
|---|---|
| Username | `admin` |
| Password | `syncartiq2025` |

### Storefront Seed User

| Field | Value |
|---|---|
| Email | `srameshdking@gmail.com` |
| Password | `Secret123!` |

> Sign in at http://localhost:3000/login or use Google OAuth.

---

## Start Commands

```bash
# Ecommerce API (port 8000)
cd syncartiq-ecommerce/backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# AI API (port 8001)
cd syncartiq-ai-assistant/backend
source .venv/bin/activate
uvicorn main:app --reload --host 0.0.0.0 --port 8001

# Storefront (port 3000)
cd syncartiq-ecommerce/frontend
npm run dev

# AI Assistant frontend (port 3001)
cd syncartiq-ai-assistant/frontend
npm run dev
```

---

## Synthetic Data

```bash
cd synthetic_data_generator
source .venv/bin/activate

python main.py --mode all       # generate everything (catalog + orders)
python main.py --mode catalog   # products, categories, reviews only
python main.py --mode orders    # users, orders, items (requires catalog first)
python main.py --mode sync      # promote synthetic_fmcg_gan → syncartiq_ecommerce
python main.py --mode clean     # drop and recreate all tables
python main.py --mode all --retrain   # force GAN re-training
```

---

## Google OAuth (shared with production)

| Field | Value |
|---|---|
| Client ID | `443817894289-esiit954adtm3l7lkc8crsluattro8av.apps.googleusercontent.com` |
| Authorized Origins | `localhost:3000` · `localhost:3001` |

---

## AI Observability — Langfuse

| Field | Value |
|---|---|
| Dashboard | https://cloud.langfuse.com |
| Keys location | `syncartiq-ai-assistant/backend/.env` |

Traces appear automatically after each AI chat turn when `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` are set.

---

## AI Model

| Field | Value |
|---|---|
| Model | `gemini-2.5-flash` |
| Provider | Google Gemini API (not Vertex AI) |
| Key location | `syncartiq-ai-assistant/backend/.env` → `GOOGLE_API_KEY` |
