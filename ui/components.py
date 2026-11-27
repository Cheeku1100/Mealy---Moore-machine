"""Reusable Streamlit UI components for Automata Studio."""

from __future__ import annotations

import html
from typing import Any

import streamlit as st

from core.exporters import (
    export_conversion_markdown,
    export_machine_csv,
    export_machine_json,
)
from core.models import ConversionResult, ConversionStep, MealyMachine, MooreMachine
from core.validation import ValidationReport
from ui.visualizer import mealy_to_dot, moore_to_dot


def render_machine_summary_tiles(machine: MealyMachine | MooreMachine) -> None:
    """Render 4 compact KPI tiles summarizing a machine's 6-tuple."""
    c1, c2, c3, c4 = st.columns(4)
    tiles = [
        (c1, "States |Q|", str(len(machine.states))),
        (c2, "Inputs |Σ|", f"{len(machine.input_alphabet)} ({', '.join(machine.input_alphabet)})"),
        (c3, "Outputs |Δ|", f"{len(machine.output_alphabet)} ({', '.join(machine.output_alphabet)})"),
        (c4, "Initial State q₀", machine.initial_state or "—"),
    ]
    for col, label, value in tiles:
        with col:
            st.markdown(
                f"""
                <div class="metric-tile">
                    <div class="metric-label">{html.escape(label)}</div>
                    <div class="metric-value">{html.escape(value)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_formal_tuple(machine: MealyMachine | MooreMachine) -> None:
    """Display the formal 6-tuple definition of a machine."""
    mtype = "Mealy" if isinstance(machine, MealyMachine) else "Moore"
    out_rule = "λ: Q × Σ → Δ (on transitions)" if mtype == "Mealy" else "λ: Q → Δ (on states)"
    st.markdown(
        f"""
        <div class="formula-box">
        <b>{mtype} Machine M = (Q, Σ, Δ, δ, λ, q₀)</b><br/>
        Q = {{{html.escape(', '.join(machine.states))}}}<br/>
        Σ = {{{html.escape(', '.join(machine.input_alphabet))}}}<br/>
        Δ = {{{html.escape(', '.join(machine.output_alphabet))}}}<br/>
        q₀ = {html.escape(machine.initial_state)} &nbsp;|&nbsp; {out_rule}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_validation_banner(report: ValidationReport) -> None:
    """Display clear errors or warnings from machine validation."""
    if not report.is_valid:
        st.error(
            "**Machine Definition Incomplete / Invalid**\n\n"
            + "\n".join(f"- {err}" for err in report.errors[:8])
        )
    else:
        st.success("Machine definition is valid and complete (all δ and λ entries verified).")
    for warn in report.warnings:
        st.warning(warn)


def render_graph_card(
    machine: MealyMachine | MooreMachine,
    title: str | None = None,
    active_state: str | None = None,
    active_edge: tuple[str, str, str] | None = None,
    rankdir: str = "LR",
) -> str:
    """Render a Graphviz state diagram for a Mealy or Moore machine and return its DOT source."""
    if title:
        st.markdown(f"#### {title}")
    dot_source = (
        mealy_to_dot(machine, active_state=active_state, active_edge=active_edge, rankdir=rankdir)
        if isinstance(machine, MealyMachine)
        else moore_to_dot(machine, active_state=active_state, active_edge=active_edge, rankdir=rankdir)
    )
    st.markdown('<div class="graph-panel">', unsafe_allow_html=True)
    st.graphviz_chart(dot_source, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)
    return dot_source


def render_conversion_steps(steps: list[ConversionStep]) -> None:
    """Render numbered pedagogical derivation cards for a conversion result."""
    for step in steps:
        formula_html = (
            f'<div class="formula-box">{html.escape(step.formula)}</div>'
            if step.formula
            else ""
        )
        st.markdown(
            f"""
            <div class="step-card">
                <div class="step-header">
                    <span class="step-num">{step.step_number}</span>
                    <span class="step-title">{html.escape(step.title)}</span>
                </div>
                <p style="color:#cbd5e1; margin:0.25rem 0 0.4rem 0; font-size:0.93rem;">
                    {html.escape(step.explanation)}
                </p>
                {formula_html}
            </div>
            """,
            unsafe_allow_html=True,
        )
        if step.details:
            with st.expander(f"Inspect Step {step.step_number} Trace ({len(step.details)} entries)", expanded=False):
                st.code("\n".join(step.details), language="text")


def render_download_bar(
    machine: MealyMachine | MooreMachine,
    key_prefix: str,
    dot_source: str | None = None,
    conversion_result: ConversionResult | None = None,
    verification: dict[str, Any] | None = None,
) -> None:
    """Render download buttons for CSV, JSON, DOT, and optional Markdown conversion report."""
    slug = "".join(c.lower() if c.isalnum() else "_" for c in machine.name).strip("_") or "machine"
    if dot_source is None:
        dot_source = (
            mealy_to_dot(machine)
            if isinstance(machine, MealyMachine)
            else moore_to_dot(machine)
        )

    cols = st.columns(4 if conversion_result else 3)
    with cols[0]:
        st.download_button(
            label="Download CSV Table",
            data=export_machine_csv(machine),
            file_name=f"{slug}_table.csv",
            mime="text/csv",
            key=f"{key_prefix}_csv",
            width="stretch",
        )
    with cols[1]:
        st.download_button(
            label="Download JSON Spec",
            data=export_machine_json(machine),
            file_name=f"{slug}.json",
            mime="application/json",
            key=f"{key_prefix}_json",
            width="stretch",
        )
    with cols[2]:
        st.download_button(
            label="Download DOT Graph",
            data=dot_source,
            file_name=f"{slug}.dot",
            mime="text/vnd.graphviz",
            key=f"{key_prefix}_dot",
            width="stretch",
        )
    if conversion_result:
        with cols[3]:
            st.download_button(
                label="Download Report (.md)",
                data=export_conversion_markdown(conversion_result, verification=verification),
                file_name=f"{slug}_conversion_report.md",
                mime="text/markdown",
                key=f"{key_prefix}_md",
                width="stretch",
            )
