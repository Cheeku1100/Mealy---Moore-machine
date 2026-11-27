"""Interactive Moore Machine Builder page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core.exporters import import_machine_json
from core.models import MooreMachine
from core.presets import get_moore_presets
from core.validation import parse_csv_tokens, validate_moore
from ui.components import (
    render_download_bar,
    render_formal_tuple,
    render_graph_card,
    render_machine_summary_tiles,
    render_validation_banner,
)
from ui.state import navigate_to


def _build_editor_df(machine: MooreMachine) -> pd.DataFrame:
    """Build editable DataFrame for Moore state outputs and transitions."""
    rows = []
    for state in machine.states:
        out = machine.state_outputs.get(
            state, machine.output_alphabet[0] if machine.output_alphabet else ""
        )
        row: dict[str, str] = {
            "State": state,
            "State Output": out if out in machine.output_alphabet else (machine.output_alphabet[0] if machine.output_alphabet else ""),
        }
        for sym in machine.input_alphabet:
            nxt = machine.transitions.get((state, sym), machine.states[0] if machine.states else "")
            row[f"Next ({sym})"] = nxt if nxt in machine.states else (machine.states[0] if machine.states else "")
        rows.append(row)
    return pd.DataFrame(rows)


def render() -> None:
    """Render the Moore Machine Builder workspace."""
    st.markdown("## Moore Machine Builder")
    st.caption("Define states Q, alphabets Σ and Δ, initial state q₀, state outputs λ(q), and transitions δ(q, a).")

    machine: MooreMachine = st.session_state["moore_machine"]
    presets = get_moore_presets()

    # Preset & Import bar
    p_col1, p_col2, p_col3, p_col4 = st.columns([2.2, 1.1, 1.5, 1.0])
    with p_col1:
        selected_preset = st.selectbox(
            "Academic Preset Library",
            options=list(presets.keys()),
            key="moore_preset_select",
        )
    with p_col2:
        st.markdown("<div style='height:1.72rem;'></div>", unsafe_allow_html=True)
        if st.button("Load Preset", width="stretch", key="moore_load_preset"):
            loaded = presets[selected_preset]
            st.session_state["moore_machine"] = MooreMachine.from_dict(loaded.to_dict())
            st.session_state["last_moore_to_mealy"] = None
            st.success(f"Loaded preset: {loaded.name}")
            st.rerun()
    with p_col3:
        uploaded = st.file_uploader(
            "Import Moore JSON",
            type=["json"],
            key="moore_json_upload",
        )
        if uploaded is not None:
            try:
                raw = uploaded.getvalue().decode("utf-8")
                imported = import_machine_json(raw, expected_type="Moore")
                if isinstance(imported, MooreMachine):
                    st.session_state["moore_machine"] = imported
                    st.session_state["last_moore_to_mealy"] = None
                    st.success(f"Imported '{imported.name}' from JSON.")
                    st.rerun()
            except Exception as exc:
                st.error(f"Import failed: {exc}")
    with p_col4:
        st.markdown("<div style='height:1.72rem;'></div>", unsafe_allow_html=True)
        if st.button("New Blank", width="stretch", key="moore_new_blank"):
            st.session_state["moore_machine"] = MooreMachine(
                name="Custom Moore Machine",
                description="User-defined Moore machine.",
                states=["q0", "q1"],
                input_alphabet=["0", "1"],
                output_alphabet=["0", "1"],
                initial_state="q0",
                transitions={
                    ("q0", "0"): "q0",
                    ("q0", "1"): "q1",
                    ("q1", "0"): "q0",
                    ("q1", "1"): "q1",
                },
                state_outputs={"q0": "0", "q1": "1"},
            )
            st.session_state["last_moore_to_mealy"] = None
            st.rerun()

    st.markdown("---")

    # Configuration Form
    with st.expander("1. Machine Configuration (Q, Σ, Δ, q₀)", expanded=True):
        with st.form("moore_config_form"):
            fc1, fc2 = st.columns([1.2, 1.8])
            with fc1:
                name_val = st.text_input("Machine Name", value=machine.name)
            with fc2:
                desc_val = st.text_input("Description", value=machine.description)

            fc3, fc4, fc5, fc6 = st.columns([1.4, 1.2, 1.2, 1.0])
            with fc3:
                states_raw = st.text_input(
                    "States Q (comma-separated)",
                    value=", ".join(machine.states),
                    help="Example: r0, r1, r2",
                )
            with fc4:
                in_raw = st.text_input(
                    "Input Alphabet Σ",
                    value=", ".join(machine.input_alphabet),
                    help="Example: 0, 1",
                )
            with fc5:
                out_raw = st.text_input(
                    "Output Alphabet Δ",
                    value=", ".join(machine.output_alphabet),
                    help="Example: 0, 1, 2",
                )
            with fc6:
                parsed_preview = parse_csv_tokens(states_raw) or machine.states
                init_idx = (
                    parsed_preview.index(machine.initial_state)
                    if machine.initial_state in parsed_preview
                    else 0
                )
                init_val = st.selectbox("Initial State q₀", options=parsed_preview, index=init_idx)

            apply_cfg = st.form_submit_button("Apply Configuration", type="primary")

        if apply_cfg:
            new_states = parse_csv_tokens(states_raw)
            new_inputs = parse_csv_tokens(in_raw)
            new_outputs = parse_csv_tokens(out_raw)
            if not new_states or not new_inputs or not new_outputs:
                st.error("States Q, Input Alphabet Σ, and Output Alphabet Δ must each have at least one symbol.")
            else:
                chosen_init = init_val if init_val in new_states else new_states[0]
                new_trans: dict[tuple[str, str], str] = {}
                new_state_outs: dict[str, str] = {}
                for s in new_states:
                    prev_so = machine.state_outputs.get(s, new_outputs[0])
                    new_state_outs[s] = prev_so if prev_so in new_outputs else new_outputs[0]
                    for a in new_inputs:
                        prev_t = machine.transitions.get((s, a), new_states[0])
                        new_trans[(s, a)] = prev_t if prev_t in new_states else new_states[0]

                st.session_state["moore_machine"] = MooreMachine(
                    name=name_val.strip() or "Custom Moore Machine",
                    description=desc_val.strip(),
                    states=new_states,
                    input_alphabet=new_inputs,
                    output_alphabet=new_outputs,
                    initial_state=chosen_init,
                    transitions=new_trans,
                    state_outputs=new_state_outs,
                )
                st.session_state["last_moore_to_mealy"] = None
                st.success("Configuration applied.")
                st.rerun()

    machine = st.session_state["moore_machine"]

    # Transition & Output Table Editor
    st.markdown("### 2. State Outputs & Transition Table (λ, δ)")
    st.caption("Edit each state's output λ(q) and next states δ(q, a), then click Save Table.")

    editor_df = _build_editor_df(machine)
    col_cfg: dict[str, st.column_config.Column] = {
        "State": st.column_config.TextColumn("State q", disabled=True),
        "State Output": st.column_config.SelectboxColumn(
            "Output λ(q)",
            options=machine.output_alphabet,
            required=True,
        ),
    }
    for sym in machine.input_alphabet:
        col_cfg[f"Next ({sym})"] = st.column_config.SelectboxColumn(
            f"δ(q, {sym})",
            options=machine.states,
            required=True,
        )

    edited_df = st.data_editor(
        editor_df,
        column_config=col_cfg,
        hide_index=True,
        width="stretch",
        key=f"moore_editor_{len(machine.states)}_{'_'.join(machine.states)}_{'_'.join(machine.input_alphabet)}",
    )

    save_c1, _ = st.columns([1.2, 2.8])
    with save_c1:
        if st.button("Save Transition Table", type="primary", width="stretch", key="moore_save_table"):
            updated_trans: dict[tuple[str, str], str] = {}
            updated_state_outs: dict[str, str] = {}
            for _, row in edited_df.iterrows():
                st_name = str(row["State"])
                updated_state_outs[st_name] = str(row["State Output"])
                for sym in machine.input_alphabet:
                    updated_trans[(st_name, sym)] = str(row[f"Next ({sym})"])

            st.session_state["moore_machine"] = MooreMachine(
                name=machine.name,
                description=machine.description,
                states=list(machine.states),
                input_alphabet=list(machine.input_alphabet),
                output_alphabet=list(machine.output_alphabet),
                initial_state=machine.initial_state,
                transitions=updated_trans,
                state_outputs=updated_state_outs,
            )
            st.session_state["last_moore_to_mealy"] = None
            st.success("Moore transition & state output table saved!")
            st.rerun()

    machine = st.session_state["moore_machine"]
    report = validate_moore(machine)
    render_validation_banner(report)

    # Visualization & Formal Tuple
    st.markdown("### 3. Live State Diagram & Formal Definition")
    render_machine_summary_tiles(machine)
    st.markdown("")

    g_col, t_col = st.columns([1.5, 1.0], gap="large")
    with g_col:
        rankdir = st.radio(
            "Diagram Layout",
            options=["LR", "TB"],
            horizontal=True,
            key="moore_builder_rankdir",
        )
        dot_src = render_graph_card(machine, rankdir=rankdir)
    with t_col:
        render_formal_tuple(machine)
        st.markdown("**Legend**")
        st.markdown(
            "- **Purple border**: Initial state $q_0$\n"
            "- **Node label `q [y]`**: State `q` emits output `y`\n"
            "- **Edge label `a`**: Input symbol `a`"
        )
        if report.is_valid:
            if st.button("Convert to Mealy Machine →", type="primary", width="stretch", key="moore_go_convert"):
                navigate_to("Moore → Mealy Conversion")

    st.markdown("### 4. Export Moore Machine")
    render_download_bar(machine, key_prefix="moore_builder_dl", dot_source=dot_src)
