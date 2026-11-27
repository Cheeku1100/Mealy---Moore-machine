"""Mealy to Moore Machine Conversion page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core.converter import mealy_to_moore, verify_equivalence
from core.exporters import mealy_to_dataframe, moore_to_dataframe
from core.models import MealyMachine, MooreMachine
from core.presets import get_mealy_presets
from core.validation import validate_mealy
from ui.components import (
    render_conversion_steps,
    render_download_bar,
    render_formal_tuple,
    render_graph_card,
    render_validation_banner,
)
from ui.state import navigate_to


def render() -> None:
    """Render the Mealy -> Moore Conversion page."""
    st.markdown("## Mealy → Moore Conversion")
    st.caption(
        "Convert a Mealy machine (transition-bound outputs) into an equivalent Moore machine "
        "(state-bound outputs) via incoming-output state splitting."
    )

    mealy: MealyMachine = st.session_state["mealy_machine"]
    presets = get_mealy_presets()

    # Quick preset switcher / Builder link
    top_c1, top_c2, top_c3 = st.columns([2.2, 1.0, 1.0])
    with top_c1:
        st.info(f"**Source Mealy Machine:** `{mealy.name}` ({len(mealy.states)} states)")
    with top_c2:
        preset_pick = st.selectbox(
            "Switch Preset",
            options=["(Keep Current)"] + list(presets.keys()),
            key="m2mo_preset_pick",
            label_visibility="collapsed",
        )
        if preset_pick != "(Keep Current)":
            chosen = presets[preset_pick]
            st.session_state["mealy_machine"] = MealyMachine.from_dict(chosen.to_dict())
            st.session_state["last_mealy_to_moore"] = None
            st.rerun()
    with top_c3:
        if st.button("Edit in Mealy Builder", width="stretch", key="m2mo_edit_btn"):
            navigate_to("Mealy Machine Builder")

    report = validate_mealy(mealy)
    if not report.is_valid:
        render_validation_banner(report)
        st.stop()

    # Conversion parameters
    opt_c1, opt_c2, opt_c3 = st.columns([1.2, 1.2, 1.4])
    with opt_c1:
        default_init_out = st.selectbox(
            "Default Initial Output (if q₀ has no incoming edges)",
            options=mealy.output_alphabet,
            index=0,
            key="m2mo_default_init",
        )
    with opt_c2:
        prune_unreachable = st.checkbox(
            "Prune unreachable states",
            value=False,
            key="m2mo_prune",
            help="Remove states unreachable from q₀ before constructing Moore states.",
        )
    with opt_c3:
        max_len = st.slider(
            "Equivalence check max string length",
            min_value=2,
            max_value=5,
            value=4,
            key="m2mo_verif_len",
        )

    result = mealy_to_moore(
        mealy,
        default_initial_output=default_init_out,
        prune_unreachable=prune_unreachable,
    )
    st.session_state["last_mealy_to_moore"] = result
    moore: MooreMachine = result.target_machine  # type: ignore[assignment]
    verification = verify_equivalence(mealy, moore, max_length=max_len)

    # KPI tiles
    k1, k2, k3, k4 = st.columns(4)
    split_count = sum(1 for lst in result.state_mapping.values() if len(lst) > 1)
    tiles = [
        (k1, "Mealy States |Q|", str(len(mealy.states))),
        (k2, "Moore States |Q'|", str(len(moore.states))),
        (k3, "Split States", str(split_count)),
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

    tab_vis, tab_map, tab_steps, tab_verify = st.tabs(
        [
            "Side-by-Side Diagrams & Tables",
            "Incoming Outputs & State Splitting",
            "Step-by-Step Derivation",
            "Equivalence Verification",
        ]
    )

    with tab_vis:
        rankdir = st.radio(
            "Graph Orientation",
            options=["LR", "TB"],
            horizontal=True,
            key="m2mo_rankdir",
        )
        c_left, c_right = st.columns(2, gap="large")
        with c_left:
            st.markdown("#### Original Mealy Machine")
            render_graph_card(mealy, rankdir=rankdir)
            render_formal_tuple(mealy)
            st.markdown("**Mealy Transition & Output Table**")
            st.dataframe(mealy_to_dataframe(mealy), hide_index=True, width="stretch")
        with c_right:
            st.markdown("#### Converted Moore Machine")
            dot_moore = render_graph_card(moore, rankdir=rankdir)
            render_formal_tuple(moore)
            st.markdown("**Moore Transition & State Output Table**")
            st.dataframe(moore_to_dataframe(moore), hide_index=True, width="stretch")

    with tab_map:
        st.markdown("#### State-Splitting Analysis Table")
        st.caption(
            "Every Mealy state q with k > 1 distinct incoming output symbols splits into k Moore states."
        )
        map_rows = []
        for orig_q, moore_list in result.state_mapping.items():
            inc = result.incoming_outputs.get(orig_q, [])
            map_rows.append(
                {
                    "Original State (q)": f"→ {orig_q}" if orig_q == mealy.initial_state else orig_q,
                    "Incoming Outputs O(q)": ", ".join(inc) if inc else "∅ (none)",
                    "Split Count": len(moore_list),
                    "Generated Moore State(s)": ", ".join(moore_list),
                }
            )
        st.dataframe(pd.DataFrame(map_rows), hide_index=True, width="stretch")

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

    # Workflow actions
    act1, act2 = st.columns(2)
    with act1:
        if st.button("Set as Active Moore Machine", width="stretch", key="m2mo_save_active"):
            st.session_state["moore_machine"] = MooreMachine.from_dict(moore.to_dict())
            st.success(f"Loaded '{moore.name}' into the active Moore Machine workspace!")
    with act2:
        if st.button("Compare Side-by-Side in String Simulator →", type="primary", width="stretch", key="m2mo_to_sim"):
            st.session_state["sim_mode"] = "Mealy vs Converted Moore"
            navigate_to("String Simulator")

    st.markdown("### Export Conversion Results")
    render_download_bar(
        moore,
        key_prefix="m2mo_dl",
        dot_source=dot_moore,
        conversion_result=result,
        verification=verification,
    )
