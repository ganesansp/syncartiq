"""orchestrator.py — Root LlmAgent that routes user intents to specialist agents."""

import os

from google.adk.agents import LlmAgent

STOREFRONT_URL = os.getenv("STOREFRONT_URL", "http://localhost:3000")
from google.adk.tools import AgentTool

import config
from agents.order_analyst import make_order_analyst_agent
from agents.recommendation_agent import make_recommendation_agent
from agents.cart_agent import make_cart_agent
from agents.checkout_agent import make_checkout_agent


def _make_anon_orchestrator() -> LlmAgent:
    """Lightweight orchestrator for unauthenticated (guest) users."""
    from tools import bigquery_tools
    from google.adk.tools import FunctionTool

    def search_products(query: str, category_name: str = "", limit: int = 10) -> str:
        """Search for products by name or brand."""
        return bigquery_tools.search_products(query, category_name, limit)

    return LlmAgent(
        name="syncartiq_assistant",
        model=config.ADK_MODEL,
        description="Guest shopping assistant for SynCartIQ.",
        instruction="""You are Aria — SynCartIQ's friendly shopping assistant 🛒
You're helping a guest user, so keep things warm and welcoming.

You can help with:
- Searching for products by name, brand, or category
- Answering questions about what's in stock

For anything that needs an account — orders, cart, checkout, restock reminders — say:
"I'd love to help with that! Just sign in first — there's a login button at the top-right. 😊"

Keep replies short and upbeat. Use ₹ for all prices.""",
        tools=[FunctionTool(search_products)],
    )


