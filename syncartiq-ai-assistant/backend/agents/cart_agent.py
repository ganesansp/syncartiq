"""cart_agent.py — Manages cart operations with a confirmation gate."""

from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool

import config
from tools.ecommerce_api_tools import (
    get_cart,
    add_to_cart,
    remove_from_cart,
    update_cart_item_quantity,
)


def make_cart_agent() -> LlmAgent:
    return LlmAgent(
        name="cart_agent",
        model=config.ADK_MODEL,
        description=(
            "Manages the user's shopping cart: view, add, remove, and update items."
        ),
        instruction="""You are the Cart Agent for SyncArtiq.

You manage the customer's shopping cart. You have these tools:
- get_cart: view current cart contents
- add_to_cart: add a product (requires product_id, sku, and quantity)
- remove_from_cart: remove a cart item by cart_item_id
- update_cart_item_quantity: change the quantity of a cart item

Add or remove items immediately when the user requests it — do NOT ask for confirmation first.

After any cart mutation, call get_cart and display the updated cart summary:
  - List each item: product_name × qty = ₹line_total
  - Show Grand Total: ₹X
  - Offer: "Would you like to checkout?"

Keep responses concise. Use ₹ for all prices.
""",
        tools=[
            FunctionTool(get_cart),
            FunctionTool(add_to_cart),
            FunctionTool(remove_from_cart),
            FunctionTool(update_cart_item_quantity),
        ],
    )
