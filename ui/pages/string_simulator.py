"""Interactive String Simulator & Side-by-Side Equivalence Tester."""

from __future__ import annotations

import random

import pandas as pd
import streamlit as st

from core.converter import mealy_to_moore, moore_to_mealy
from core.models import MealyMachine, MooreMachine, SimulationResult
from core.simulator import simulate_mealy, simulate_moore
from core.validation import validate_mealy, validate_moore
from ui.components import render_graph_card


def _steps_to_dataframe(res: SimulationResult) -> pd.DataFrame:
    """Convert a SimulationResult trace into a Pandas DataFrame."""
    rows = []
    for s in res.steps:
        rows.append(
            {
                "Step": s.step_index,
                "Input": s.input_symbol if s.input_symbol is not None else "ε (init)",
                "From": s.from_state,
                "To": s.to_state,
                "Output": s.output_symbol,
            }
        )
    return pd.DataFrame(rows)


def _active_highlight_for_step(
    res: SimulationResult, step_idx: int
) -> tuple[str | None, tuple[str, str, str] | None]:
    """Return `(active_state, active_edge)` for the selected simulation step."""
    if not res.valid:
        return None, None
    if step_idx <= 0:
        return res.initial_state, None

    # Find step matching step_idx (Mealy starts at step 1, Moore starts at step 0)
    matched = [s for s in res.steps if s.step_index == step_idx]
    if not matched:
        return res.final_state, None
    step = matched[0]
    edge = (
        (step.from_state, step.to_state, step.input_symbol)
        if step.input_symbol is not None
        else None
    )
    return step.to_state, edge


