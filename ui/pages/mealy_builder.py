"""Interactive Mealy Machine Builder page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core.exporters import import_machine_json
from core.models import MealyMachine
from core.presets import get_mealy_presets
from core.validation import parse_csv_tokens, validate_mealy
from ui.components import (
    render_download_bar,
    render_formal_tuple,
    render_graph_card,
    render_machine_summary_tiles,
    render_validation_banner,
)
from ui.state import navigate_to


def _build_editor_df(machine: MealyMachine) -> pd.DataFrame:
    """Build editable DataFrame for Mealy transitions and outputs."""
    rows = []
    for state in machine.states:
        row: dict[str, str] = {"State": state}
        for sym in machine.input_alphabet:
            nxt = machine.transitions.get((state, sym), machine.states[0] if machine.states else "")
            out = machine.outputs.get((state, sym), machine.output_alphabet[0] if machine.output_alphabet else "")
            row[f"Next ({sym})"] = nxt if nxt in machine.states else (machine.states[0] if machine.states else "")
            row[f"Out ({sym})"] = out if out in machine.output_alphabet else (machine.output_alphabet[0] if machine.output_alphabet else "")
        rows.append(row)
    return pd.DataFrame(rows)


def render() -> None:
    """Render the Mealy Machine Builder workspace."""
    st.markdown("## Mealy Machine Builder")
    st.caption("Define states Q, alphabets Σ and Δ, initial state q₀, and transition-output functions δ, λ.")

    machine: MealyMachine = st.session_state["mealy_machine"]
    presets = get_mealy_presets()

    # Preset & Import bar
    with st.container():
        p_col1, p_col2, p_col3, p_col4 = st.columns([2.2, 1.1, 1.5, 1.0])
        with p_col1:
            selected_preset = st.selectbox(
                "Academic Preset Library",
                options=list(presets.keys()),
                key="mealy_preset_select",
            )
        with p_col2:
            st.markdown("<div style='height:1.72rem;'></div>", unsafe_allow_html=True)
            if st.button("Load Preset", width="stretch", key="mealy_load_preset"):
                loaded = presets[selected_preset]
                st.session_state["mealy_machine"] = MealyMachine.from_dict(loaded.to_dict())
                st.session_state["last_mealy_to_moore"] = None
                st.success(f"Loaded preset: {loaded.name}")
                st.rerun()
        with p_col3:
            uploaded = st.file_uploader(
                "Import Mealy JSON",
                type=["json"],
                key="mealy_json_upload",
                label_visibility="visible",
            )
            if uploaded is not None:
                try:
                    raw = uploaded.getvalue().decode("utf-8")
                    imported = import_machine_json(raw, expected_type="Mealy")
                    if isinstance(imported, MealyMachine):
                        st.session_state["mealy_machine"] = imported
                        st.session_state["last_mealy_to_moore"] = None
                        st.success(f"Imported '{imported.name}' from JSON.")
                        st.rerun()
                except Exception as exc:
                    st.error(f"Import failed: {exc}")
        with p_col4:
            st.markdown("<div style='height:1.72rem;'></div>", unsafe_allow_html=True)
            if st.button("New Blank", width="stretch", key="mealy_new_blank"):
                st.session_state["mealy_machine"] = MealyMachine(
                    name="Custom Mealy Machine",
                    description="User-defined Mealy machine.",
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
                    outputs={
                        ("q0", "0"): "0",
                        ("q0", "1"): "0",
                        ("q1", "0"): "0",
                        ("q1", "1"): "1",
                    },
                )
                st.session_state["last_mealy_to_moore"] = None
                st.rerun()

    st.markdown("---")

    # Configuration Form
    with st.expander("1. Machine Configuration (Q, Σ, Δ, q₀)", expanded=True):
        with st.form("mealy_config_form"):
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
                    help="Example: q0, q1, q2",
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
                    help="Example: 0, 1",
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
                new_outs: dict[tuple[str, str], str] = {}
                for s in new_states:
                    for a in new_inputs:
                        prev_t = machine.transitions.get((s, a), new_states[0])
                        prev_o = machine.outputs.get((s, a), new_outputs[0])
                        new_trans[(s, a)] = prev_t if prev_t in new_states else new_states[0]
                        new_outs[(s, a)] = prev_o if prev_o in new_outputs else new_outputs[0]

                st.session_state["mealy_machine"] = MealyMachine(
                    name=name_val.strip() or "Custom Mealy Machine",
                    description=desc_val.strip(),
                    states=new_states,
                    input_alphabet=new_inputs,
                    output_alphabet=new_outputs,
                    initial_state=chosen_init,
                    transitions=new_trans,
                    outputs=new_outs,
                )
                st.session_state["last_mealy_to_moore"] = None
                st.success("Configuration applied.")
                st.rerun()

    machine = st.session_state["mealy_machine"]

    # Transition & Output Table Editor
    st.markdown("### 2. Transition & Output Table (δ, λ)")
    st.caption("Edit next states and transition outputs directly in the grid, then click Save Table.")

    editor_df = _build_editor_df(machine)
    col_cfg: dict[str, st.column_config.Column] = {
        "State": st.column_config.TextColumn("State q", disabled=True),
    }
    for sym in machine.input_alphabet:
        col_cfg[f"Next ({sym})"] = st.column_config.SelectboxColumn(
            f"δ(q, {sym})",
            options=machine.states,
            required=True,
        )
        col_cfg[f"Out ({sym})"] = st.column_config.SelectboxColumn(
            f"λ(q, {sym})",
            options=machine.output_alphabet,
            required=True,
        )

    edited_df = st.data_editor(
        editor_df,
        column_config=col_cfg,
        hide_index=True,
        width="stretch",
        key=f"mealy_editor_{len(machine.states)}_{'_'.join(machine.states)}_{'_'.join(machine.input_alphabet)}",
    )

    save_c1, save_c2 = st.columns([1.2, 2.8])
    with save_c1:
        if st.button("Save Transition Table", type="primary", width="stretch", key="mealy_save_table"):
            updated_trans: dict[tuple[str, str], str] = {}
            updated_outs: dict[tuple[str, str], str] = {}
            for _, row in edited_df.iterrows():
                st_name = str(row["State"])
                for sym in machine.input_alphabet:
                    updated_trans[(st_name, sym)] = str(row[f"Next ({sym})"])
                    updated_outs[(st_name, sym)] = str(row[f"Out ({sym})"])

            st.session_state["mealy_machine"] = MealyMachine(
                name=machine.name,
                description=machine.description,
                states=list(machine.states),
                input_alphabet=list(machine.input_alphabet),
                output_alphabet=list(machine.output_alphabet),
                initial_state=machine.initial_state,
                transitions=updated_trans,
                outputs=updated_outs,
            )
            st.session_state["last_mealy_to_moore"] = None
            st.success("Mealy transition & output table saved!")
            st.rerun()

    machine = st.session_state["mealy_machine"]
    report = validate_mealy(machine)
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
            key="mealy_builder_rankdir",
        )
        dot_src = render_graph_card(machine, rankdir=rankdir)
    with t_col:
        render_formal_tuple(machine)
        st.markdown("**Legend**")
        st.markdown(
            "- **Purple border**: Initial state $q_0$\n"
            "- **Edge label `a / y`**: Input `a` produces output `y`\n"
            "- **Arrow from dot**: Entry into initial state"
        )
        if report.is_valid:
            if st.button("Convert to Moore Machine →", type="primary", width="stretch", key="mealy_go_convert"):
                navigate_to("Mealy → Moore Conversion")

    st.markdown("### 4. Export Mealy Machine")
    render_download_bar(machine, key_prefix="mealy_builder_dl", dot_source=dot_src)
