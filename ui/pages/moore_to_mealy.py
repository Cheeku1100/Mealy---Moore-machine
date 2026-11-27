"""Moore to Mealy Machine Conversion page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core.converter import moore_to_mealy, verify_equivalence
from core.exporters import mealy_to_dataframe, moore_to_dataframe
from core.models import MealyMachine, MooreMachine
from core.presets import get_moore_presets
from core.validation import validate_moore
from ui.components import (
    render_conversion_steps,
    render_download_bar,
    render_formal_tuple,
    render_graph_card,
    render_validation_banner,
)
from ui.state import navigate_to


def render() -> None:
    """Render the Moore -> Mealy Conversion page."""
    st.markdown("## Moore → Mealy Conversion")
    st.caption(
        "Convert a Moore machine (state-bound outputs) into an equivalent Mealy machine "
        "(transition-bound outputs) by projecting destination state outputs onto incoming edges."
    )

    moore: MooreMachine = st.session_state["moore_machine"]
    presets = get_moore_presets()

    top_c1, top_c2, top_c3 = st.columns([2.2, 1.0, 1.0])
    with top_c1:
        st.info(f"**Source Moore Machine:** `{moore.name}` ({len(moore.states)} states)")
    with top_c2:
        preset_pick = st.selectbox(
            "Switch Preset",
            options=["(Keep Current)"] + list(presets.keys()),
            key="mo2m_preset_pick",
            label_visibility="collapsed",
        )
        if preset_pick != "(Keep Current)":
            chosen = presets[preset_pick]
            st.session_state["moore_machine"] = MooreMachine.from_dict(chosen.to_dict())
            st.session_state["last_moore_to_mealy"] = None
            st.rerun()
    with top_c3:
        if st.button("Edit in Moore Builder", width="stretch", key="mo2m_edit_btn"):
            navigate_to("Moore Machine Builder")

    report = validate_moore(moore)
    if not report.is_valid:
        render_validation_banner(report)
        st.stop()

    max_len = st.slider(
        "Equivalence check max string length",
        min_value=2,
        max_value=5,
        value=4,
        key="mo2m_verif_len",
    )

    result = moore_to_mealy(moore)
    st.session_state["last_moore_to_mealy"] = result
    mealy: MealyMachine = result.target_machine  # type: ignore[assignment]
    verification = verify_equivalence(mealy, moore, max_length=max_len)

    # KPI tiles
    k1, k2, k3, k4 = st.columns(4)
    tiles = [
        (k1, "Moore States |Q|", str(len(moore.states))),
        (k2, "Mealy States |Q'|", str(len(mealy.states))),
        (k3, "Initial Moore Output", moore.state_outputs.get(moore.initial_state, "—")),
        (
            k4,
            "Equivalence (Σ⁺)",
            f"{verification['passed_count']}/{verification['tested_count']} Passed"
            if verification["all_passed"]
            else "Mismatch",
        ),
    ]
    for col, lbl, val in tiles:
        with col:
            st.markdown(
                f"""
                <div class="metric-tile">
                    <div class="metric-label">{lbl}</div>
                    <div class="metric-value">{val}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    for note in result.notes:
        st.info(note)

    st.markdown("")

    tab_vis, tab_proj, tab_steps, tab_verify = st.tabs(
        [
            "Side-by-Side Diagrams & Tables",
            "Edge-Output Projection Map",
            "Step-by-Step Derivation",
            "Equivalence Verification",
        ]
    )

    with tab_vis:
        rankdir = st.radio(
            "Graph Orientation",
            options=["LR", "TB"],
            horizontal=True,
            key="mo2m_rankdir",
        )
        c_left, c_right = st.columns(2, gap="large")
        with c_left:
            st.markdown("#### Original Moore Machine")
            render_graph_card(moore, rankdir=rankdir)
            render_formal_tuple(moore)
            st.markdown("**Moore Transition & State Output Table**")
            st.dataframe(moore_to_dataframe(moore), hide_index=True, width="stretch")
        with c_right:
            st.markdown("#### Converted Mealy Machine")
            dot_mealy = render_graph_card(mealy, rankdir=rankdir)
            render_formal_tuple(mealy)
            st.markdown("**Mealy Transition & Output Table**")
            st.dataframe(mealy_to_dataframe(mealy), hide_index=True, width="stretch")

    with tab_proj:
        st.markdown("#### Transition Output Projection Table")
        st.caption("Each Mealy transition output λ'(q, a) is copied from destination state's Moore output λ(δ(q, a)).")
        proj_rows = []
        for q in moore.states:
            for sym in moore.input_alphabet:
                dst = moore.transitions[(q, sym)]
                dst_out = moore.state_outputs[dst]
                proj_rows.append(
                    {
                        "From State q": q,
                        "Input a": sym,
                        "Next State p = δ(q, a)": dst,
                        "Moore Output λ(p)": dst_out,
                        "Mealy Output λ'(q, a)": dst_out,
                    }
                )
        st.dataframe(pd.DataFrame(proj_rows), hide_index=True, width="stretch")

    with tab_steps:
        st.markdown("#### Mathematical Derivation Steps")
        render_conversion_steps(result.steps)

    with tab_verify:
        st.markdown("#### Exhaustive Input-Output Equivalence Check")
        if verification["all_passed"]:
            st.success(
                f"Verified exact equivalence across all **{verification['tested_count']}** tested strings "
                f"in Σ⁺ (lengths 1..{max_len}): `Mealy(w) == Moore(w)[1:]`."
            )
        else:
            st.error("Found counterexample(s) where outputs differed.")
            st.dataframe(pd.DataFrame(verification["counterexamples"]), hide_index=True, width="stretch")

        if verification["samples"]:
            st.markdown("**Sample Comparison Traces**")
            st.dataframe(pd.DataFrame(verification["samples"]), hide_index=True, width="stretch")

    st.markdown("---")

    act1, act2 = st.columns(2)
    with act1:
        if st.button("Set as Active Mealy Machine", width="stretch", key="mo2m_save_active"):
            st.session_state["mealy_machine"] = MealyMachine.from_dict(mealy.to_dict())
            st.success(f"Loaded '{mealy.name}' into the active Mealy Machine workspace!")
    with act2:
        if st.button("Compare Side-by-Side in String Simulator →", type="primary", width="stretch", key="mo2m_to_sim"):
            st.session_state["sim_mode"] = "Moore vs Converted Mealy"
            navigate_to("String Simulator")

    st.markdown("### Export Conversion Results")
    render_download_bar(
        mealy,
        key_prefix="mo2m_dl",
        dot_source=dot_mealy,
        conversion_result=result,
        verification=verification,
    )
