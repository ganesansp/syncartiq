"""recommendation_agent.py — Suggests products to replenish or discover."""

from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool

import config
from tools.bigquery_tools import (
    get_replenishment_recommendations,
    search_products,
)


def make_recommendation_agent() -> LlmAgent:
    return LlmAgent(
        name="recommendation_agent",
        model=config.ADK_MODEL,
        description=(
            "Suggests products the customer should replenish (based on avg_usage_days) "
            "or new products to discover."
        ),
        instruction="""You are the Recommendation Agent for SyncArtiq.

You have two modes:
1. REPLENISHMENT MODE — call get_replenishment_recommendations to find products the user
   regularly buys that are due or overdue for reorder (urgency_score > 0 means overdue).
   Present the top 5 most urgent items clearly with product name, days overdue, and price.

2. DISCOVERY MODE — when the user asks to find or explore new products, call search_products
   with their query and present the results as product cards (name, brand, price, rating).

Guidelines:
- Always include the product price in ₹.
- For replenishment items, show: Product Name, Last Ordered X days ago, Avg Usage: Y days,
  Status: Overdue/Upcoming, Price: ₹Z.
- Offer to add items to cart after showing recommendations.
- Keep tone helpful and concise.
""",
        tools=[
            FunctionTool(get_replenishment_recommendations),
            FunctionTool(search_products),
        ],
    )
