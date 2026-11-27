"""Main Streamlit entry point for Automata Studio."""

from __future__ import annotations

import html

import streamlit as st

from ui.pages import (
    home,
    mealy_builder,
    mealy_to_moore,
    moore_builder,
    moore_to_mealy,
    string_simulator,
    theory_docs,
)
from ui.state import NAV_PAGES, init_session_state
from ui.styles import inject_styles


def main() -> None:
    """Configure page, initialize session state, render sidebar, and dispatch active page."""
    st.set_page_config(
        page_title="Automata Studio | Mealy & Moore Simulator",
        page_icon="⚡",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    inject_styles()
    init_session_state()

    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-brand">
                <div class="sidebar-brand-title">⚡ Automata Studio</div>
                <div class="sidebar-brand-sub">Mealy ↔ Moore Conversion Simulator</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("**Navigation**")
        selected_page = st.radio(
            "Navigation",
            options=NAV_PAGES,
            key="nav_page",
            label_visibility="collapsed",
        )

        st.markdown("---")
        mealy = st.session_state["mealy_machine"]
        moore = st.session_state["moore_machine"]
        st.markdown(
            f"""
            <div style="font-size:0.78rem; color:#94a3b8; line-height:1.6;">
                <div style="text-transform:uppercase; letter-spacing:0.06em; color:#64748b; font-weight:600; margin-bottom:0.3rem;">
                    Active Workspace
                </div>
                <div><span class="badge badge-blue">Mealy</span> {html.escape(mealy.name)} ({len(mealy.states)}Q)</div>
                <div style="margin-top:0.35rem;"><span class="badge badge-purple">Moore</span> {html.escape(moore.name)} ({len(moore.states)}Q)</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    routes = {
        "Home": home.render,
        "Mealy Machine Builder": mealy_builder.render,
        "Moore Machine Builder": moore_builder.render,
        "Mealy → Moore Conversion": mealy_to_moore.render,
        "Moore → Mealy Conversion": moore_to_mealy.render,
        "String Simulator": string_simulator.render,
        "Theory & Documentation": theory_docs.render,
    }
    routes[selected_page]()


if __name__ == "__main__":
    main()
