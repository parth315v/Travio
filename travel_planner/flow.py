"""
flow.py
-------
ItineraryFlow: a fixed, step-by-step pipeline for a full trip plan.

Order of steps (SequentialAgent runs them one after another):
  1. ideas_step      -> finds places and news (uses the existing news and places agents)
  2. logistics_step  -> checks weather and estimates the budget (new tools)
  3. itinerary_step  -> writes the day-by-day plan from steps 1 and 2

Each step saves its answer with output_key, and the next step reads it with {name}.
"""

from google.adk.agents import LlmAgent, SequentialAgent     # agent types from Google ADK
from google.adk.tools import FunctionTool                    # wraps a Python function as a tool
from google.adk.tools.agent_tool import AgentTool            # wraps an agent so another agent can call it

from travel_planner.budget_tool import estimate_budget       # BudgetBuddy tool
from travel_planner.config import LLM                         # shared model name
from travel_planner.supporting_agents import news_agent, places_agent   # existing agents
from travel_planner.weather_tool import get_weather_forecast # WeatherScout tool

ideas_step = LlmAgent(
    name="ideas_step",
    model=LLM,
    output_key="ideas",                                      # save the answer as state["ideas"]
    instruction="""
        Find the top attractions, activities, and places to stay or eat for the user's destination.
        Use news_agent for current events and places_agent for nearby places.
        Reply with a short bullet list.
    """,
    tools=[AgentTool(agent=news_agent), AgentTool(agent=places_agent)],
)

logistics_step = LlmAgent(
    name="logistics_step",
    model=LLM,
    output_key="logistics",                                  # save as state["logistics"]
    instruction="""
        Ideas from the previous step:
        {ideas}

        Check the weather with get_weather_forecast and estimate the budget with estimate_budget.
        If the user did not give the number of days or travelers, assume 5 days and 1 traveler,
        and say that you assumed them. Reply with a short summary of the weather and the budget.
    """,
    tools=[FunctionTool(get_weather_forecast), FunctionTool(estimate_budget)],
)

itinerary_step = LlmAgent(
    name="itinerary_step",
    model=LLM,
    output_key="itinerary",                                  # the final answer shown to the user
    instruction="""
        Ideas:
        {ideas}

        Logistics (weather and budget):
        {logistics}

        Write a day-by-day itinerary using the ideas. Mention the weather for each day
        and keep the budget in mind. Use short bullet points.
    """,
)

itinerary_flow = SequentialAgent(
    name="itinerary_flow",
    description="Builds a full trip plan in three steps: ideas, then weather and budget, then the itinerary.",
    sub_agents=[ideas_step, logistics_step, itinerary_step],
)
