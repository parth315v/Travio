"""
weather_tool.py
---------------
WeatherScout: a function tool that gets a daily forecast for a destination.

Uses Open-Meteo, a free service that needs NO API key.
Step 1: find the place's coordinates (geocoding). Step 2: get the daily forecast.
"""

import json                                    # reads the JSON replies from the web service
import urllib.error                            # error type raised when a web request fails
import urllib.parse                            # builds the query string (?name=Paris&count=1)
import urllib.request                          # makes the web request (standard library, no install)

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"   # place name -> coordinates
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"          # coordinates -> daily forecast


def _get_json(url, params):
    """Send a GET request with query parameters and return the JSON reply as a dictionary."""
    full_url = f"{url}?{urllib.parse.urlencode(params)}"       # add the parameters to the address
    request = urllib.request.Request(full_url, headers={"User-Agent": "travio-student-project"})
    with urllib.request.urlopen(request, timeout=10) as reply:  # stop waiting after 10 seconds
        return json.loads(reply.read().decode("utf-8"))        # read the bytes and parse the JSON


def get_weather_forecast(destination: str, days: int = 5) -> str:
    """
    Get a daily weather forecast for a destination.

    Args:
        destination (str): City or place name, for example "Barcelona".
        days (int): How many days to forecast (1 to 16). Default 5.

    Returns:
        str: One line per day with the temperature range and the rain chance.
    """
    days = max(1, min(int(days), 16))                          # keep days within what the service supports
    try:
        place = _get_json(GEOCODE_URL, {"name": destination, "count": 1})   # look up the place
        if not place.get("results"):                           # no match found
            return f"Could not find a weather location for '{destination}'."
        spot = place["results"][0]                             # take the best match

        forecast = _get_json(FORECAST_URL, {                   # ask for the daily forecast
            "latitude": spot["latitude"],
            "longitude": spot["longitude"],
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            "forecast_days": days,
            "timezone": "auto",                                # use the destination's own time zone
        })
    except (urllib.error.URLError, KeyError, ValueError) as error:   # network or reply problem
        return f"Weather service unavailable right now ({type(error).__name__})."

    daily = forecast["daily"]                                  # the per-day lists from the reply
    lines = [f"Weather for {spot['name']}, {spot.get('country', '')}:"]
    for i, day in enumerate(daily["time"]):                    # go through each forecast day
        rain = daily["precipitation_probability_max"][i]       # rain chance may be missing (None)
        rain_text = "n/a" if rain is None else f"{rain}%"
        lines.append(
            f"- {day}: {daily['temperature_2m_min'][i]} to {daily['temperature_2m_max'][i]} C, "
            f"rain chance {rain_text}"
        )
    return "\n".join(lines)
