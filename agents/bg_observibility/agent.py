from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.tools.bigquery import BigQueryToolset
from plugins.bigquery_analytics import bq_analytics_plugin

load_dotenv()

plugins = [bq_analytics_plugin]

# --- Initialize Tools & Model ---

root_agent = Agent(
    model="gemini-3.5-flash",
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
    tools=[BigQueryToolset()],
)

# --- Create the App ---
app = App(
    name="agent_observability_bq",
    root_agent=root_agent,
    plugins=plugins,
)