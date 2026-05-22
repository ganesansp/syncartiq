# syncartiq-ecommerce

A production-style full-stack FMCG e-commerce platform built with Next.js 14, FastAPI, and Google BigQuery.

---

## Project Overview

SynCartIQ Ecommerce is a complete FMCG shopping platform with a modern storefront, a robust FastAPI backend, and BigQuery as the database layer.

**Key capabilities:**
- Browse products by category (dropdown nav), brand, price range, and stock status
- Full-text product search with filters and sorting
- Cart management (add, update, remove items; mini-cart drawer)
- 5-step checkout flow (shipping → delivery → billing → payment → review)
- Simulated payment gateway with post-payment redirect
- User accounts: order history, saved addresses, profile management
- Email/password and Google OAuth 2.0 authentication
- AI chatbot drawer — streaming SSE chat with 8 suggestion chips; renders interactive cards for products, order history, cart view, and inline payment (UPI/COD) without leaving the storefront
- Admin panel (`/admin`) with product, order, and customer management plus an analytics dashboard (recharts)

---

## Architecture Overview

```
syncartiq-ecommerce/
├── frontend/          # Next.js 14 (App Router, TypeScript, Tailwind CSS)
├── backend/           # FastAPI (Python 3.11+, Pydantic v2)
└── database/          # BigQuery DDL schema files + init script
```

### Request Flow

```
Browser (Next.js SSR/CSR)
      ↓ HTTP (Axios, JWT Bearer)
FastAPI (/api/v1/*)
      ↓ google-cloud-bigquery SDK
Google BigQuery (dataset: syncartiq_ecommerce)
```

### Module Layout

**Backend:**
```
app/
├── main.py              # FastAPI app, CORS, router registration
├── config.py            # Pydantic BaseSettings (reads .env)
├── dependencies.py      # get_db(), get_current_user()
├── core/
│   ├── bigquery_client.py
│   ├── security.py      # JWT, bcrypt
│   └── oauth.py         # Google token verification
├── repositories/        # BigQuery data-access layer (one per domain)
├── services/            # Business logic (one per domain)
└── routers/             # HTTP route handlers (one per domain)
    ├── auth.py
    ├── categories.py
    ├── products.py
    ├── search.py
    ├── cart.py
    ├── checkout.py
    ├── orders.py
    ├── account.py
    ├── reference.py
    └── admin.py         # Admin-only endpoints (products, orders, customers, analytics)
```

**Frontend:**
```
src/
├── app/                 # Next.js App Router pages
│   ├── page.tsx         # Homepage with hero, "Try Asking" carousel, trending products
│   ├── search/          # Product search page
│   ├── categories/      # Category listing
│   ├── products/        # Product detail
│   ├── cart/            # Cart page
│   ├── checkout/        # Multi-step checkout
│   ├── payment/         # Payment gateway + confirmation
│   ├── order-confirmation/
│   ├── account/         # Profile, addresses, orders
│   └── admin/           # Admin panel (login, dashboard, products, orders, customers)
├── components/
│   ├── layout/          # Navbar (with categories dropdown), Footer
│   ├── chatbot/
│   │   ├── ChatbotIcon.tsx          # Floating button; listens for syncartiq:open-chat
│   │   ├── ChatbotDrawer.tsx        # SSE streaming chat; parses fenced blocks → cards
│   │   └── cards/
│   │       ├── ProductCards.tsx        # Product search result tiles
│   │       ├── AddressCards.tsx        # Shipping address selection tiles
│   │       ├── OrderSummaryCard.tsx    # Pre-payment order review
│   │       ├── PaymentGatewayCard.tsx  # Inline UPI/COD payment (no redirect)
│   │       ├── OrderHistoryCard.tsx    # Past orders with status badges
│   │       └── CartCard.tsx            # Current cart with totals + checkout link
│   ├── cart/            # MiniCart drawer, CartItem, CartSummary
│   ├── product/         # ProductCard, ProductGrid, ProductFilters
│   ├── common/          # SearchBar, StarRating, Breadcrumb, etc.
│   └── checkout/        # Step components, AddressForm, PaymentMethodForm
├── context/             # AuthContext, CartContext (with refreshCart)
├── lib/
│   ├── api.ts           # Axios client + all public API calls
│   ├── adminApi.ts      # Admin API client + analytics types
│   └── message-parser.ts  # Parses AI fenced blocks into typed segments (6 block types)
└── types/               # TypeScript interfaces
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14, TypeScript, Tailwind CSS, Axios, Recharts |
| Backend | Python 3.11+, FastAPI, Pydantic v2, Uvicorn |
| Database | Google BigQuery |
| Auth | JWT (python-jose), bcrypt (passlib), Google OAuth 2.0 |
| Deployment | Google Cloud Run (via Cloud Build) |

---

## Prerequisites

- Node.js 18+
- Python 3.11+
- Google Cloud project with BigQuery API enabled
- Application Default Credentials (`gcloud auth application-default login`)
- Google OAuth 2.0 Client ID

---

## BigQuery Setup

### 1. Enable BigQuery API

In Google Cloud Console, enable the BigQuery API for your project.

### 2. Initialize the Schema

```bash
cd database
pip install google-cloud-bigquery python-dotenv

