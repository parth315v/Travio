"""
streamlit_app.py
----------------
A separate Streamlit web page for Travio.

It does NOT change the agents. It imports root_agent from travel_planner and sends each
question to it through ADK's Runner, then shows the answer in a chat window.

Run locally:  uv run streamlit run streamlit_app.py
"""

import asyncio                                         # runs the agent's async calls
import uuid                                            # creates a unique session id per browser

import streamlit as st                                 # builds the web page
from google.adk.runners import Runner                  # runs an ADK agent for a message
from google.adk.sessions import InMemorySessionService # keeps chat history in memory
from google.genai import types                         # message format used by ADK

from travel_planner.agent import root_agent            # the existing Travio agent (unchanged)

APP_NAME = "travio"                                    # must match the name used by the Runner
USER_ID = "web-user"                                   # single user label for this demo page

st.set_page_config(page_title="Travio", page_icon="✈️", layout="centered")


@st.cache_resource
def get_runtime():
    """Create one event loop, one session store, and one runner, shared across page reruns."""
    loop = asyncio.new_event_loop()                    # a loop to run the agent's async code
    service = InMemorySessionService()                 # stores each conversation in memory
    runner = Runner(agent=root_agent, app_name=APP_NAME, session_service=service)
    return loop, service, runner


def run(coro):
    """Run one async call to completion on the shared loop and return its result."""
    loop, _, _ = get_runtime()
    return loop.run_until_complete(coro)


async def create_session(session_id: str) -> None:
    """Register a new conversation with the session store."""
    _, service, _ = get_runtime()
    await service.create_session(app_name=APP_NAME, user_id=USER_ID, session_id=session_id)


async def ask_agent(session_id: str, text: str) -> str:
    """Send one message to the agent and return its final text answer."""
    _, _, runner = get_runtime()
    message = types.Content(role="user", parts=[types.Part(text=text)])
    answer = ""
    async for event in runner.run_async(user_id=USER_ID, session_id=session_id, new_message=message):
        if event.is_final_response() and event.content and event.content.parts:
            answer = "".join(part.text or "" for part in event.content.parts)   # join all text parts
    return answer or "The agent did not return an answer. Please try again."


def start_new_conversation() -> None:
    """Give this browser tab a fresh session, so the agent forgets the old chat."""
    st.session_state.session_id = uuid.uuid4().hex
    st.session_state.messages = []
    run(create_session(st.session_state.session_id))


# ----- First visit: start a conversation for this browser tab -----
if "session_id" not in st.session_state:
    start_new_conversation()

# ----- Sidebar: example prompts and reset -----
with st.sidebar:
    st.header("Try asking")
    st.caption("Plan a 4 day trip to Barcelona for 2 people on a mid-range budget.")
    st.caption("What are the best places to see football in Madrid?")
    st.caption("Remember that I like budget hotels and museums.")
    if st.button("New conversation"):
        start_new_conversation()
        st.rerun()

# ----- Main chat -----
st.title("✈️ Travio")
st.caption("Multi-agent trip planner: ideas, weather, budget, and a day-by-day itinerary.")

for msg in st.session_state.messages:                  # redraw the conversation so far
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

question = st.chat_input("Where would you like to go?")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Planning..."):
                answer = run(ask_agent(st.session_state.session_id, question))
        except Exception as error:                     # show a readable message, not a crash
            answer = f"Something went wrong: {error}. If it says 503 or busy, wait a minute and try again."
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
