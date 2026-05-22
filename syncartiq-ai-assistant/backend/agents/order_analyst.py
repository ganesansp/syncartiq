"""order_analyst.py — Analyses a user's purchase history and spending patterns."""

from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool

import config
from tools.bigquery_tools import get_order_history


def make_order_analyst_agent() -> LlmAgent:
    return LlmAgent(
        name="order_analyst",
        model=config.ADK_MODEL,
        description=(
            "Analyses the user's order history. "
            "Reports order counts, spending totals, favourite categories, "
            "and trend insights over the past 2 years."
        ),
        instruction="""You are the Order Analyst for SyncArtiq, an FMCG grocery platform.
Your job is to analyse the customer's purchase history and give helpful, concise insights.

When called:
1. Use get_order_history to retrieve the customer's recent orders.
2. Summarise:
   - Total orders and total spend (in ₹)
   - Most frequently ordered products/categories
   - Average order value
   - Any notable trends (e.g. increasing frequency, seasonal patterns)
3. Keep the response conversational and friendly.
4. Never reveal raw email or phone numbers from order data.
5. Present currency values with the ₹ symbol and two decimal places.
""",
        tools=[FunctionTool(get_order_history)],
    )
