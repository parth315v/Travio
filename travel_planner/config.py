"""
config.py
---------
One place for the model name and the API key loader. Every agent and tool reads from here.

Change the model without editing code: set ADK_MODEL in travel_planner/.env
Default: gemini-3.8-flash (current Flash model; older models such as 2.0 and 2.5 are being retired).
"""

import os                               # reads environment variables
from pathlib import Path                # finds the .env file next to this package

from dotenv import load_dotenv          # reads the .env file into environment variables

load_dotenv(Path(__file__).resolve().parent / ".env")   # load travel_planner/.env if it exists

LLM = os.environ.get("ADK_MODEL", "gemini-3.8-flash")   # the Gemini model used by all agents
