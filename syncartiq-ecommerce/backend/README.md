# syncartiq-ecommerce — Backend

FastAPI backend for the SynCartIQ FMCG e-commerce platform. Serves all storefront APIs (auth, catalog, cart, checkout, orders, account) plus a protected admin API with analytics.

---

## Architecture

```
app/
├── main.py              # FastAPI app — CORS, router mounting, lifespan
├── config.py            # Pydantic BaseSettings (reads .env / env vars)
├── dependencies.py      # FastAPI dependencies: get_db(), get_current_user(), require_admin()
│
├── core/
│   ├── bigquery_client.py   # BigQuery client singleton (injected via get_db)
│   ├── security.py          # JWT encode/decode, bcrypt password hashing
│   └── oauth.py             # Google ID token verification
│
├── repositories/            # Data-access layer — all SQL is in BigQuery StandardSQL
│   ├── base_repository.py   # _run_query(), _table() helpers
│   ├── user_repository.py
│   ├── customer_repository.py
│   ├── category_repository.py
│   ├── product_repository.py
│   ├── review_repository.py
│   ├── cart_repository.py
│   ├── checkout_repository.py
│   ├── order_repository.py
│   └── admin_repository.py  # Dashboard stats + analytics queries
│
├── services/                # Business logic — orchestrates repositories
│   ├── auth_service.py
│   ├── category_service.py
│   ├── product_service.py
│   ├── search_service.py
│   ├── cart_service.py
│   ├── customer_service.py
│   ├── checkout_service.py
│   ├── order_service.py
│   └── admin_service.py
│
├── routers/                 # HTTP handlers — thin, delegate to services
│   ├── auth.py              # /auth/*
│   ├── categories.py        # /categories/*
│   ├── products.py          # /products/*
│   ├── search.py            # /search
│   ├── cart.py              # /cart/*
│   ├── checkout.py          # /checkout/*
│   ├── orders.py            # /orders/*
│   ├── account.py           # /account/*
│   ├── reference.py         # /shipping-methods, /payment-methods
│   └── admin.py             # /admin/* — requires admin session
│
└── schemas/                 # Pydantic request/response models
    ├── user.py
    ├── product.py
    ├── order.py
    └── admin.py
```

---

## Setup

```bash
cd syncartiq-ecommerce/backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: `http://localhost:8000/docs`

---

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `BIGQUERY_PROJECT_ID` | Yes | — | GCP project ID |
| `BQ_DATASET` | No | `syncartiq_ecommerce` | BigQuery dataset name |
| `SECRET_KEY` | Yes | — | JWT signing secret (min 32 chars) |
| `ALGORITHM` | No | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | `10080` | Token lifetime (7 days) |
| `GOOGLE_CLIENT_ID` | Yes | — | OAuth 2.0 client ID |
| `GOOGLE_CLIENT_SECRET` | Yes | — | OAuth 2.0 client secret |
| `FRONTEND_URL` | No | `http://localhost:3000` | Used in CORS and email links |
| `CORS_ORIGINS` | No | `["http://localhost:3000"]` | JSON array of allowed origins |
| `TAX_RATE` | No | `0.18` | Applied to order subtotals |
| `ADMIN_USERNAME` | No | `admin` | Admin panel username |
| `ADMIN_PASSWORD` | No | — | Admin panel password |
| `STOREFRONT_URL` | No | same as FRONTEND_URL | Used for payment redirect links |

---

## Database Layer

All data is stored in Google BigQuery. The repository layer uses `google-cloud-bigquery` with parameterised queries (no string interpolation for user input). Authentication uses Application Default Credentials in production (Cloud Run service account) and `GOOGLE_APPLICATION_CREDENTIALS` locally.

### Key design choices

- **No ORM** — BigQuery doesn't support row-level transactions; direct SQL gives full control over query shape and cost.
- **Parameterised queries** — all user-supplied values go through `bigquery.ScalarQueryParameter` to prevent injection.
- **Flat rows** — BigQuery returns `RowIterator`; repositories convert rows to plain `dict` before returning to services.

---

## Admin API

The admin router (`/api/v1/admin/*`) is protected by HTTP Basic auth checked against `ADMIN_USERNAME` / `ADMIN_PASSWORD` in `.env`. It is separate from the JWT-based user auth used by the storefront.

### Analytics endpoint

`GET /api/v1/admin/analytics` runs four BigQuery queries and returns:

```json
{
  "monthly_revenue": [{ "month": "2025-05", "revenue": 36000.0, "orders": 36 }],
  "order_status":    [{ "status": "delivered", "count": 2580 }],
  "top_products":    [{ "name": "Rin Powder 7kg", "units_sold": 156, "revenue": 57234.0 }],
  "category_revenue":[{ "category": "Snacks", "revenue": 483151.0 }]
}
```

This powers the four recharts charts on the admin dashboard page.

---

## Deployment

The backend is containerised with the `Dockerfile` at the root of `backend/`. In production it runs on Google Cloud Run with secrets injected from Secret Manager. See the root `deploy.sh` for the full deployment flow.
