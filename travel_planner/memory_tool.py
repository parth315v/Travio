"""
memory_tool.py
--------------
TripMemory: two function tools that save and recall the user's travel preferences.

They store values in the ADK session state (a dictionary shared by the agents in one chat).
The memory lasts for the current session. It is not saved between separate sessions.
"""

from google.adk.tools.tool_context import ToolContext   # gives the tool access to session state


def remember_preference(key: str, value: str, tool_context: ToolContext) -> str:
    """
    Save one travel preference, for example key="budget", value="mid-range".

    Args:
        key (str): The kind of preference (budget, interests, travel_style, ...).
        value (str): The preference itself.
    """
    prefs = dict(tool_context.state.get("prefs", {}))   # copy the saved preferences (or start empty)
    prefs[key] = value                                  # add or update this one
    tool_context.state["prefs"] = prefs                 # write the copy back so ADK records the change
    return f"Saved {key}: {value}."


def recall_preferences(tool_context: ToolContext) -> str:
    """Return all travel preferences saved so far in this session."""
    prefs = tool_context.state.get("prefs", {})         # read the saved preferences
    if not prefs:                                       # nothing saved yet
        return "No travel preferences saved yet."
    return "Saved preferences: " + ", ".join(f"{k}: {v}" for k, v in prefs.items())
