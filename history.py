"""Results live only in this browser session (private on a public website). Numbers only, never photos."""

from datetime import datetime

import streamlit as st


def load():
    return st.session_state.setdefault("history", [])


def save(record):
    record["date"] = datetime.now().strftime("%d %b %Y %H:%M")
    load().append(record)


def clear():
    st.session_state["history"] = []
