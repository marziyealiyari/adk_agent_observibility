
# Unused: this agent's tools are [google_search]. Importing BigQueryToolset pulls in
# google.cloud.dataplex_v1, which is not installed in the Agent Engine image.
# from google.adk.tools.bigquery import BigQueryToolset
from google.adk.agents.llm_agent import Agent
from google.adk.tools import google_search
from google.adk.apps import App
from plugins.bigquery_analytics import bq_analytics_plugin
# --- Initialize the Plugin ---
plugins = [bq_analytics_plugin]

# --- Initialize Tools & Model ---
# Unused: `tools` was never passed to the Agent below (tools=[google_search]).
# tools = []
# bigquery_toolset = BigQueryToolset()
# tools.append(bigquery_toolset)


root_agent = Agent(
    model="gemini-2.5-flash",
    name="google_search_agent",
    description="A helpful assistant for user questions.",
    instruction="Answer user questions to the best of your knowledge",
    tools=[google_search],
)


# --- Create the App ---
app = App(
    name="agent_observability_bq",
    root_agent=root_agent,
    plugins=plugins,
)