import asyncio
import os
import google.auth
from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools.bigquery import BigQueryToolset, BigQueryCredentialsConfig
from google.genai import types
from google.oauth2 import service_account
from dotenv import load_dotenv
from google.adk.tools.bigquery import BigQueryToolset, BigQueryCredentialsConfig
from google.adk.tools.bigquery.config import BigQueryToolConfig, WriteMode 
from plugins.bigquery_analytics import bq_analytics_plugin
from google.adk.apps import App
load_dotenv()  

# --- Initialize the Plugin ---
plugins = [bq_analytics_plugin]

# --- Initialize Tools & Model ---
tools = []
bigquery_toolset = BigQueryToolset()
tools.append(bigquery_toolset)

AGENT_NAME = "bigquery_agent"
APP_NAME = "bigquery_app"
USER_ID = "user1234"
SESSION_ID = "1234"
GEMINI_MODEL = "gemini-3.6-flash"


# Load Service Account credentials
credentials, PROJECT_ID = google.auth.default(
    scopes=["https://www.googleapis.com/auth/cloud-platform"]
)


# Configure the toolset with an explicit compute project
tool_config = BigQueryToolConfig(
    compute_project_id= os.getenv('GOOGLE_CLOUD_PROJECT'),  
    write_mode=WriteMode.BLOCKED,         
)

credentials_config = BigQueryCredentialsConfig(credentials=credentials)
bigquery_toolset = BigQueryToolset(
    credentials_config=credentials_config,
    bigquery_tool_config=tool_config,
)


bigquery_agent = Agent(
    model=GEMINI_MODEL,
    name=AGENT_NAME,
    description=(
        "Agent to answer questions about BigQuery data and models and execute"
        " SQL queries."
    ),
    instruction="""\
        You are a data science agent with access to several BigQuery tools.
        Make use of those tools to answer the user's questions.
    """,
    tools=[bigquery_toolset],
)

root_agent = bigquery_agent  # required for ADK CLI discovery

if __name__ == "__main__":
    session_service = InMemorySessionService()
    runner = Runner(
        agent=bigquery_agent, app_name=APP_NAME, session_service=session_service
    )

    def call_agent(query):
        content = types.Content(role="user", parts=[types.Part(text=query)])
        print("USER:", query)
        for event in runner.run(
            user_id=USER_ID, session_id=SESSION_ID, new_message=content
        ):
            if event.is_final_response():
                if event.content and event.content.parts:
                    print("AGENT:", event.content.parts[0].text)
                else:
                    print("AGENT: [No text content]", event)

    async def setup():
        await session_service.create_session(
            app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID
        )

    asyncio.run(setup())

    for q in [
        "Are there any ml datasets in bigquery-public-data project?",
        "Tell me more about ml_datasets.",
        "Which all tables does it have?",
        "Tell me more about the census_adult_income table.",
        "How many rows are there per income bracket?",
        "What is the statistical correlation between education_num, age, and the income_bracket?",
    ]:
        call_agent(q)


        # --- Create the App ---
app = App(
    name="agent_observability_bq",
    root_agent=root_agent,
    plugins=plugins,
)