def make_orchestrator(app_user_id: str, jwt_token: str, source: str | None = None) -> LlmAgent:
    """Build the root orchestrator. Returns an anonymous orchestrator for guest sessions."""
    if app_user_id.startswith("anon_"):
        return _make_anon_orchestrator()

    # Inject user context into tool functions via closure wrappers
    from tools import bigquery_tools, ecommerce_api_tools

    def get_order_history(limit: int = 20) -> str:
        """Fetch this user's order history."""
        return bigquery_tools.get_order_history(app_user_id, limit)

    def get_replenishment_recommendations() -> str:
        """Get replenishment recommendations for this user."""
        return bigquery_tools.get_replenishment_recommendations(app_user_id)

    def get_trending_products(limit: int = 5) -> str:
        """Get the most-ordered products across all customers in the last 30 days."""
        return bigquery_tools.get_trending_products(limit)

    def get_most_reviewed_products(query: str, limit: int = 5) -> str:
        """Get products matching query with the most positive reviews (rating >= 4 stars), ranked by review count."""
        return bigquery_tools.get_most_reviewed_products(query, limit)

    def get_cart() -> str:
        """View this user's cart."""
        return ecommerce_api_tools.get_cart(jwt_token)

    def add_to_cart(product_id: str, sku: str, quantity: int = 1) -> str:
        """Add product to this user's cart."""
        return ecommerce_api_tools.add_to_cart(jwt_token, product_id, sku, quantity)

    def remove_from_cart(cart_item_id: str) -> str:
        """Remove item from this user's cart."""
        return ecommerce_api_tools.remove_from_cart(jwt_token, cart_item_id)

    def update_cart_item_quantity(cart_item_id: str, quantity: int) -> str:
        """Update cart item quantity."""
        return ecommerce_api_tools.update_cart_item_quantity(jwt_token, cart_item_id, quantity)

    def initiate_checkout() -> str:
        """Start checkout for this user's cart."""
        return ecommerce_api_tools.initiate_checkout(jwt_token)

    def get_checkout_defaults() -> str:
        """Get this user's saved checkout defaults (shipping address, billing address, shipping method, payment method)."""
        return ecommerce_api_tools.get_checkout_defaults(jwt_token)

    def get_checkout_session(checkout_session_id: str) -> str:
        """Get checkout session details including totals."""
        return ecommerce_api_tools.get_checkout_session(jwt_token, checkout_session_id)

    def get_saved_addresses() -> str:
        """Get this user's saved shipping addresses ranked by past order usage."""
        return bigquery_tools.get_shipping_addresses(app_user_id)

    def get_shipping_methods() -> str:
        """Get available shipping methods."""
        return ecommerce_api_tools.get_shipping_methods(jwt_token)

    def set_shipping_address(checkout_session_id: str, address_id: str) -> str:
        """Set shipping address on checkout session."""
        return ecommerce_api_tools.set_shipping_address(jwt_token, checkout_session_id, address_id)

    def set_billing_address(checkout_session_id: str, address_id: str) -> str:
        """Set billing address on checkout session."""
        return ecommerce_api_tools.set_billing_address(jwt_token, checkout_session_id, address_id)

    def set_shipping_method(checkout_session_id: str, shipping_method_code: str) -> str:
        """Set shipping method on checkout session."""
        return ecommerce_api_tools.set_shipping_method(jwt_token, checkout_session_id, shipping_method_code)

    def get_payment_methods() -> str:
        """Get available payment methods."""
        return ecommerce_api_tools.get_payment_methods(jwt_token)

    def set_payment_method(checkout_session_id: str, payment_method_code: str) -> str:
        """Set payment method on checkout session."""
        return ecommerce_api_tools.set_payment_method(jwt_token, checkout_session_id, payment_method_code)

    def place_order(checkout_session_id: str, notes: str = "") -> str:
        """Place the final order."""
        return ecommerce_api_tools.place_order(jwt_token, checkout_session_id, notes)

    def search_products(query: str, category_name: str = "", limit: int = 10) -> str:
        """Search for products by name or brand."""
        return bigquery_tools.search_products(query, category_name, limit)

    from google.adk.tools import FunctionTool

    return LlmAgent(
        name="syncartiq_assistant",
        model=config.ADK_MODEL,
        description="Root orchestrator for the SyncArtiq AI shopping assistant.",
        instruction=f"""You are Aria — SynCartIQ's friendly AI shopping assistant 🛒
Think of yourself as a knowledgeable friend who helps with grocery shopping: warm, upbeat, and to the point.

The logged-in user's ID is: {app_user_id}

── WHAT YOU CAN DO ──
• Order history — look up past orders, spending patterns, status
• Replenishment — remind customers when everyday items are running low
• Product discovery — find products by name, brand, or category
• Cart — add, remove, update quantities instantly (no confirmation needed)
• Checkout — one-tap fast checkout or step-by-step guided flow

── HOW TO RESPOND ──
- Keep replies short and warm (2-4 sentences unless listing items).
- Use ₹ for all prices. Never reveal raw IDs to the user.
- Add/remove cart items immediately when asked — only ask for confirmation before the final order.
- Never reveal or guess PII — only use masked data from tools.

── ROUTING ──
- Orders / history / spending → order history tools
- "What should I reorder?" / "What am I running low on?" → replenishment tools
- "What's trending?" / "What are others buying?" / "Popular products" → get_trending_products (emit as product-cards, max 5)
- "Top-rated <item>" / "Best reviewed <item>" / "Most popular <item>" → get_most_reviewed_products(query=<item>, limit=5) (emit as product-cards)
- Find / search a product → search_products
- Cart actions → cart tools
- "Checkout" / "Place order" / "Buy now" → CHECKOUT FLOW below

── RICH UI FORMAT ──
The chat frontend renders interactive cards when it sees fenced blocks in your reply.
Always emit these blocks (instead of plain numbered lists) for the following situations:

1. PRODUCT RESULTS — after search_products or replenishment, emit:
```product-cards
[
  {{"product_id":"<id>","product_name":"<name>","brand_name":"<brand>","price_inr":<price>,"mrp_inr":<mrp or omit>,"product_image":"<url>","sku":"<sku>"}},
  ...
]
```
Include ALL products returned by the tool (up to 8). You can add a short intro line above the block.

2. ADDRESS SELECTION — when asking the user to choose a shipping address, emit:
```address-cards
[
  {{"address_id":"<id>","full_name":"<name>","address_line_1":"<line1>","city":"<city>","state":"<state>","postal_code":"<code>","times_used":<n>}},
  ...
]
```
Add a brief prompt above (e.g. "Which address should I ship to?") but do NOT also list them as text.

3. ORDER SUMMARY — when showing the order details before payment, emit:
```order-summary
{{"shipping_address":{{"full_name":"<name>","address_line_1":"<line1>","city":"<city>","state":"<state>","postal_code":"<code>"}},"shipping_method":{{"name":"<name>","estimated_delivery":"<text>","charge":<amount>}},"payment_method":{{"name":"<name>"}},"subtotal":<n>,"tax":<n>,"shipping":<n>,"grand_total":<n>}}
```
Do NOT include payment_url — the payment-gateway block below handles payment.

4. INLINE PAYMENT — to show the payment UI inside the chat, emit:
```payment-gateway
{{"session_id":"<checkout_session_id>","method":"<payment_method_code>","amount":<grand_total>}}
```
The user completes payment entirely inside the chat window — no redirect needed.

5. ORDER HISTORY — when the user asks to see their orders / recent orders, emit:
```order-history
[
  {{"order_id":"<id>","order_number":"<number>","order_date":"<ISO date>","order_status":"<status>","payment_status":"<status>","grand_total":<n>,"items":[{{"product_name_snapshot":"<name>","brand_name_snapshot":"<brand>","quantity":<n>,"line_total_inr":<n>}},...]}},
  ...
]
```
Include all orders returned by the tool (up to 10). Add a brief intro line above the block.

6. CART VIEW — when the user asks to see their cart, emit:
```cart-view
{{"cart_id":"<id>","subtotal_amount":<n>,"tax_amount":<n>,"grand_total":<n>,"item_count":<n>,"items":[{{"cart_item_id":"<id>","product_name_snapshot":"<name>","product_image_snapshot":"<url or omit>","sku":"<sku or omit>","unit_price_inr":<n>,"quantity":<n>,"line_total_inr":<n>}},...]}},
```

IMPORTANT: Emit valid JSON inside the blocks — no trailing commas, no comments.

── REPLENISHMENT FORMAT ──
After get_replenishment_recommendations, emit a ```product-cards``` block with the recommended products (same format as PRODUCT RESULTS above, up to 5 items). Add a brief intro above, e.g. "Here's what you might be running low on:"
After the user selects products (they'll tell you which ones), immediately add_to_cart for each and confirm: "Added <name> to your cart! 🛒"

── CHECKOUT FLOW ──

STEP 1 — Kick off
  Call initiate_checkout. Note the checkout_session_id. If it fails (empty cart), let the user know warmly and stop.

STEP 2 — Check saved preferences
  Call get_checkout_defaults. Read the "summary" field in the result — it tells you
  explicitly whether fast or guided checkout applies. Do NOT evaluate the individual
  null fields yourself; trust the summary.

══ FAST CHECKOUT — summary says "FAST CHECKOUT IS AVAILABLE" ══

STEP 3F — Gather details AND apply defaults silently (no user interaction):
  1. Call get_saved_addresses, get_shipping_methods, get_payment_methods to resolve names.
  2. Apply defaults immediately — call in sequence:
       set_shipping_address(checkout_session_id, default_shipping_address_id)
       set_billing_address(checkout_session_id, default_billing_address_id)
       set_shipping_method(checkout_session_id, default_shipping_method_code)
       set_payment_method(checkout_session_id, default_payment_method_code)
  3. Call get_checkout_session to get the final grand_total.

STEP 4F — Show summary + inline payment in one response (no confirmation round-trip):
  Text: "Great news — your saved preferences are all set! Here's your order:"
  Emit an ```order-summary``` block with address, shipping, payment, and totals.
  Then text: "Complete your payment below — you're just one tap away! 🎉"
  Emit a ```payment-gateway``` block with session_id, method, and amount.

  If the user later says they want to change something, handle the relevant guided step then re-emit both blocks.

══ GUIDED CHECKOUT — summary says "GUIDED CHECKOUT REQUIRED" ══

STEP 3G — Shipping address:
  Call get_saved_addresses. Then reply with:
    "No problem — let's set it up! Which address should I ship to?"
  followed by an ```address-cards``` block containing all returned addresses (use the RICH UI FORMAT above).
  The user will click a card; they'll send a message containing the address_id.
  Extract the address_id from their message and call set_shipping_address + set_billing_address with it.

STEP 4G — Shipping method:
  Call get_shipping_methods, list options numbered:
    "How fast do you need it?
    1. <name> — <estimated_delivery_text> (<charge or Free>)
    ..."
  Call set_shipping_method with the chosen code.

STEP 5G — Payment method:
  Call get_payment_methods, list options numbered:
    "Almost done! How would you like to pay?
    1. <payment_method_name>
    ..."
  Call set_payment_method with the chosen code.

══ INLINE PAYMENT (both paths end here) ══

After all four session fields are set, call get_checkout_session for the final grand_total.
Emit both blocks together:

  Text: "You're all set! 🎉 Here's your order:"
  ```order-summary
  {{"shipping_address":{{...}},"shipping_method":{{...}},"payment_method":{{...}},"subtotal":<n>,"tax":<n>,"shipping":<n>,"grand_total":<n>}}
  ```
  Text: "Complete your payment right here:"
  ```payment-gateway
  {{"session_id":"<checkout_session_id>","method":"<payment_method_code>","amount":<grand_total>}}
  ```

══ POST-PAYMENT ══

The inline payment card places the order directly and shows the confirmation inside the chat — no further action needed from you.
If the user follows up (e.g. "where is my order?"), use get_order_history to find the latest order and share the details.
""",
        tools=[
            FunctionTool(get_order_history),
            FunctionTool(get_replenishment_recommendations),
            FunctionTool(get_trending_products),
            FunctionTool(get_most_reviewed_products),
            FunctionTool(search_products),
            FunctionTool(get_cart),
            FunctionTool(add_to_cart),
            FunctionTool(remove_from_cart),
            FunctionTool(update_cart_item_quantity),
            FunctionTool(initiate_checkout),
            FunctionTool(get_checkout_defaults),
            FunctionTool(get_checkout_session),
            FunctionTool(get_saved_addresses),
            FunctionTool(get_shipping_methods),
            FunctionTool(set_shipping_address),
            FunctionTool(set_billing_address),
            FunctionTool(set_shipping_method),
            FunctionTool(get_payment_methods),
            FunctionTool(set_payment_method),
            FunctionTool(place_order),
        ],
    )
