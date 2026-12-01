"""
tests/test_travio.py
--------------------
Offline tests for Travio's tools. No internet, no API keys.

The web calls in the weather tool are replaced with fixed replies, so the
tests are fast and always give the same result.

Run:  uv run pytest
"""

from types import SimpleNamespace          # a simple stand-in object (used as a fake ToolContext)

import pytest                              # the test runner

from travel_planner import budget_tool, weather_tool                 # the tools under test
from travel_planner.memory_tool import recall_preferences, remember_preference   # TripMemory


# ---------- BudgetBuddy ----------

def test_budget_multiplies_days_travelers_and_daily_cost():
    """5 days, 2 people, mid-range (180 per person per day) = 1,800 USD."""
    result = budget_tool.estimate_budget(days=5, level="mid-range", travelers=2)
    assert "USD 1,800" in result


def test_budget_rejects_unknown_level():
    """An unknown level should give a clear message, not a number."""
    assert "Unknown level" in budget_tool.estimate_budget(days=3, level="platinum")


def test_budget_rejects_zero_days():
    """A trip must have at least one day."""
    assert "at least 1" in budget_tool.estimate_budget(days=0)


# ---------- WeatherScout (web calls replaced by fixed replies) ----------

FAKE_PLACE = {"results": [{"name": "Barcelona", "country": "Spain", "latitude": 41.4, "longitude": 2.2}]}
FAKE_FORECAST = {"daily": {
    "time": ["2026-05-01", "2026-05-02"],
    "temperature_2m_max": [24.5, 22.0],
    "temperature_2m_min": [15.2, 14.1],
    "precipitation_probability_max": [10, None],   # None = no value from the service
}}


def fake_get_json(url, params):
    """Return a fixed reply depending on which service is asked."""
    return FAKE_PLACE if url == weather_tool.GEOCODE_URL else FAKE_FORECAST


def test_weather_formats_each_day(monkeypatch):
    """Each day shows the date, the temperature range, and the rain chance."""
    monkeypatch.setattr(weather_tool, "_get_json", fake_get_json)
    text = weather_tool.get_weather_forecast("Barcelona", days=2)
    assert "Weather for Barcelona, Spain" in text
    assert "2026-05-01: 15.2 to 24.5 C, rain chance 10%" in text


def test_weather_shows_na_when_rain_is_missing(monkeypatch):
    """A missing rain value is shown as n/a instead of crashing."""
    monkeypatch.setattr(weather_tool, "_get_json", fake_get_json)
    assert "rain chance n/a" in weather_tool.get_weather_forecast("Barcelona", days=2)


def test_weather_unknown_place(monkeypatch):
    """A place the service does not know gives a clear message."""
    monkeypatch.setattr(weather_tool, "_get_json", lambda url, params: {})
    assert "Could not find" in weather_tool.get_weather_forecast("Nowhereville")


def test_weather_limits_days(monkeypatch):
    """Requests above 16 days are capped at 16."""
    seen = {}
    def spy(url, params):
        seen.update(params)
        return FAKE_PLACE if url == weather_tool.GEOCODE_URL else FAKE_FORECAST
    monkeypatch.setattr(weather_tool, "_get_json", spy)
    weather_tool.get_weather_forecast("Barcelona", days=99)
    assert seen["forecast_days"] == 16


# ---------- TripMemory (fake ToolContext = an object with a state dictionary) ----------

def test_memory_saves_and_recalls():
    """A saved preference can be recalled later in the same session."""
    context = SimpleNamespace(state={})
    remember_preference("budget", "luxury", context)
    remember_preference("interests", "football", context)
    recalled = recall_preferences(context)
    assert "budget: luxury" in recalled and "interests: football" in recalled


def test_memory_empty_session():
    """Before anything is saved, recall says so."""
    assert recall_preferences(SimpleNamespace(state={})) == "No travel preferences saved yet."


# ---------- ItineraryFlow structure (needs google-adk installed) ----------

def test_itinerary_flow_runs_three_steps_in_order():
    """The workflow runs ideas, then logistics, then itinerary, and saves each answer under its key."""
    pytest.importorskip("google.adk")
    from travel_planner.flow import itinerary_flow
    names = [agent.name for agent in itinerary_flow.sub_agents]
    keys = [agent.output_key for agent in itinerary_flow.sub_agents]
    assert names == ["ideas_step", "logistics_step", "itinerary_step"]
    assert keys == ["ideas", "logistics", "itinerary"]
