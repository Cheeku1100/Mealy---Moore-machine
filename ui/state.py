"""Session state initialization and navigation helpers for Automata Studio."""

from __future__ import annotations

import streamlit as st

from core.presets import get_mealy_presets, get_moore_presets

NAV_PAGES = [
    "Home",
    "Mealy Machine Builder",
    "Moore Machine Builder",
    "Mealy → Moore Conversion",
    "Moore → Mealy Conversion",
    "String Simulator",
    "Theory & Documentation",
]


def init_session_state() -> None:
    """Initialize default machines, conversion cache, and navigation state."""
    if "_pending_nav" in st.session_state and st.session_state["_pending_nav"]:
        target = st.session_state.pop("_pending_nav")
        if target in NAV_PAGES:
            st.session_state["nav_page"] = target

    if "nav_page" not in st.session_state:
        st.session_state["nav_page"] = "Home"

    if "mealy_machine" not in st.session_state:
        mealy_presets = get_mealy_presets()
        st.session_state["mealy_machine"] = next(iter(mealy_presets.values()))

    if "moore_machine" not in st.session_state:
        moore_presets = get_moore_presets()
        st.session_state["moore_machine"] = next(iter(moore_presets.values()))

    if "last_mealy_to_moore" not in st.session_state:
        st.session_state["last_mealy_to_moore"] = None

    if "last_moore_to_mealy" not in st.session_state:
        st.session_state["last_moore_to_mealy"] = None

    if "sim_input" not in st.session_state:
        st.session_state["sim_input"] = "101101"

    if "sim_mode" not in st.session_state:
        st.session_state["sim_mode"] = "Mealy vs Converted Moore"

    if "sim_step_idx" not in st.session_state:
        st.session_state["sim_step_idx"] = 0


def navigate_to(page: str) -> None:
    """Safely navigate to another page on next rerun without widget-key conflict."""
    if page in NAV_PAGES:
        st.session_state["_pending_nav"] = page
        st.rerun()
