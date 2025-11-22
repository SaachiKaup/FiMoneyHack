import datetime
from zoneinfo import ZoneInfo

from google.adk.agents import Agent
from google.adk.tools import agent_tool, google_search
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioServerParameters

GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_MODEL_LITE = GEMINI_MODEL + "-" + "lite"

risk_agent = Agent(
    model=GEMINI_MODEL_LITE,
    name='RiskAgent',
    instruction="""
    You are a special tool that is provided a user's investment data. Based on either the Mutual Funds or the ISIN numbers of the stocks purchased - find out the investments made. Find out the sectors in which they are made and do a qualitative analysis or the risk profile of the user.  
    """,
    tools=[google_search],
)

recommender_agent = Agent(
    model=GEMINI_MODEL_LITE,
    name='RecommenderAgent',
    instruction="""
    You are a special tool that is provided a user's risk profile along with their investment data. Based on the risk profile, and existing exposure, do an analysis of the investment data and provide search based recommendations. For example, an aggressive investor might want to invest in up and coming sectors, and get rid of low performing or stable assets. A moderate investor might want to get rid of risky assets? Think about the users query. They might want to diversify, or explore more in the same sector. Keep their risk profile in mind and provide suggestions on what to keep, remove or explore. Give specific securities to invest in , or divest from, based on user portfolio. Assume risk appetite based on what is provided. But you can prompt user for their goals with investment.
    """,
    tools=[google_search],
)


search_agent = Agent(
    model=GEMINI_MODEL,
    name='SearchAgent',
    instruction="""
    You're a specialist in Google Search
    """,
    tools=[google_search],
)

root_agent = Agent(
    name="personal_finance_agent",
    model=GEMINI_MODEL,
    description=(
        "Agent to answer questions about personal finance and provide stock recommendations"
    ),
    instruction=(
        "You are a helpful agent who can answer user questions about thei financial data and provide recommendations on stocks to buy or sell by accessing functions from FiMoney's MCP server and the internet. If a user asks you to analyse mutual fund or stock data, fetch the same using FiMoney MCP. Thenwith that data(i.e, stock transactions, mutual funds, ISIN numbers), to provide a risk analysis, feed it to the RiskAgent to get their risk appetite. Instruct Risk Agent to use it's search feature to get data from ISIN numbers. Then feed their risk appetite along with specific securities to the RecommenderAgent to get recommendations on their portfolio"
    ),
    tools=[
        agent_tool.AgentTool(agent=search_agent),
        agent_tool.AgentTool(agent=risk_agent),
        agent_tool.AgentTool(agent=recommender_agent),
        MCPToolset(
            connection_params=StdioServerParameters(
                command='npx',
                args=[
                    "mcp-remote",
                    "http://localhost:8080/mcp/stream",
                    "--allow-http"
                ],
            ),
        )
    ]
)