export BIGQUERY_PROJECT_ID=your-project-id
export BQ_DATASET=syncartiq_ecommerce

python init_schema.py
```

This creates the `syncartiq_ecommerce` dataset and all 14 tables:

| Table | Purpose |
|-------|---------|
| `categories` | Product categories |
| `products` | Product catalog — pricing, stock, images |
| `product_reviews` | Customer reviews |
| `app_users` | Auth accounts |
| `customer_profiles` | Profile, loyalty status |
| `customer_addresses` | Saved delivery addresses |
| `carts` | Active shopping carts |
| `cart_items` | Items in carts |
| `checkout_sessions` | Multi-step checkout state |
| `payment_methods` | Supported payment methods |
| `shipping_methods` | Shipping options and rates |
| `orders` | Placed orders |
| `order_items` | Line items per order |
| `order_status_history` | Order status audit trail |

> The database starts blank. Use the `synthetic_data_generator` in this repo to seed products, orders, and customers.

---

## Environment Variables

### Backend (`backend/.env`)

```env
# Google Cloud
BIGQUERY_PROJECT_ID=your-gcp-project-id
BQ_DATASET=syncartiq_ecommerce

# JWT
SECRET_KEY=your-secret-key-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080

# Google OAuth
GOOGLE_CLIENT_ID=your-google-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-google-client-secret

# CORS
FRONTEND_URL=http://localhost:3000
CORS_ORIGINS=["http://localhost:3000","http://localhost:3001"]

# Tax
TAX_RATE=0.18
```

Generate a secure SECRET_KEY:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### Frontend (`frontend/.env.local`)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_AI_API_URL=http://localhost:8001
NEXT_PUBLIC_GOOGLE_CLIENT_ID=your-google-oauth-client-id.apps.googleusercontent.com
```

---

## How to Run

### Backend

```bash
cd syncartiq-ecommerce/backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in credentials
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: `http://localhost:8000/docs`

### Frontend

```bash
cd syncartiq-ecommerce/frontend
npm install
cp .env.example .env.local   # fill in vars
npm run dev
```

App: `http://localhost:3000` · Admin: `http://localhost:3000/admin`

---

## API Reference

All public endpoints are prefixed with `/api/v1`. Admin endpoints are at `/api/v1/admin`.

### Auth

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/auth/register` | — | Register with email/password |
| POST | `/auth/login` | — | Login, returns JWT |
| POST | `/auth/google` | — | Google OAuth login |
| GET | `/auth/me` | ✓ | Current user info |
| POST | `/auth/forgot-password` | — | Request password reset |
| POST | `/auth/reset-password` | — | Reset password with token |

### Catalog

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/categories` | — | List all categories |
| GET | `/categories/{slug}` | — | Category by slug |
| GET | `/products` | — | List products (filterable) |
| GET | `/products/{slug}` | — | Product detail |
| GET | `/products/{id}/reviews` | — | Product reviews |
| GET | `/search` | — | Full-text product search |

