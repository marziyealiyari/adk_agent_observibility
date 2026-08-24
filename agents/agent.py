import os
import sys
import google.auth
from dotenv import load_dotenv
from google.cloud import bigquery
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.plugins.bigquery_agent_analytics_plugin import (
    BigQueryAgentAnalyticsPlugin,
)
from google.adk.tools.bigquery import BigQueryToolset

load_dotenv()

os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "True")

credentials, PROJECT_ID = google.auth.default(
    scopes=["https://www.googleapis.com/auth/cloud-platform"]
)

if not PROJECT_ID:
    PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT")

if not PROJECT_ID:
    print(
        "Warning: Could not determine GOOGLE_CLOUD_PROJECT from credentials or environment. Agent may fail.",
        file=sys.stderr,
    )

DATASET_ID = os.environ.get("BQ_ANALYTICS_DATASET_ID", "adk_agent_analytics")
TABLE_ID = os.environ.get("BQ_ANALYTICS_TABLE_ID", "agent_events")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "europe-north1")

# --- NEW: Auto-create Dataset if it doesn't exist ---
def ensure_dataset_exists(project_id, dataset_id, location):
    """Create BigQuery dataset if it doesn't already exist."""
    client = bigquery.Client(project=project_id)
    dataset_ref = f"{project_id}.{dataset_id}"
    
    try:
        client.get_dataset(dataset_ref)
        print(f"✓ Dataset {dataset_ref} already exists.")
    except Exception as e:
        print(f"Creating dataset {dataset_ref}...")
        dataset = bigquery.Dataset(dataset_ref)
        dataset.location = location
        dataset = client.create_dataset(dataset, exists_ok=True)
        print(f"✓ Created dataset {client.project}.{dataset.dataset_id}")

# Call this before initializing the plugin
ensure_dataset_exists(PROJECT_ID, DATASET_ID, LOCATION)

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
tools = []
bigquery_toolset = BigQueryToolset()
tools.append(bigquery_toolset)

root_agent = Agent(
    model="gemini-2.5-flash",
    name="agent_observability_bq",
    description="An agent that demonstrates observability via logging to Google BigQuery.",
    instruction="""
    You are a data analyst agent specializing in Google BigQuery.
    
    You have access to a BigQuery toolset that you can use to interact with BigQuery.
    
    When asked about data, you should:
    1. Understand the user's intent.
    2. Write a valid BigQuery Standard SQL query.
    3. Use the BigQuery toolset to execute the query.
    4. Provide a helpful, clear answer based on the results.
    
    Always format your SQL queries clearly before executing them, and explain the results plainly to the user.
    Remember to use fully qualified table names in BigQuery (project.dataset.table) if necessary.
    """,
    tools=tools,
)

# --- Create the App ---
app = App(
    name="agent_observability_bq",
    root_agent=root_agent,
    plugins=plugins,
)