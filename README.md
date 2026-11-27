# Automata Studio — Mealy & Moore Machine Conversion Simulator

An interactive, university-grade Finite State Transducer (FST) workbench built with **Python** and **Streamlit** for creating, visualizing, converting, simulating, and verifying **Mealy** and **Moore** machines.

## Features

- **Mealy & Moore Machine Builders**: Configure formal 6-tuples $(Q, \Sigma, \Delta, \delta, \lambda, q_0)$, edit transition/output matrices in an interactive spreadsheet grid, load academic presets, or import/export JSON specifications.
- **Mealy → Moore Conversion**: Mathematically exact state-splitting algorithm analyzing incoming transition outputs $O(q)$, splitting states when $|O(q)| > 1$, and handling edge cases (states with no incoming transitions, optional unreachable state pruning).
- **Moore → Mealy Conversion**: Edge-projection algorithm computing $\lambda'(q, a) = \lambda(\delta(q, a))$ with zero state expansion.
- **Interactive Graph Visualization**: Dark-themed Graphviz state-transition diagrams with start pointers, grouped edge labels, `LR`/`TB` layout options, and active state/edge highlighting during simulation.
- **String Simulator & Equivalence Verifier**: Step-by-step scrubber (`Reset`, `Prev`, `Next`, timeline slider), side-by-side Mealy vs. Moore comparison (showing both full Moore output and aligned `[1:]` equivalence), exhaustive verification over $\Sigma^+$, and batch test suites.
- **Exportable Results**: Download transition tables (`.csv`), machine definitions (`.json`), Graphviz graphs (`.dot`), and complete step-by-step Markdown conversion reports (`.md`).

## Project Structure

```text
mealy moore/
├── app.py                     # Main Streamlit entry point & sidebar navigation
├── requirements.txt           # Project dependencies
├── .streamlit/config.toml     # Dark navy Streamlit theme configuration
├── core/
│   ├── models.py              # MealyMachine, MooreMachine, Conversion & Simulation models
│   ├── validation.py          # Completeness checks & reachability analysis
│   ├── converter.py           # mealy_to_moore(), moore_to_mealy(), verify_equivalence()
│   ├── simulator.py           # Tokenization & step-by-step trace execution
│   ├── presets.py             # Classic CS academic presets
│   └── exporters.py           # CSV, JSON, Markdown report & DataFrame utilities
├── ui/
│   ├── styles.py              # Custom dark CSS (navy/charcoal, purple & electric blue)
│   ├── visualizer.py          # Graphviz DOT generators with step highlighting
│   ├── components.py          # Reusable KPI tiles, step cards, graph & export bars
│   ├── state.py               # Session state & safe page navigation helpers
│   └── pages/                 # 7 interactive application pages
└── tests/                     # Pytest backend + Streamlit AppTest UI suite
```

## Quick Start

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Streamlit application**
   ```bash
   streamlit run app.py
   ```

3. **Run the automated test suite**
   ```bash
   pytest -v
   ```
