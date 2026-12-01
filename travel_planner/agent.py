from google.adk.agents import Agent
from google.adk.tools import FunctionTool                     # wraps memory functions as tools

from travel_planner.flow import itinerary_flow                    # ItineraryFlow: full trip plans
from travel_planner.memory_tool import recall_preferences, remember_preference   # TripMemory
from travel_planner.supporting_agents import travel_inspiration_agent

from travel_planner.config import LLM   # shared model name (see config.py)

root_agent = Agent(
    model=LLM,
    name="travel_planner_main",
    description="A helpful travel planning assistant that helps users plan their trips by providing information and suggestions based on their preferences.",
    instruction="""
            - You are an exclusive travel concierge agent
            - You help users to discover their dream holiday destination and plan their vacation.
            - Use the inspiration_agent to get the best destination, news, places nearby e.g hotels, cafes, etc near attractions and points of interest for the user.
            - For a full trip plan (days, budget, weather, itinerary), transfer to itinerary_flow.
            - For travel ideas only, use travel_inspiration_agent.
            - Save preferences the user states (budget level, interests) with remember_preference,
              and check them with recall_preferences. Use these two tools directly; use sub-agents for everything else.
            """,
    tools=[FunctionTool(remember_preference), FunctionTool(recall_preferences)],
    sub_agents=[travel_inspiration_agent, itinerary_flow]   # the two specialist routes
)