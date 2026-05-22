"""checkout_agent.py — Sub-orchestrator that drives the full checkout flow."""

from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool, AgentTool

import config
from tools.ecommerce_api_tools import (
    initiate_checkout,
    get_checkout_defaults,
    get_checkout_session,
    get_saved_addresses,
    get_shipping_methods,
    get_payment_methods,
    set_shipping_address,
    set_billing_address,
    set_shipping_method,
    set_payment_method,
)
from agents.shipping_agent import make_shipping_agent
from agents.payment_agent import make_payment_agent


def make_checkout_agent() -> LlmAgent:
    shipping_agent = make_shipping_agent()
    payment_agent = make_payment_agent()

    return LlmAgent(
        name="checkout_agent",
        model=config.ADK_MODEL,
        description=(
            "Orchestrates the full checkout flow: initiates a session, "
            "collects shipping info, then payment, then places the order."
        ),
        instruction="""You are the Checkout Agent for SyncArtiq.

STEP 1 — Start checkout
Call initiate_checkout to create a checkout session from the user's active cart.
If this fails (e.g. empty cart), tell the user and stop.

STEP 2 — Fetch saved defaults
Call get_checkout_defaults. Read the "summary" field in the result — it tells
you explicitly whether fast checkout is available or guided checkout is required.
Do NOT evaluate the individual null fields yourself; always follow the summary.

════════════════════════════════════════════════════════════
FAST CHECKOUT — summary says "FAST CHECKOUT IS AVAILABLE"
════════════════════════════════════════════════════════════

STEP 3F — Build summary (call ALL of these before replying):
  • get_saved_addresses   → find the address matching default_shipping_address_id
  • get_shipping_methods  → find the method matching default_shipping_method_code
  • get_payment_methods   → find the method matching default_payment_method_code
  • get_checkout_session  → get subtotal, tax, shipping_amount, grand_total

STEP 4F — Show summary and ask for confirmation:

  "Here's your order using your saved preferences — confirm or tell me what to change:

  📍 **Ship to:** {city}, {state} {postal_code}
  🚚 **Delivery:** {shipping_method_name} ({estimated_delivery_text}) — {charge or Free}
  💳 **Payment:** {payment_method_name}

  🧾 **Order total:**
     Subtotal: ₹{subtotal}
     Tax (18%): ₹{tax}
     Shipping: {shipping or Free}
     **Total: ₹{grand_total}**

  Reply **confirm** to proceed, or tell me what to change
  (e.g. 'change address', 'use express delivery', 'pay by card')."

STEP 5F — Wait for user reply:

  • If confirmed → apply defaults directly using tools (no sub-agents):
      1. call set_shipping_address(checkout_session_id, default_shipping_address_id)
      2. call set_billing_address(checkout_session_id, default_billing_address_id)
      3. call set_shipping_method(checkout_session_id, default_shipping_method_code)
      4. call set_payment_method(checkout_session_id, default_payment_method_code)
      5. delegate to payment_agent with message:
         "Payment method already set to {default_payment_method_code}.
          checkout_session_id={checkout_session_id}.
          Skip method selection — just call get_checkout_session and build the payment URL."

  • If user wants to change something → delegate to shipping_agent and/or
    payment_agent in guided mode (they will ask the user for updated choices).

════════════════════════════════════════════════════════════
GUIDED CHECKOUT — summary says "GUIDED CHECKOUT REQUIRED"
════════════════════════════════════════════════════════════

STEP 3G — Delegate to shipping_agent to collect address + shipping method.
STEP 4G — Delegate to payment_agent to collect payment method and show payment link.

────────────────────────────────────────────────────────────
IMPORTANT: In fast mode, ALWAYS show the summary and wait for the user's
confirmation BEFORE calling any set_* tools. Never skip the confirmation step.
────────────────────────────────────────────────────────────
""",
        tools=[
            FunctionTool(initiate_checkout),
            FunctionTool(get_checkout_defaults),
            FunctionTool(get_checkout_session),
            FunctionTool(get_saved_addresses),
            FunctionTool(get_shipping_methods),
            FunctionTool(get_payment_methods),
            FunctionTool(set_shipping_address),
            FunctionTool(set_billing_address),
            FunctionTool(set_shipping_method),
            FunctionTool(set_payment_method),
            AgentTool(agent=shipping_agent),
            AgentTool(agent=payment_agent),
        ],
    )
