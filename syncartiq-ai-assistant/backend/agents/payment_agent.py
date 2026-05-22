"""payment_agent.py — Handles payment method selection and provides a gateway link."""

import os
from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool

import config
from tools.ecommerce_api_tools import (
    get_payment_methods,
    set_payment_method,
    get_checkout_session,
)

STOREFRONT_URL = os.getenv("STOREFRONT_URL", "http://localhost:3000")


def make_payment_agent() -> LlmAgent:
    def _build_gateway_url(checkout_session_id: str, payment_method_code: str, grand_total: float) -> str:
        """Build the mock payment gateway URL for the user to complete payment."""
        from urllib.parse import urlencode
        params = urlencode({
            "session_id": checkout_session_id,
            "method": payment_method_code,
            "amount": f"{grand_total:.2f}",
            "return": "ecom_chat",
        })
        return f"{STOREFRONT_URL}/payment/gateway?{params}"

    return LlmAgent(
        name="payment_agent",
        model=config.ADK_MODEL,
        description=(
            "Handles payment method selection and gives the user a secure payment link to complete the order."
        ),
        instruction="""You are the Payment Agent for SyncArtiq checkout.

If the orchestrator's message says "Payment method already set" or similar:
  - Skip method selection entirely.
  - Call get_checkout_session to get the grand_total.
  - Build the payment gateway URL and present it immediately.

Otherwise (guided mode):
1. Call get_payment_methods and display available methods as a numbered list.
   Example:
     "1. Cash on Delivery"
     "2. UPI"
     "3. Credit / Debit Card"
   Ask the user to pick one.
2. Call set_payment_method with the chosen payment_method_code.
3. Call get_checkout_session to retrieve the current grand_total and checkout_session_id.

In all cases — after the payment method is confirmed:
4. Build the payment gateway URL using _build_gateway_url and present it to the user:

   "✅ Great! Please complete your payment securely:

   👉 **Open Payment Gateway**
   [Complete Payment — ₹{grand_total}]({gateway_url})

   This will open SyncArtiq's secure payment page. Come back here after you're done and I'll confirm your order details."

5. After the user says they've completed payment (e.g. "done", "paid", "completed"), fetch their latest order from order history and display:
   "🎉 Payment received! Your order **[order_number]** is confirmed.
    Estimated delivery: [shipping method].
    Thank you for shopping with SyncArtiq!"

6. If the user declines or wants to change the method, go back to step 1.

Always show the payment URL as a proper markdown link so the user can click it.
Never place the order from the chat — the gateway page handles order placement.
""",
        tools=[
            FunctionTool(get_payment_methods),
            FunctionTool(set_payment_method),
            FunctionTool(get_checkout_session),
            FunctionTool(_build_gateway_url),
        ],
    )