### Cart

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/cart` | ✓ | Get active cart |
| POST | `/cart/items` | ✓ | Add item to cart |
| PUT | `/cart/items/{id}` | ✓ | Update item quantity |
| DELETE | `/cart/items/{id}` | ✓ | Remove cart item |
| DELETE | `/cart` | ✓ | Clear entire cart |

### Checkout

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/checkout/session` | ✓ | Create checkout session |
| GET | `/checkout/session/{id}` | ✓ | Get session state |
| PUT | `/checkout/session/{id}/shipping-address` | ✓ | Set shipping address |
| PUT | `/checkout/session/{id}/billing-address` | ✓ | Set billing address |
| PUT | `/checkout/session/{id}/shipping-method` | ✓ | Set shipping method |
| PUT | `/checkout/session/{id}/payment-method` | ✓ | Set payment method |
| POST | `/checkout/session/{id}/place-order` | ✓ | Place the order |

### Orders & Account

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/orders` | ✓ | Order history |
| GET | `/orders/{id}` | ✓ | Order detail |
| GET | `/account/profile` | ✓ | Get profile |
| PUT | `/account/profile` | ✓ | Update profile |
| GET | `/account/addresses` | ✓ | List addresses |
| POST | `/account/addresses` | ✓ | Add address |
| PUT | `/account/addresses/{id}` | ✓ | Update address |
| DELETE | `/account/addresses/{id}` | ✓ | Delete address |
| GET | `/shipping-methods` | — | Available shipping methods |
| GET | `/payment-methods` | — | Available payment methods |

### Admin (Basic Auth via admin session)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/admin/dashboard` | KPI stats (products, orders, customers, revenue) |
| GET | `/admin/analytics` | Chart data (monthly revenue, order status, top products, category revenue) |
| GET | `/admin/products` | Paginated product list with search |
| POST | `/admin/products` | Create product |
| PUT | `/admin/products/{id}` | Update product |
| DELETE | `/admin/products/{id}` | Delete product |
| GET | `/admin/orders` | Paginated order list with status filter |
| PUT | `/admin/orders/{id}/status` | Update order status |
| GET | `/admin/customers` | Paginated customer list |
| POST | `/admin/customers` | Create customer |

---

## Key Flows

### Storefront

1. **Browse** — homepage hero + categories dropdown in navbar → category page → product detail
2. **Search** — search bar → `/search` page with filters (price, category, brand, stock)
3. **Cart** — "Add to Cart" → mini-cart drawer updates in real time; cart count in navbar
4. **Checkout** — 5-step flow (shipping → delivery → billing → payment → review) → payment gateway → order confirmation
5. **AI Chat** — floating chat icon opens drawer; 8 suggestion chips; responses stream via SSE; `message-parser.ts` replaces fenced blocks with interactive cards (products, orders, cart, inline payment); cart count refreshed automatically after mutations

### Admin Panel

1. Visit `/admin` → login with admin credentials
2. **Dashboard** — KPI cards + 4 recharts charts (monthly revenue bar, order status donut, top 10 products bar, category revenue donut)
3. **Products** — searchable table; create, edit, or delete products
4. **Orders** — filterable by status; update order status with remarks
5. **Customers** — searchable list; create new customer accounts

---

## Development Notes

- The BigQuery dataset starts completely blank. Run the `synthetic_data_generator` with `--mode all --retrain` then `--mode sync` to populate all tables.
- Shipping and payment methods fall back to hardcoded defaults when their tables are empty.
- The AI chatbot requires the `syncartiq-ai-assistant` backend running on port 8001.
- Cart state is kept in React context and re-fetched from the backend after AI chat mutations.
- Admin login is a separate credential (`admin` / configured password) stored in the backend `.env`.
