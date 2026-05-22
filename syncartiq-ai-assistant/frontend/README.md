# SynCartIQ AI Assistant — Frontend

Standalone Next.js 14 chat UI for the SynCartIQ AI shopping assistant. Streams responses from the AI backend via SSE and renders interactive card components for products, orders, cart, and payment directly inside the chat window.

---

## Architecture

```
src/
├── app/
│   ├── page.tsx            # Root redirect → /chat
│   ├── login/page.tsx      # Login page (credentials sent to ecommerce backend)
│   └── chat/
│       ├── layout.tsx      # Chat layout wrapper
│       └── page.tsx        # Main chat page
│
├── components/
│   ├── chat/
│   │   ├── ChatWindow.tsx      # Message list + SSE streaming logic
│   │   ├── ChatInput.tsx       # Message input bar
│   │   ├── MessageBubble.tsx   # Parses fenced blocks → card components or rich text
│   │   └── cards/
│   │       ├── ProductCards.tsx        # Product search results tiles
│   │       ├── AddressCards.tsx        # Shipping address selection tiles
│   │       ├── OrderSummaryCard.tsx    # Pre-payment order review
│   │       ├── PaymentGatewayCard.tsx  # Inline UPI/COD payment (places order in browser)
│   │       ├── OrderHistoryCard.tsx    # Past orders with status badges and item list
│   │       └── CartCard.tsx            # Current cart with item images, totals, checkout link
│   └── sidebar/
│       └── Sidebar.tsx         # Replenishment panel + storefront link
│
├── context/
│   └── AuthContext.tsx         # JWT auth state — login, logout, token persistence
│
├── lib/
│   ├── ai-api.ts               # SSE streaming client for the AI backend
│   ├── message-parser.ts       # Parses fenced blocks from agent responses into typed segments
│   └── ecommerce-api.ts        # Ecommerce backend API client (auth + replenishment)
│
└── types/
    └── index.ts
```

---

## Prerequisites

- Node.js 18+
- Running instances of:
  - SynCartIQ ecommerce backend (`http://localhost:8000`)
  - SynCartIQ AI assistant backend (`http://localhost:8001`)

---

## Setup

```bash
cd syncartiq-ai-assistant/frontend
npm install
```

Create `.env.local`:

```env
NEXT_PUBLIC_AI_API_URL=http://localhost:8001
NEXT_PUBLIC_ECOMMERCE_API_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_STOREFRONT_URL=http://localhost:3000
NEXT_PUBLIC_GOOGLE_CLIENT_ID=your-google-oauth-client-id.apps.googleusercontent.com
```

```bash
npm run dev   # http://localhost:3001
```

---

## Key Features

### Streaming chat
Responses stream token-by-token via SSE. `streamChat()` in `src/lib/ai-api.ts` reads the `fetch` + `ReadableStream` response and updates the message bubble in place. Raw fenced blocks are shown as plain text during streaming; once the stream ends `MessageBubble` calls `parseMessage()` to replace them with interactive React components.

### Rich UI cards
The agent embeds structured JSON in fenced blocks. `message-parser.ts` splits each response into alternating text and card segments:

| Fenced block | Card component | What it shows |
|-------------|---------------|---------------|
| ` ```product-cards ``` ` | `ProductCards` | Product tiles with image, price, MRP, "Add to Cart" |
| ` ```address-cards ``` ` | `AddressCards` | Saved address tiles for checkout selection |
| ` ```order-summary ``` ` | `OrderSummaryCard` | Address, shipping, payment method, totals |
| ` ```payment-gateway ``` ` | `PaymentGatewayCard` | Inline UPI (QR / ID / app) or COD payment |
| ` ```order-history ``` ` | `OrderHistoryCard` | Past orders with status badge, items, "View details →" |
| ` ```cart-view ``` ` | `CartCard` | All cart items with images, totals, checkout link |

### Inline payment
`PaymentGatewayCard` calls `POST /checkout/session/{id}/place-order` directly from the browser. On success it shows a thank-you confirmation inside the card — no page redirect, no extra agent turn.

### JWT auth
Login credentials go to the ecommerce backend; the returned JWT is stored as `ai_access_token` in `localStorage` and forwarded as `Authorization: Bearer` on all AI API and payment calls.

### Replenishment sidebar
Calls `GET /ai/replenishment` on load to surface items the user should reorder, shown alongside the chat. The storefront link in the sidebar uses `NEXT_PUBLIC_STOREFRONT_URL` so it works in all environments.

---

## Full Stack Ports

| Service | Port |
|---------|------|
| This Next.js frontend | `3001` |
| Ecommerce Next.js frontend | `3000` |
| Ecommerce FastAPI backend | `8000` |
| AI Assistant FastAPI backend | `8001` |

---

## Building for Production

```bash
npm run build
npm start
```

In production this runs on Google Cloud Run. The Docker image is built via Cloud Build — see `cloudbuild.yaml` at the project root. The `NEXT_PUBLIC_STOREFRONT_URL` build argument must be set in Cloud Build substitutions so the "View orders" link resolves to the production storefront.
