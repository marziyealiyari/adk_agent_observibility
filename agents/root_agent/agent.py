from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.tools.bigquery import BigQueryToolset
import os
import sys
from google.genai import types
import google.auth
from google.adk.tools.bigquery.config import BigQueryToolConfig, WriteMode
from google.adk.plugins.bigquery_agent_analytics_plugin import (
    BigQueryAgentAnalyticsPlugin,
)
from google.adk.tools import google_search
from google.adk.tools.bigquery import BigQueryCredentialsConfig
from google.adk.agents.remote_a2a_agent import (
    AGENT_CARD_WELL_KNOWN_PATH,
    RemoteA2aAgent,
)
load_dotenv()

credentials, PROJECT_ID = google.auth.default(
    scopes=["https://www.googleapis.com/auth/cloud-platform"]
)

if not PROJECT_ID:
    PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT")
    print("Warning: Could not determine GOOGLE_CLOUD_PROJECT from credentials or environment. Agent may fail.", file=sys.stderr)

DATASET_ID = os.environ.get("BQ_ANALYTICS_DATASET_ID", "adk_agent_analytics")
TABLE_ID = os.environ.get("BQ_ANALYTICS_TABLE_ID", "agent_events")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "europe-north1")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")


# --- Initialize the Plugin ---
plugins = []
bq_logging_plugin = BigQueryAgentAnalyticsPlugin(
    project_id=PROJECT_ID,
    dataset_id=DATASET_ID,
    table_id=TABLE_ID,
    location=LOCATION,
)
plugins.append(bq_logging_plugin)

# --- Initialize Tools & Model ---
# ---------------------------------------------------------------
# 1. Sub-agent: products, prices and offers (BigQuery, read-only)
# ---------------------------------------------------------------
product_agent = Agent(
    name="product_agent",
    model=MODEL,
    description="Answers questions about products, prices, offers and stock.",
    instruction=(
        "Use google_search to answer questions about stores"
    ),
    tools=[google_search],
    generate_content_config=types.GenerateContentConfig(
        tool_config=types.ToolConfig(include_server_side_tool_invocations=True)
    ),
)
 
 
# ---------------------------------------------------------------
# 2. Sub-agent: store info (simple Python function as a tool)
# ---------------------------------------------------------------
store_agent = Agent(
    name="store_agent",
    model=MODEL,
    description="Answers questions about store locations and opening hours.",
    instruction="Use google_search to answer questions about stores.",
    tools=[google_search],
    generate_content_config=types.GenerateContentConfig(
        tool_config=types.ToolConfig(include_server_side_tool_invocations=True)
    ),
)
 
 
 
# ---------------------------------------------------------------
# Root agent: only routes
# ---------------------------------------------------------------
root_agent = Agent(
    name="coop_assistant",
    model=MODEL,
    description="Main customer assistant for Coop.",
    instruction=(
          "Route every request to exactly one agent:\n"
    "- Coop products, prices, offers -> product_agent\n"
    "- Store locations, opening hours -> store_agent\n"
    "Decide again on EVERY new user message, based on its topic. "
    "Do not rely on which agent answered last."
    "Never keep using the previous agent just because it answered last."
    ),
    sub_agents=[product_agent, store_agent],
)

# --- Create the App ---
app = App(
    name="agent_observability_bq",
    root_agent=root_agent,
    plugins=plugins,
)