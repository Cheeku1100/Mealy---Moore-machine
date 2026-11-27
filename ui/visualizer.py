"""Graphviz DOT diagram builders for Mealy and Moore finite state machines."""

from __future__ import annotations

from collections import defaultdict

import graphviz

from core.models import MealyMachine, MooreMachine


def _escape_dot(text: str) -> str:
    """Escape characters that have special meaning inside DOT quoted strings."""
    return text.replace("\\", "\\\\").replace('"', '\\"')


def _build_base_graph(rankdir: str = "LR") -> graphviz.Digraph:
    """Create a dark-themed Graphviz Digraph configured for Streamlit rendering."""
    dot = graphviz.Digraph()
    dot.attr(
        rankdir=rankdir,
        bgcolor="transparent",
        pad="0.3",
        nodesep="0.55",
        ranksep="0.75",
        splines="true",
    )
    dot.attr(
        "node",
        shape="circle",
        style="filled",
        fillcolor="#161f33",
        color="#6366f1",
        penwidth="2.0",
        fontcolor="#f8fafc",
        fontname="Inter, Helvetica, Arial, sans-serif",
        fontsize="12",
        width="0.78",
        fixedsize="false",
    )
    dot.attr(
        "edge",
        color="#64748b",
        penwidth="1.6",
        fontcolor="#cbd5e1",
        fontname="JetBrains Mono, Consolas, monospace",
        fontsize="10.5",
        arrowsize="0.8",
    )
    return dot


def mealy_to_dot(
    machine: MealyMachine,
    active_state: str | None = None,
    active_edge: tuple[str, str, str] | None = None,
    rankdir: str = "LR",
) -> str:
    """Generate a DOT representation of a MealyMachine with optional active state/edge highlight."""
    dot = _build_base_graph(rankdir=rankdir)
    node_ids = {state: f"n{idx}" for idx, state in enumerate(machine.states)}

    # Start pointer
    if machine.initial_state in node_ids:
        dot.node("__start__", label="", shape="point", width="0.14", color="#38bdf8", fillcolor="#38bdf8")
        dot.edge("__start__", node_ids[machine.initial_state], color="#38bdf8", penwidth="2.0")

    for state in machine.states:
        nid = node_ids[state]
        is_active = state == active_state
        is_init = state == machine.initial_state
        if is_active:
            dot.node(
                nid,
                label=_escape_dot(state),
                fillcolor="#0e3a4c",
                color="#38bdf8",
                penwidth="3.0",
                fontcolor="#ffffff",
            )
        elif is_init:
            dot.node(
                nid,
                label=_escape_dot(state),
                fillcolor="#1d2442",
                color="#8b5cf6",
                penwidth="2.5",
            )
        else:
            dot.node(nid, label=_escape_dot(state))

    # Group parallel edges between the same (src, dst) pair for cleaner diagrams.
    grouped_edges: dict[tuple[str, str], list[tuple[str, str]]] = defaultdict(list)
    for state in machine.states:
        for sym in machine.input_alphabet:
            dst = machine.transitions.get((state, sym))
            out = machine.outputs.get((state, sym), "?")
            if dst and dst in node_ids:
                grouped_edges[(state, dst)].append((sym, out))

    for (src, dst), pairs in grouped_edges.items():
        labels = [f"{sym} / {out}" for sym, out in pairs]
        edge_label = "\\n".join(_escape_dot(lbl) for lbl in labels)
        is_edge_active = (
            active_edge is not None
            and active_edge[0] == src
            and active_edge[1] == dst
            and any(sym == active_edge[2] for sym, _ in pairs)
        )
        if is_edge_active:
            dot.edge(
                node_ids[src],
                node_ids[dst],
                label=f" {edge_label} ",
                color="#38bdf8",
                fontcolor="#38bdf8",
                penwidth="2.8",
            )
        else:
            dot.edge(node_ids[src], node_ids[dst], label=f" {edge_label} ")

    return dot.source


def moore_to_dot(
    machine: MooreMachine,
    active_state: str | None = None,
    active_edge: tuple[str, str, str] | None = None,
    rankdir: str = "LR",
) -> str:
    """Generate a DOT representation of a MooreMachine showing state/output inside nodes."""
    dot = _build_base_graph(rankdir=rankdir)
    node_ids = {state: f"n{idx}" for idx, state in enumerate(machine.states)}

    if machine.initial_state in node_ids:
        dot.node("__start__", label="", shape="point", width="0.14", color="#a855f7", fillcolor="#a855f7")
        dot.edge("__start__", node_ids[machine.initial_state], color="#a855f7", penwidth="2.0")

    for state in machine.states:
        nid = node_ids[state]
        out = machine.state_outputs.get(state, "?")
        node_label = f"{_escape_dot(state)}\\n[{_escape_dot(out)}]"
        is_active = state == active_state
        is_init = state == machine.initial_state
        if is_active:
            dot.node(
                nid,
                label=node_label,
                fillcolor="#2e1b4b",
                color="#c084fc",
                penwidth="3.0",
                fontcolor="#ffffff",
            )
        elif is_init:
            dot.node(
                nid,
                label=node_label,
                fillcolor="#1b233d",
                color="#a855f7",
                penwidth="2.5",
            )
        else:
            dot.node(nid, label=node_label, color="#818cf8")

    grouped_edges: dict[tuple[str, str], list[str]] = defaultdict(list)
    for state in machine.states:
        for sym in machine.input_alphabet:
            dst = machine.transitions.get((state, sym))
            if dst and dst in node_ids:
                grouped_edges[(state, dst)].append(sym)

    for (src, dst), syms in grouped_edges.items():
        edge_label = ", ".join(_escape_dot(s) for s in syms)
        is_edge_active = (
            active_edge is not None
            and active_edge[0] == src
            and active_edge[1] == dst
            and active_edge[2] in syms
        )
        if is_edge_active:
            dot.edge(
                node_ids[src],
                node_ids[dst],
                label=f" {edge_label} ",
                color="#c084fc",
                fontcolor="#e9d5ff",
                penwidth="2.8",
            )
        else:
            dot.edge(node_ids[src], node_ids[dst], label=f" {edge_label} ")

    return dot.source
