# Travio

A multi-agent trip planner built with **Google ADK**. You describe a trip, and a root agent routes
the request to the right team: quick travel ideas, or a full planned itinerary with weather and budget.

## Features

| Feature | What it does | Where it lives |
|---|---|---|
| **ItineraryFlow** | Runs three steps in order: ideas, then weather and budget, then the day-by-day plan | `travel_planner/flow.py` |
| **WeatherScout** | Daily forecast (temperature and rain chance) for any city | `travel_planner/weather_tool.py` |
| **BudgetBuddy** | Rough trip budget from days, budget level, and number of travelers | `travel_planner/budget_tool.py` |
| **TripMemory** | Remembers the user's preferences during a chat session | `travel_planner/memory_tool.py` |
| **TripQuality tests** | Offline tests for the tools and the workflow structure | `tests/test_travio.py` |
| Inspiration, news, places | The original specialist agents (unchanged) | `travel_planner/supporting_agents.py`, `tools.py` |

## How the agents connect

```mermaid
flowchart TD
    U[User] --> R[travel_planner_main<br/>root agent]
    R -->|ideas only| I[travel_inspiration_agent]
    R -->|full trip plan| F[itinerary_flow<br/>SequentialAgent]
    R -->|save or check preferences| M[TripMemory tools<br/>remember / recall]

    I -->|AgentTool| N[news_agent]
    I -->|AgentTool| P[places_agent]
    N --> G[Google Search tool]
    P --> O[OpenStreetMap places tool]

    F --> S1[1. ideas_step] --> S2[2. logistics_step] --> S3[3. itinerary_step]
    S1 -->|AgentTool| N
    S1 -->|AgentTool| P
    S2 -->|FunctionTool| W[WeatherScout]
    S2 -->|FunctionTool| B[BudgetBuddy]
    S1 -. saves 'ideas' .-> S3
    S2 -. saves 'logistics' .-> S3
```

Text version of the same flow:

```
User
 │
 ▼
travel_planner_main (root)
 ├── travel_inspiration_agent ──► news_agent (Google Search) and places_agent (OpenStreetMap)
 ├── itinerary_flow (sequential)
 │     1. ideas_step      ──► news_agent, places_agent        saves "ideas"
 │     2. logistics_step  ──► WeatherScout, BudgetBuddy       saves "logistics"
 │     3. itinerary_step  ──► writes plan from "ideas" + "logistics"  saves "itinerary"
 └── TripMemory tools (remember_preference, recall_preferences)
```

## Tool requirements

| Tool | Used by | Needs an API key? | Needs internet? | Notes |
|---|---|---|---|---|
| Gemini model (default `gemini-3.8-flash`, set by `ADK_MODEL`) | every agent | **Yes**, `GOOGLE_API_KEY` | Yes | Key from Google AI Studio. Free-tier access for this model is not confirmed. Check AI Studio |
| Google Search (built-in) | news_agent | Uses the Gemini key | Yes | Results are current, so check them |
| OpenStreetMap places (`geopy`, `requests`) | places_agent | No | Yes | Free. Follow its usage rules (one request per second) |
| **WeatherScout** (Open-Meteo) | logistics_step | **No** | Yes | Free public service. Forecast up to 16 days |
| **BudgetBuddy** | logistics_step | No | No | Pure arithmetic. Daily costs are rough example values |
| **TripMemory** | root agent | No | No | Stored only for the current session |
| Python packages | all | No | No | Installed with `uv sync` |

## Run it (step by step)

You need: Python 3.11 or newer, the `uv` tool, and a free Gemini API key.

### Step 1: Get a free Gemini API key
1. Open https://aistudio.google.com/apikey and sign in with a Google account.
2. Click **Create API key** and copy it. Keep it private.

### Step 2: Install uv (once)
- **Windows (PowerShell):** `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`
- **macOS / Linux:** `curl -LsSf https://astral.sh/uv/install.sh | sh`

Close and reopen the terminal, then check with `uv --version`.

### Step 3: Open the project
Open the **Travio** folder (the one with `pyproject.toml`) in VS Code or a terminal.

### Step 4: Install the packages
```bash
uv sync
```
This creates a `.venv` folder and installs everything.

### Step 5: Put your key in the `.env` file
The `.env` file goes **inside the `travel_planner` folder**, next to `agent.py`:

```
Travio/
├── pyproject.toml
└── travel_planner/
    ├── agent.py
    ├── .env              <-- create this file here
    └── .env.example      <-- template to copy
```

- **Windows (PowerShell):** `Copy-Item travel_planner\.env.example travel_planner\.env`
- **macOS / Linux:** `cp travel_planner/.env.example travel_planner/.env`

Open `travel_planner/.env` and replace `your_key_here` with your key:

```
GOOGLE_API_KEY=AIza...your key...
ADK_MODEL=gemini-3.8-flash
```

Check the file name is exactly `.env` (Windows can hide `.txt`, so turn on *View → File name extensions*).

### Step 6: Run the tests (no key needed)
```bash
uv run pytest
```
The offline tests should show `9 passed, 1 skipped` (the workflow test runs once ADK is installed).

### Step 7: Start the web UI
```bash
uv run adk web
```
Run this from the **Travio** folder (the parent of `travel_planner`). Open the address shown in the terminal, usually http://127.0.0.1:8000. In the left panel pick **travel_planner**.

### Step 8: Try it
- `Plan a 4 day trip to Barcelona for 2 people on a mid-range budget, and check the weather.`
  → runs ItineraryFlow (three steps in the trace).
- `What are the best places to see football in Madrid?`
  → uses travel_inspiration_agent.
- `Remember that I like budget hotels and museums.` then `What do you remember about me?`
  → uses the TripMemory tools.

### Step 9: Stop
Press `Ctrl+C` in the terminal.

### Model notes
- The default model is `gemini-3.8-flash`. Google reports an introductory paid price for it through
  December 31, 2026, so check AI Studio for the current free-tier limits before you rely on free use.
- If you see `404 NOT_FOUND ... no longer available to new users`, Google has retired that model.
  Set `ADK_MODEL` in `travel_planner/.env` to the model named in the error message, then restart `adk web`.

### Changing the model later
If Google retires a model, change `ADK_MODEL` in `travel_planner/.env` (for example to a newer model from Google's list). No code changes are needed.

## Windows notes

- Run commands in PowerShell from the project folder.
- If `uv` is not found after installing, close and reopen the terminal.
- If `.env` is not read, check that it is inside `travel_planner` and named `.env` (not `.env.txt`).

## Known limits

- The daily costs in BudgetBuddy are rough examples, not live prices.
- Memory lasts only for one chat session.
- Weather covers up to 16 days. Longer trips get a shorter forecast.
- Open-Meteo and OpenStreetMap are free services. They can be slow or unavailable at times.
- The workflow test needs `google-adk` installed, so it runs under `uv run pytest` and is skipped without it.

## What I could not verify here

The ADK agent code was written against the ADK documentation (SequentialAgent, output_key,
ToolContext) but was not run in this environment. Before you present it, run `uv run adk web`
once and confirm that the trace shows the three ItineraryFlow steps.
