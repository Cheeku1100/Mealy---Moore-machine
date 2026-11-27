"""Theory & Documentation page for Automata Studio."""

from __future__ import annotations

import streamlit as st

from core.presets import get_mealy_presets, get_moore_presets
from ui.state import navigate_to


def render() -> None:
    """Render the Automata Theory & Documentation reference page."""
    st.markdown("## Theory & Documentation")
    st.caption(
        "Formal definitions, mathematical equivalence theorems, conversion algorithms, "
        "and worked academic examples for Finite State Transducers."
    )

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "Formal Definitions",
            "Mealy vs Moore Comparison",
            "Conversion Algorithms",
            "Worked Examples",
        ]
    )

    with tab1:
        c1, c2 = st.columns(2, gap="large")
        with c1:
            st.markdown(
                """
                <div class="studio-card">
                    <span class="badge badge-blue">Mealy Machine (1955)</span>
                    <h3 style="margin-top:0.65rem;">Formal 6-Tuple</h3>
                    <div class="formula-box">M = (Q, Σ, Δ, δ, λ, q₀)</div>
                    <ul style="color:#cbd5e1; font-size:0.92rem; line-height:1.65;">
                        <li><strong>Q</strong>: Finite non-empty set of states</li>
                        <li><strong>Σ</strong>: Finite input alphabet</li>
                        <li><strong>Δ</strong>: Finite output alphabet</li>
                        <li><strong>δ : Q × Σ → Q</strong>: Transition function</li>
                        <li><strong>λ : Q × Σ → Δ</strong>: Output function (depends on current state <em>and</em> input)</li>
                        <li><strong>q₀ ∈ Q</strong>: Initial state</li>
                    </ul>
                    <p style="color:#94a3b8; font-size:0.88rem;">
                        For input string <code>w = a₁a₂…aₙ</code> of length <code>n</code>, a Mealy machine produces
                        an output sequence <code>y₁y₂…yₙ</code> of length <strong>n</strong>.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                """
                <div class="studio-card">
                    <span class="badge badge-purple">Moore Machine (1956)</span>
                    <h3 style="margin-top:0.65rem;">Formal 6-Tuple</h3>
                    <div class="formula-box">M' = (Q', Σ, Δ, δ', λ', q₀')</div>
                    <ul style="color:#cbd5e1; font-size:0.92rem; line-height:1.65;">
                        <li><strong>Q'</strong>: Finite non-empty set of states</li>
                        <li><strong>Σ</strong>: Finite input alphabet</li>
                        <li><strong>Δ</strong>: Finite output alphabet</li>
                        <li><strong>δ' : Q' × Σ → Q'</strong>: Transition function</li>
                        <li><strong>λ' : Q' → Δ</strong>: Output function (depends <em>solely</em> on current state)</li>
                        <li><strong>q₀' ∈ Q'</strong>: Initial state</li>
                    </ul>
                    <p style="color:#94a3b8; font-size:0.88rem;">
                        For input string <code>w = a₁a₂…aₙ</code> of length <code>n</code>, a Moore machine produces
                        <code>λ'(q₀'), λ'(q₁'), …, λ'(qₙ')</code> of length <strong>n + 1</strong>.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            """
            <div class="studio-card">
                <span class="badge badge-green">Equivalence Criterion</span>
                <h4 style="margin-top:0.55rem;">When Are a Mealy Machine and Moore Machine Equivalent?</h4>
                <p style="color:#cbd5e1; font-size:0.92rem; line-height:1.6;">
                    A Mealy machine <code>M</code> emits <code>ε</code> on empty input, while a Moore machine <code>M'</code>
                    always emits its initial state output <code>λ'(q₀')</code> at <code>t = 0</code>.
                    Therefore, <code>M</code> and <code>M'</code> are defined to be <strong>equivalent</strong> iff for every
                    non-empty input string <code>w ∈ Σ⁺</code>:
                </p>
                <div class="formula-box">Output_Mealy(w) = Output_Moore(w)[1:]</div>
                <p style="color:#94a3b8; font-size:0.88rem; margin-bottom:0;">
                    That is, ignoring the initial <code>t = 0</code> Moore output, both machines emit the exact same symbol
                    at every input step <code>1, 2, …, |w|</code>.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with tab2:
        st.markdown(
            """
            <div class="studio-card">
                <h3>Architectural &amp; Theoretical Comparison</h3>
                <table style="width:100%; border-collapse:collapse; font-size:0.91rem; color:#e2e8f0;">
                    <thead>
                        <tr style="border-bottom:1px solid rgba(148,163,184,0.3); text-align:left; color:#93c5fd;">
                            <th style="padding:0.55rem;">Dimension</th>
                            <th style="padding:0.55rem;">Mealy Machine</th>
                            <th style="padding:0.55rem;">Moore Machine</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr style="border-bottom:1px solid rgba(148,163,184,0.12);">
                            <td style="padding:0.55rem; color:#94a3b8;">Output Dependency</td>
                            <td style="padding:0.55rem;">Current state <strong>q</strong> and current input <strong>a</strong></td>
                            <td style="padding:0.55rem;">Current state <strong>q</strong> only</td>
                        </tr>
                        <tr style="border-bottom:1px solid rgba(148,163,184,0.12);">
                            <td style="padding:0.55rem; color:#94a3b8;">Diagram Placement</td>
                            <td style="padding:0.55rem;">Outputs written on transition arrows (<code>a / y</code>)</td>
                            <td style="padding:0.55rem;">Outputs written inside state circles (<code>q [y]</code>)</td>
                        </tr>
                        <tr style="border-bottom:1px solid rgba(148,163,184,0.12);">
                            <td style="padding:0.55rem; color:#94a3b8;">Output Length (|w| = n)</td>
                            <td style="padding:0.55rem;"><code>n</code> symbols</td>
                            <td style="padding:0.55rem;"><code>n + 1</code> symbols</td>
                        </tr>
                        <tr style="border-bottom:1px solid rgba(148,163,184,0.12);">
                            <td style="padding:0.55rem; color:#94a3b8;">State Complexity</td>
                            <td style="padding:0.55rem;">Fewer or equal states (<code>|Q|</code>)</td>
                            <td style="padding:0.55rem;">Up to <code>|Q| × |Δ|</code> states after conversion</td>
                        </tr>
                        <tr style="border-bottom:1px solid rgba(148,163,184,0.12);">
                            <td style="padding:0.55rem; color:#94a3b8;">Hardware Response</td>
                            <td style="padding:0.55rem;">Asynchronous reaction to input change (faster, potential glitches)</td>
                            <td style="padding:0.55rem;">Synchronous with clock state transitions (glitch-free)</td>
                        </tr>
                        <tr>
                            <td style="padding:0.55rem; color:#94a3b8;">Typical Applications</td>
                            <td style="padding:0.55rem;">Serial adders, sequence detectors, protocol encoders</td>
                            <td style="padding:0.55rem;">Traffic controllers, counters, synchronous digital logic</td>
                        </tr>
                    </tbody>
                </table>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with tab3:
        st.markdown(
            """
            <div class="studio-card">
                <span class="badge badge-blue">Algorithm 1</span>
                <h3 style="margin-top:0.6rem;">Mealy → Moore Conversion (State Splitting)</h3>
                <ol style="color:#cbd5e1; font-size:0.93rem; line-height:1.7;">
                    <li><strong>Compute Incoming Output Sets:</strong> For each state <code>q ∈ Q</code>, collect
                    <code>O(q) = { λ(p, a) | p ∈ Q, a ∈ Σ, δ(p, a) = q }</code>.</li>
                    <li><strong>Split States:</strong> Create a Moore state <code>(q, y)</code> for every <code>y ∈ O(q)</code>
                    and set its state output <code>λ'((q, y)) = y</code>. If <code>O(q) = ∅</code> (e.g., an initial state
                    with no incoming edges), assign a single copy <code>(q, y₀)</code> using a default symbol <code>y₀ ∈ Δ</code>.</li>
                    <li><strong>Select Initial State:</strong> Pick <code>q₀' = (q₀, y)</code> from the copies of <code>q₀</code>.</li>
                    <li><strong>Wire Transitions:</strong> For every state <code>(q, y) ∈ Q'</code> and input <code>a ∈ Σ</code>, set
                    <code>δ'((q, y), a) = (δ(q, a), λ(q, a))</code>.</li>
                </ol>
            </div>
            <div class="studio-card">
                <span class="badge badge-purple">Algorithm 2</span>
                <h3 style="margin-top:0.6rem;">Moore → Mealy Conversion (Edge Projection)</h3>
                <ol style="color:#cbd5e1; font-size:0.93rem; line-height:1.7;">
                    <li><strong>Preserve State Space:</strong> Keep <code>Q' = Q</code>, <code>Σ' = Σ</code>, <code>Δ' = Δ</code>,
                    and <code>q₀' = q₀</code>.</li>
                    <li><strong>Preserve Transitions:</strong> Set <code>δ'(q, a) = δ(q, a)</code> for all <code>q ∈ Q, a ∈ Σ</code>.</li>
                    <li><strong>Project State Outputs onto Edges:</strong> For every transition <code>(q, a)</code>, set
                    <code>λ'(q, a) = λ(δ(q, a))</code> — the output of the destination Moore state.</li>
                </ol>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with tab4:
        st.markdown("### Interactive Academic Presets")
        st.caption("Load any classic textbook machine into the active workspace with one click.")
        mealy_presets = get_mealy_presets()
        moore_presets = get_moore_presets()

        wc1, wc2 = st.columns(2, gap="large")
        with wc1:
            st.markdown("#### Mealy Presets")
            for idx, (name, m) in enumerate(mealy_presets.items()):
                st.markdown(
                    f"""
                    <div class="studio-card">
                        <h4 style="margin-bottom:0.25rem;">{name}</h4>
                        <p style="color:#94a3b8; font-size:0.86rem; margin-bottom:0.4rem;">{m.description}</p>
                        <code style="font-size:0.8rem;">|Q|={len(m.states)} | Σ={{{', '.join(m.input_alphabet)}}}</code>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button(f"Load & Convert '{name}'", key=f"doc_load_mealy_{idx}", width="stretch"):
                    st.session_state["mealy_machine"] = m
                    navigate_to("Mealy → Moore Conversion")

        with wc2:
            st.markdown("#### Moore Presets")
            for idx, (name, m) in enumerate(moore_presets.items()):
                st.markdown(
                    f"""
                    <div class="studio-card">
                        <h4 style="margin-bottom:0.25rem;">{name}</h4>
                        <p style="color:#94a3b8; font-size:0.86rem; margin-bottom:0.4rem;">{m.description}</p>
                        <code style="font-size:0.8rem;">|Q|={len(m.states)} | Σ={{{', '.join(m.input_alphabet)}}}</code>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button(f"Load & Convert '{name}'", key=f"doc_load_moore_{idx}", width="stretch"):
                    st.session_state["moore_machine"] = m
                    navigate_to("Moore → Mealy Conversion")
