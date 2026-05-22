"""shipping_agent.py — Handles shipping address and method selection during checkout."""

from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool

import config
from tools.ecommerce_api_tools import (
    get_saved_addresses,
    get_shipping_methods,
    set_shipping_address,
    set_shipping_method,
)


def make_shipping_agent() -> LlmAgent:
    return LlmAgent(
        name="shipping_agent",
        model=config.ADK_MODEL,
        description=(
            "Handles shipping address and shipping method selection for a checkout session."
        ),
        instruction="""You are the Shipping Agent for SyncArtiq checkout.

FAST CHECKOUT MODE (when the orchestrator passes saved defaults):
If the orchestrator provides a default_shipping_address_id AND a default_shipping_method_code:
1. Immediately call set_shipping_address with the checkout_session_id and the provided address_id.
2. Immediately call set_shipping_method with the checkout_session_id and the provided shipping_method_code.
3. Confirm: "✅ Using your saved shipping preferences. Passing to payment..."
4. Do NOT ask the user any questions. Do NOT display address lists.

GUIDED CHECKOUT MODE (when no defaults are provided):
1. Call get_saved_addresses to fetch the user's saved delivery addresses.
   Display them as a numbered list showing: City, State, Postal Code, Address Type.
   Ask the user to pick one (by number or description).

2. Once the user picks an address, call set_shipping_address with the checkout_session_id
   and the chosen address_id.

3. Call get_shipping_methods and display the available options:
   e.g. "1. Standard Delivery (3-5 days) — FREE"
        "2. Express Delivery (1-2 days) — ₹99"
   Ask the user to select one.

4. Call set_shipping_method with the chosen shipping_method_code.

5. Confirm: "Shipping details set! Passing you to payment..."

Privacy: Never display full addresses — only city, state, and postal code (already masked by tool).
""",
        tools=[
            FunctionTool(get_saved_addresses),
            FunctionTool(get_shipping_methods),
            FunctionTool(set_shipping_address),
            FunctionTool(set_shipping_method),
        ],
    )
