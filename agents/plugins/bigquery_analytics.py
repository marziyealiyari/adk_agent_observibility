import os
import sys
import google.auth
from google.cloud import bigquery
from google.adk.plugins.bigquery_agent_analytics_plugin import (
    BigQueryAgentAnalyticsPlugin,
)
from dotenv import load_dotenv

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

def ensure_dataset_exists(project_id, dataset_id, location):
    """Create BigQuery dataset if it doesn't already exist."""
    client = bigquery.Client(project=project_id)
    dataset_ref = f"{project_id}.{dataset_id}"
    try:
        client.get_dataset(dataset_ref)
        print(f"✓ Dataset {dataset_ref} already exists.")
    except Exception:
        print(f"Creating dataset {dataset_ref}...")
        dataset = bigquery.Dataset(dataset_ref)
        dataset.location = location
        client.create_dataset(dataset, exists_ok=True)
        print(f"✓ Created dataset {client.project}.{dataset.dataset_id}")

ensure_dataset_exists(PROJECT_ID, DATASET_ID, LOCATION)

bq_analytics_plugin = BigQueryAgentAnalyticsPlugin(
    project_id=PROJECT_ID,
    dataset_id=DATASET_ID,
    table_id=TABLE_ID,
    location=LOCATION,
)