def render() -> None:
    """Render the interactive String Simulator page."""
    st.markdown("## String Simulator & Equivalence Tester")
    st.caption(
        "Step through input strings symbol by symbol, watch states and transitions light up, "
        "and compare Mealy vs. Moore output sequences."
    )

    mealy: MealyMachine = st.session_state["mealy_machine"]
    moore: MooreMachine = st.session_state["moore_machine"]

    modes = [
        "Mealy vs Converted Moore",
        "Moore vs Converted Mealy",
        "Active Mealy Machine Only",
        "Active Moore Machine Only",
    ]
    current_mode = st.session_state.get("sim_mode", modes[0])
    mode_idx = modes.index(current_mode) if current_mode in modes else 0

    mode = st.radio(
        "Simulation Mode",
        options=modes,
        index=mode_idx,
        horizontal=True,
        key="sim_mode_radio",
    )
    st.session_state["sim_mode"] = mode

    # Resolve machines for selected mode
    primary_mealy: MealyMachine | None = None
    primary_moore: MooreMachine | None = None

    if mode == "Mealy vs Converted Moore":
        rep = validate_mealy(mealy)
        if not rep.is_valid:
            st.error("Active Mealy machine is incomplete: " + "; ".join(rep.errors))
            st.stop()
        primary_mealy = mealy
        primary_moore = mealy_to_moore(mealy).target_machine  # type: ignore[assignment]
        alphabet = primary_mealy.input_alphabet
    elif mode == "Moore vs Converted Mealy":
        rep = validate_moore(moore)
        if not rep.is_valid:
            st.error("Active Moore machine is incomplete: " + "; ".join(rep.errors))
            st.stop()
        primary_moore = moore
        primary_mealy = moore_to_mealy(moore).target_machine  # type: ignore[assignment]
        alphabet = primary_moore.input_alphabet
    elif mode == "Active Mealy Machine Only":
        rep = validate_mealy(mealy)
        if not rep.is_valid:
            st.error("Active Mealy machine is incomplete: " + "; ".join(rep.errors))
            st.stop()
        primary_mealy = mealy
        alphabet = primary_mealy.input_alphabet
    else:
        rep = validate_moore(moore)
        if not rep.is_valid:
            st.error("Active Moore machine is incomplete: " + "; ".join(rep.errors))
            st.stop()
        primary_moore = moore
        alphabet = primary_moore.input_alphabet

    st.markdown(f"**Allowed Input Alphabet Σ:** `{{{', '.join(alphabet)}}}`")

    # Input bar & quick helpers
    def _set_random_input() -> None:
        sep = "" if all(len(s) == 1 for s in alphabet) else " "
        st.session_state["sim_input"] = sep.join(random.choice(alphabet) for _ in range(6))
        st.session_state["sim_step_idx"] = 0

    def _clear_input() -> None:
        st.session_state["sim_input"] = ""
        st.session_state["sim_step_idx"] = 0

    in_c1, in_c2, in_c3 = st.columns([2.4, 0.8, 0.8])
    with in_c1:
        raw_input = st.text_input(
            "Input String w (leave blank or enter ε for empty string)",
            key="sim_input",
            placeholder="e.g. 101101 or space-separated symbols",
        )
    with in_c2:
        st.markdown("<div style='height:1.72rem;'></div>", unsafe_allow_html=True)
        st.button(
            "Random String",
            width="stretch",
            key="sim_rand_btn",
            on_click=_set_random_input,
        )
    with in_c3:
        st.markdown("<div style='height:1.72rem;'></div>", unsafe_allow_html=True)
        st.button(
            "Clear (ε)",
            width="stretch",
            key="sim_clear_btn",
            on_click=_clear_input,
        )

    # Run simulations
    res_mealy = simulate_mealy(primary_mealy, raw_input) if primary_mealy else None
    res_moore = simulate_moore(primary_moore, raw_input) if primary_moore else None

    if res_mealy and not res_mealy.valid:
        st.error(res_mealy.error)
        st.stop()
    if res_moore and not res_moore.valid:
        st.error(res_moore.error)
        st.stop()

    tokens = res_mealy.tokens if res_mealy else (res_moore.tokens if res_moore else [])
    total_steps = len(tokens)

    # Clamp step index
    cur_step = int(st.session_state.get("sim_step_idx", 0))
    if cur_step > total_steps:
        cur_step = total_steps
    if cur_step < 0:
        cur_step = 0
    st.session_state["sim_step_idx"] = cur_step

    # Summary comparison banner
    if res_mealy and res_moore:
        if total_steps == 0:
            st.info(
                f"**Empty Input (ε):** Mealy outputs `ε` (length 0), while Moore emits initial state output "
                f"`{res_moore.output_string}` (length 1). For all non-empty strings, aligned outputs match!"
            )
        elif res_mealy.aligned_output_sequence == res_moore.aligned_output_sequence:
            st.success(
                f"**Equivalent Output Verified!** &nbsp;|&nbsp; "
                f"Mealy: `{res_mealy.output_string}` &nbsp;|&nbsp; "
                f"Moore Full: `{res_moore.output_string}` &nbsp;|&nbsp; "
                f"Moore Aligned `[1:]`: `{res_moore.aligned_output_string}`"
            )
        else:
            st.error(
                f"**Output Mismatch:** Mealy `{res_mealy.output_string}` vs Moore Aligned `{res_moore.aligned_output_string}`"
            )
    elif res_mealy:
        st.success(f"**Mealy Output:** `{res_mealy.output_string}` &nbsp;|&nbsp; **Final State:** `{res_mealy.final_state}`")
    elif res_moore:
        st.success(
            f"**Moore Full Output:** `{res_moore.output_string}` &nbsp;|&nbsp; "
            f"**Aligned `[1:]`:** `{res_moore.aligned_output_string}` &nbsp;|&nbsp; **Final State:** `{res_moore.final_state}`"
        )

    # Step-by-step scrubber controls
    st.markdown("### Interactive Step-by-Step Playback")

    def _set_step(val: int) -> None:
        st.session_state["sim_step_idx"] = max(0, min(total_steps, val))

    sc1, sc2, sc3, sc4 = st.columns([0.8, 0.8, 0.8, 2.6])
    with sc1:
        st.button(
            "⟲ Reset",
            width="stretch",
            key="sim_reset",
            on_click=_set_step,
            args=(0,),
        )
    with sc2:
        st.button(
            "◀ Prev",
            width="stretch",
            disabled=(cur_step <= 0),
            key="sim_prev",
            on_click=_set_step,
            args=(cur_step - 1,),
        )
    with sc3:
        st.button(
            "Next ▶",
            width="stretch",
            disabled=(cur_step >= total_steps),
            key="sim_next",
            on_click=_set_step,
            args=(cur_step + 1,),
        )
    with sc4:
        if total_steps > 0:
            st.slider(
                "Step Timeline",
                min_value=0,
                max_value=total_steps,
                key="sim_step_idx",
                label_visibility="collapsed",
            )
        else:
            st.caption("Enter at least 1 input symbol to step through transitions.")

    cur_step = int(st.session_state.get("sim_step_idx", 0))
    if cur_step == 0:
        st.caption(f"**Step 0 / {total_steps}:** At initial state (before reading any input symbol).")
    else:
        st.caption(f"**Step {cur_step} / {total_steps}:** Processed symbol `{tokens[cur_step - 1]}`.")

    # Render machine graph(s) and trace table(s)
    if res_mealy and res_moore and primary_mealy and primary_moore:
        col_m, col_mo = st.columns(2, gap="large")
        with col_m:
            st.markdown(f"#### Mealy: {primary_mealy.name}")
            m_state, m_edge = _active_highlight_for_step(res_mealy, cur_step)
            render_graph_card(primary_mealy, active_state=m_state, active_edge=m_edge)
            st.dataframe(_steps_to_dataframe(res_mealy), hide_index=True, width="stretch")
        with col_mo:
            st.markdown(f"#### Moore: {primary_moore.name}")
            mo_state, mo_edge = _active_highlight_for_step(res_moore, cur_step)
            render_graph_card(primary_moore, active_state=mo_state, active_edge=mo_edge)
            st.dataframe(_steps_to_dataframe(res_moore), hide_index=True, width="stretch")
    elif res_mealy and primary_mealy:
        m_state, m_edge = _active_highlight_for_step(res_mealy, cur_step)
        g_c, t_c = st.columns([1.4, 1.0], gap="large")
        with g_c:
            render_graph_card(primary_mealy, active_state=m_state, active_edge=m_edge)
        with t_c:
            st.markdown("#### Execution Trace")
            st.dataframe(_steps_to_dataframe(res_mealy), hide_index=True, width="stretch")
    elif res_moore and primary_moore:
        mo_state, mo_edge = _active_highlight_for_step(res_moore, cur_step)
        g_c, t_c = st.columns([1.4, 1.0], gap="large")
        with g_c:
            render_graph_card(primary_moore, active_state=mo_state, active_edge=mo_edge)
        with t_c:
            st.markdown("#### Execution Trace")
            st.dataframe(_steps_to_dataframe(res_moore), hide_index=True, width="stretch")

    st.markdown("---")

    # Batch String Test Suite
    with st.expander("Batch String Test Suite", expanded=False):
        default_batch = "\n".join(
            [
                "".join(alphabet[:2]) if len(alphabet) >= 2 else alphabet[0],
                "".join([alphabet[0], alphabet[-1], alphabet[0]]),
                " ".join(alphabet * 2) if any(len(s) > 1 for s in alphabet) else "".join(alphabet * 3),
            ]
        )
        batch_text = st.text_area(
            "Enter one test string per line:",
            value=default_batch,
            height=110,
            key="sim_batch_area",
        )
        if st.button("Run Batch Suite", key="sim_run_batch"):
            lines = [ln.strip() for ln in batch_text.splitlines() if ln.strip()]
            batch_rows = []
            for test_w in lines:
                row_data: dict[str, str] = {"Input w": test_w}
                if primary_mealy:
                    rm = simulate_mealy(primary_mealy, test_w)
                    row_data["Mealy Output"] = rm.output_string if rm.valid else f"Error: {rm.error}"
                    row_data["Mealy Final"] = rm.final_state if rm.valid else "—"
                if primary_moore:
                    rmo = simulate_moore(primary_moore, test_w)
                    row_data["Moore Full"] = rmo.output_string if rmo.valid else f"Error: {rmo.error}"
                    row_data["Moore Aligned"] = rmo.aligned_output_string if rmo.valid else "—"
                    row_data["Moore Final"] = rmo.final_state if rmo.valid else "—"
                if primary_mealy and primary_moore:
                    rm = simulate_mealy(primary_mealy, test_w)
                    rmo = simulate_moore(primary_moore, test_w)
                    if rm.valid and rmo.valid:
                        row_data["Equivalence"] = (
                            "Equivalent"
                            if rm.aligned_output_sequence == rmo.aligned_output_sequence
                            else "Mismatch"
                        )
                    else:
                        row_data["Equivalence"] = "Invalid Input"
                batch_rows.append(row_data)
            st.dataframe(pd.DataFrame(batch_rows), hide_index=True, width="stretch")
