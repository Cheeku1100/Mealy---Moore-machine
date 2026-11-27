"""Home dashboard page for Automata Studio."""

from __future__ import annotations

import html

import streamlit as st

from core.simulator import simulate_mealy, simulate_moore
from core.validation import validate_mealy, validate_moore
from ui.components import render_graph_card
from ui.state import navigate_to


def render() -> None:
    """Render the Automata Studio main dashboard."""
    st.markdown(
        """
        <div class="studio-hero">
            <div class="studio-hero-tag">Finite State Transducer Workbench</div>
            <h1>Automata Studio</h1>
            <div class="studio-hero-sub">Mealy &amp; Moore Machine Conversion Simulator</div>
            <p class="studio-hero-desc">
                Design deterministic finite-state machines with outputs, execute mathematically exact
                <strong>Mealy ↔ Moore</strong> conversions with step-by-step derivations, visualize
                state-transition graphs, and verify input-output equivalence in real time.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Two prominent conversion options
    st.markdown("### Choose a Conversion Workflow")
    col_l, col_r = st.columns(2, gap="large")

    with col_l:
        st.markdown(
            """
            <div class="studio-card">
                <span class="badge badge-blue">State-Splitting Algorithm</span>
                <h3 style="margin-top:0.65rem;">Mealy → Moore Conversion</h3>
                <p style="color:#94a3b8; font-size:0.92rem; line-height:1.55;">
                    Transform edge-based outputs <code>λ(q, a)</code> into state-based outputs
                    <code>λ'(q')</code> by inspecting incoming transitions <code>O(q)</code> and
                    splitting states that receive multiple distinct output symbols.
                </p>
                <div class="formula-box">δ'((q, y), a) = (δ(q, a), λ(q, a)) &nbsp;|&nbsp; λ'((q, y)) = y</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        c_btn1, c_btn2 = st.columns(2)
        with c_btn1:
            if st.button("Convert Mealy → Moore", type="primary", width="stretch", key="home_m2mo"):
                navigate_to("Mealy → Moore Conversion")
        with c_btn2:
            if st.button("Edit Mealy Machine", width="stretch", key="home_edit_mealy"):
                navigate_to("Mealy Machine Builder")

    with col_r:
        st.markdown(
            """
            <div class="studio-card">
                <span class="badge badge-purple">Edge-Projection Algorithm</span>
                <h3 style="margin-top:0.65rem;">Moore → Mealy Conversion</h3>
                <p style="color:#94a3b8; font-size:0.92rem; line-height:1.55;">
                    Push state-bound outputs <code>λ(p)</code> onto incoming transitions while
                    preserving the exact state set <code>Q</code>, input alphabet <code>Σ</code>,
                    and transition topology <code>δ</code> without any state expansion.
                </p>
                <div class="formula-box">δ'(q, a) = δ(q, a) &nbsp;|&nbsp; λ'(q, a) = λ(δ(q, a))</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        c_btn3, c_btn4 = st.columns(2)
        with c_btn3:
            if st.button("Convert Moore → Mealy", type="primary", width="stretch", key="home_mo2m"):
                navigate_to("Moore → Mealy Conversion")
        with c_btn4:
            if st.button("Edit Moore Machine", width="stretch", key="home_edit_moore"):
                navigate_to("Moore Machine Builder")

    st.markdown("---")

    # Quick-start & Machine theory overview
    qs_col, th_col = st.columns([1.05, 1.15], gap="large")

    with qs_col:
        st.markdown(
            """
            <div class="studio-card">
                <span class="badge badge-green">Quick-Start Guide</span>
                <h3 style="margin-top:0.6rem;">How to Use Automata Studio</h3>
                <ol style="color:#cbd5e1; font-size:0.92rem; line-height:1.7; padding-left:1.2rem; margin-bottom:0.2rem;">
                    <li><strong>Build or Load a Machine:</strong> Open <em>Mealy</em> or <em>Moore Machine Builder</em> to create your own 6-tuple or load an academic preset.</li>
                    <li><strong>Run Conversion:</strong> Navigate to <em>Mealy → Moore</em> or <em>Moore → Mealy</em> to inspect the converted table, split mapping, and step-by-step derivation.</li>
                    <li><strong>Simulate &amp; Compare:</strong> Use <em>String Simulator</em> to step through input strings and verify output equivalence side-by-side.</li>
                    <li><strong>Export Artifacts:</strong> Download transition tables (<code>.csv</code>), machine specs (<code>.json</code>), Graphviz graphs (<code>.dot</code>), and full reports (<code>.md</code>).</li>
                </ol>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with th_col:
        st.markdown(
            """
            <div class="studio-card">
                <span class="badge badge-amber">Automata Theory Overview</span>
                <h3 style="margin-top:0.6rem;">Mealy vs. Moore Transducers</h3>
                <p style="color:#94a3b8; font-size:0.9rem; line-height:1.55; margin-bottom:0.65rem;">
                    Both machines are deterministic finite-state transducers defined over
                    <code>M = (Q, Σ, Δ, δ, λ, q₀)</code>, differing strictly in how outputs are emitted:
                </p>
                <table style="width:100%; border-collapse:collapse; font-size:0.86rem; color:#e2e8f0;">
                    <thead>
                        <tr style="border-bottom:1px solid rgba(148,163,184,0.25); text-align:left; color:#93c5fd;">
                            <th style="padding:0.4rem 0.35rem;">Property</th>
                            <th style="padding:0.4rem 0.35rem;">Mealy Machine</th>
                            <th style="padding:0.4rem 0.35rem;">Moore Machine</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr style="border-bottom:1px solid rgba(148,163,184,0.12);">
                            <td style="padding:0.4rem 0.35rem; color:#94a3b8;">Output Function</td>
                            <td style="padding:0.4rem 0.35rem;"><code>λ: Q × Σ → Δ</code></td>
                            <td style="padding:0.4rem 0.35rem;"><code>λ: Q → Δ</code></td>
                        </tr>
                        <tr style="border-bottom:1px solid rgba(148,163,184,0.12);">
                            <td style="padding:0.4rem 0.35rem; color:#94a3b8;">Output Length for w</td>
                            <td style="padding:0.4rem 0.35rem;"><code>|w|</code></td>
                            <td style="padding:0.4rem 0.35rem;"><code>|w| + 1</code> (includes t=0)</td>
                        </tr>
                        <tr>
                            <td style="padding:0.4rem 0.35rem; color:#94a3b8;">State Count</td>
                            <td style="padding:0.4rem 0.35rem;">Typically fewer states</td>
                            <td style="padding:0.4rem 0.35rem;">Up to <code>|Q|·|Δ|</code> states</td>
                        </tr>
                    </tbody>
                </table>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("---")

    # Interactive Simulator Workspace Preview
    st.markdown("### Interactive Simulator Workspace")
    mealy = st.session_state["mealy_machine"]
    moore = st.session_state["moore_machine"]
    mealy_valid = validate_mealy(mealy).is_valid
    moore_valid = validate_moore(moore).is_valid

    w1, w2 = st.columns(2, gap="large")
    with w1:
        status_badge = '<span class="badge badge-green">Valid</span>' if mealy_valid else '<span class="badge badge-amber">Needs Attention</span>'
        st.markdown(
            f"""
            <div class="studio-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span class="badge badge-blue">Active Mealy Machine</span>
                    {status_badge}
                </div>
                <h4 style="margin:0.55rem 0 0.25rem 0;">{html.escape(mealy.name)}</h4>
                <p style="color:#94a3b8; font-size:0.85rem; margin:0;">
                    States: <code>{len(mealy.states)}</code> &nbsp;|&nbsp;
                    Σ = <code>{{{html.escape(', '.join(mealy.input_alphabet))}}}</code> &nbsp;|&nbsp;
                    q₀ = <code>{html.escape(mealy.initial_state)}</code>
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_graph_card(mealy)

    with w2:
        status_badge_m = '<span class="badge badge-green">Valid</span>' if moore_valid else '<span class="badge badge-amber">Needs Attention</span>'
        st.markdown(
            f"""
            <div class="studio-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span class="badge badge-purple">Active Moore Machine</span>
                    {status_badge_m}
                </div>
                <h4 style="margin:0.55rem 0 0.25rem 0;">{html.escape(moore.name)}</h4>
                <p style="color:#94a3b8; font-size:0.85rem; margin:0;">
                    States: <code>{len(moore.states)}</code> &nbsp;|&nbsp;
                    Σ = <code>{{{html.escape(', '.join(moore.input_alphabet))}}}</code> &nbsp;|&nbsp;
                    q₀ = <code>{html.escape(moore.initial_state)}</code>
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_graph_card(moore)

    # Quick Inline Test Strip
    st.markdown("#### Quick String Test on Active Machines")
    q_col1, q_col2, q_col3 = st.columns([2.2, 1, 1])
    with q_col1:
        quick_input = st.text_input(
            "Input string w",
            value=st.session_state.get("sim_input", "101101"),
            key="home_quick_input",
            placeholder="e.g. 101101 or tick tick ped",
        )
    with q_col2:
        st.markdown("<div style='height:1.75rem;'></div>", unsafe_allow_html=True)
        run_quick = st.button("Test String", type="primary", width="stretch", key="home_run_quick")
    with q_col3:
        st.markdown("<div style='height:1.75rem;'></div>", unsafe_allow_html=True)
        if st.button("Open Full Simulator", width="stretch", key="home_open_sim"):
            st.session_state["sim_input"] = quick_input
            navigate_to("String Simulator")

    if run_quick or quick_input:
        r_mealy = simulate_mealy(mealy, quick_input)
        r_moore = simulate_moore(moore, quick_input)
        res_c1, res_c2 = st.columns(2)
        with res_c1:
            if r_mealy.valid:
                st.info(
                    f"**Mealy ({mealy.name})**\n\n"
                    f"Output: `{r_mealy.output_string}` | Final state: `{r_mealy.final_state}`"
                )
            else:
                st.warning(f"Mealy input notice: {r_mealy.error}")
        with res_c2:
            if r_moore.valid:
                st.info(
                    f"**Moore ({moore.name})**\n\n"
                    f"Full Output: `{r_moore.output_string}` (Aligned: `{r_moore.aligned_output_string}`) | Final state: `{r_moore.final_state}`"
                )
            else:
                st.warning(f"Moore input notice: {r_moore.error}")
