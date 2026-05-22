# SynCartIQ AI Assistant — Backend

Conversational AI shopping assistant for the SynCartIQ FMCG platform. Built with [Google ADK](https://google.github.io/adk-docs/) and FastAPI. Provides order history, replenishment recommendations, product search, trending products, cart management, and inline checkout — all streamed over SSE.

---

## Architecture

```
backend/
├── main.py              # FastAPI app — SSE streaming endpoint, session lifecycle
├── config.py            # Environment variable loading (Pydantic BaseSettings)
├── session_manager.py   # ADK InMemorySessionService + JWT validation
├── observability.py     # Langfuse AI tracing (agent, generation, and tool spans)
│
├── agents/
│   └── orchestrator.py          # Root LlmAgent — all tools registered directly as FunctionTool closures
│                                # (sub-agent files exist for reference but are not wired)
│
└── tools/
    ├── bigquery_tools.py        # get_order_history, get_replenishment_recommendations,
    │                            # get_trending_products, get_most_reviewed_products, search_products,
    │                            # get_shipping_addresses, get_product_details
    ├── ecommerce_api_tools.py   # get_cart, add_to_cart, remove_from_cart, update_cart_item_quantity,
    │                            # initiate_checkout, get_checkout_defaults, get_checkout_session,
    │                            # get_saved_addresses, get_shipping_methods, set_shipping_address,
    │                            # set_billing_address, set_shipping_method, get_payment_methods,
    │                            # set_payment_method, place_order
    └── pii_tools.py             # PII masking utilities
```

---

## API Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `POST` | `/ai/session` | Optional | Create or retrieve a chat session |
| `POST` | `/ai/chat` | Optional* | Send a message — returns SSE stream |
| `GET` | `/ai/history/{session_id}` | ✓ | Conversation history for a session |
| `DELETE` | `/ai/session/{session_id}` | ✓ | Delete a session |
| `GET` | `/ai/replenishment` | ✓ | Top-5 replenishment items (direct JSON, no agent) |
| `GET` | `/health` | — | Health check |

\* `/ai/chat` accepts either `Authorization: Bearer <jwt>` (authenticated) or a `user_id` field in the request body (guest session).

### Chat request body

```json
{
  "message": "What should I restock?",
  "session_id": "optional-existing-session-id",
  "user_id": "anon_abc123",
  "source": "ecom_chat"
}
```

`source` controls post-checkout redirect: `"ecom_chat"` → storefront, `"ai_chat"` → AI assistant UI.

### SSE response format

```
data: {"type": "chunk",   "content": "Here are your recent orders…"}
data: {"type": "message", "content": "Full final response text"}
data: {"type": "done"}
```

---

## Orchestrator Design

The orchestrator is a single `LlmAgent` with all tools registered as `FunctionTool` closures. Each closure captures `app_user_id` and `jwt_token` from the session context so tools can make per-user calls without passing credentials explicitly.

### Intent routing (orchestrator prompt)

| Intent | Tool(s) called |
|--------|----------------|
| "What did I order?" / order history | `get_order_history` → emits `order-history` block |
| "What should I restock?" | `get_replenishment_recommendations` → emits `product-cards` block |
| "What's trending?" / "popular products" | `get_trending_products` → emits `product-cards` block (max 5) |
| "Top-rated \<item\>" / "best reviewed \<item\>" | `get_most_reviewed_products` → emits `product-cards` block (max 5) |
| Product search | `search_products` → emits `product-cards` block |
| "Show my cart" | `get_cart` → emits `cart-view` block |
| Cart add/remove | `add_to_cart` / `remove_from_cart` / `update_cart_item_quantity` |
| Checkout (fast path) | applies defaults silently → emits `order-summary` + `payment-gateway` blocks |
| Checkout (guided path) | step-by-step address/method selection → same terminal blocks |

### Rich UI format — fenced blocks

The frontend renders interactive card components when it sees these fenced blocks in the agent response:

| Block type | Card component | When emitted |
|------------|---------------|--------------|
| ` ```product-cards ``` ` | `ProductCards` | After product search, replenishment, or trending queries |
| ` ```address-cards ``` ` | `AddressCards` | During guided checkout address selection |
| ` ```order-summary ``` ` | `OrderSummaryCard` | Pre-payment order review |
| ` ```payment-gateway ``` ` | `PaymentGatewayCard` | Inline UPI/COD payment — places order without redirect |
| ` ```order-history ``` ` | `OrderHistoryCard` | When showing user's past orders |
| ` ```cart-view ``` ` | `CartCard` | When showing the current cart |

### Inline payment flow

1. Orchestrator calls checkout tools silently (fast checkout) or with user guidance (guided checkout).
2. Emits `order-summary` + `payment-gateway` blocks in a single response.
3. The `PaymentGatewayCard` React component calls `POST /checkout/session/{id}/place-order` directly from the browser — no agent roundtrip.
4. On success the card shows a thank-you confirmation inline (no user message bubble, no page redirect).

---

## Setup

### 1. Create a virtual environment

```bash
cd syncartiq-ai-assistant/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env`:

```env
# Required
GOOGLE_CLOUD_PROJECT=your-gcp-project-id
JWT_SECRET=your-jwt-secret-key        # Must match syncartiq-ecommerce SECRET_KEY
GOOGLE_API_KEY=your-gemini-api-key

# Optional (defaults shown)
BQ_DATASET=syncartiq_ecommerce
ECOMMERCE_API_URL=http://localhost:8000/api/v1
ADK_MODEL=gemini-2.5-flash
JWT_ALGORITHM=HS256
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
STOREFRONT_URL=http://localhost:3000

# Langfuse observability (leave blank to disable)
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_HOST=https://cloud.langfuse.com
```

### 3. Authenticate with Google Cloud

```bash
gcloud auth application-default login
```

### 4. Run the server

```bash
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

Interactive docs: `http://localhost:8001/ai/docs`

---

## BigQuery Tools

| Function | Description |
|----------|-------------|
| `get_order_history(app_user_id, limit)` | Last N orders with items for a user |
| `get_replenishment_recommendations(app_user_id)` | Items the user is likely running low on |
| `get_trending_products(limit)` | Most-ordered products across all customers in last 30 days |
| `get_most_reviewed_products(query, limit)` | Products matching query with avg_rating ≥ 4.0, ranked by review count |
| `search_products(query, category_name, limit)` | Full-text search on product name and brand |
| `get_shipping_addresses(app_user_id)` | User's saved addresses, ranked by past usage |
| `get_product_details(product_ids)` | Product detail lookup by ID list |

---

## Langfuse Observability

When `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` are set, every chat turn is traced in Langfuse:

- **Agent span** — one per turn: records `user_id`, `session_id`, input message, final response, source tag.
- **Generation span** — represents the LLM call with model name.
- **Tool spans** — one per ADK `function_call`/`function_response` pair: records tool name, arguments, and response.

Tracing uses the Langfuse v4 SDK directly (no OpenTelemetry instrumentor) to avoid async-generator context issues with SSE streaming. If the keys are absent or invalid, tracing is silently skipped and the chat API is unaffected.

---

## Environment Variable Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GOOGLE_CLOUD_PROJECT` | Yes | — | GCP project ID for BigQuery |
| `JWT_SECRET` | Yes | — | HS256 secret shared with ecommerce backend |
| `GOOGLE_API_KEY` | Yes | — | Gemini API key |
| `BQ_DATASET` | No | `syncartiq_ecommerce` | BigQuery dataset name |
| `ECOMMERCE_API_URL` | No | `http://localhost:8000/api/v1` | Ecommerce backend base URL |
| `STOREFRONT_URL` | No | `http://localhost:3000` | Used for post-payment "View orders" link |
| `ADK_MODEL` | No | `gemini-2.5-flash` | Gemini model used by the agent |
| `JWT_ALGORITHM` | No | `HS256` | JWT signing algorithm |
| `CORS_ORIGINS` | No | `http://localhost:3000` | Comma-separated allowed origins |
| `LANGFUSE_PUBLIC_KEY` | No | — | Langfuse public key (tracing disabled if absent) |
| `LANGFUSE_SECRET_KEY` | No | — | Langfuse secret key |
| `LANGFUSE_HOST` | No | `https://cloud.langfuse.com` | Langfuse server URL |

---

## Full Stack Ports

| Service | Port |
|---------|------|
| Ecommerce Next.js frontend | `3000` |
| AI Assistant Next.js frontend | `3001` |
| Ecommerce FastAPI backend | `8000` |
| AI Assistant FastAPI backend | `8001` |
