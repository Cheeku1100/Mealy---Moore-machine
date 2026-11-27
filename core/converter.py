"""Mathematically exact Mealy <-> Moore conversion algorithms and equivalence verification."""

from __future__ import annotations

from collections import deque
from itertools import product
from typing import Any

from core.models import (
    ConversionResult,
    ConversionStep,
    MealyMachine,
    MooreMachine,
)
from core.simulator import simulate_mealy, simulate_moore
from core.validation import find_reachable_states, validate_mealy, validate_moore


def _make_unique_label(base: str, used: set[str]) -> str:
    """Create a collision-free state label."""
    if base not in used:
        used.add(base)
        return base
    suffix = 2
    while f"{base}_{suffix}" in used:
        suffix += 1
    candidate = f"{base}_{suffix}"
    used.add(candidate)
    return candidate


def mealy_to_moore(
    machine: MealyMachine,
    default_initial_output: str | None = None,
    prune_unreachable: bool = False,
) -> ConversionResult:
    """Convert a deterministic Mealy machine into an equivalent Moore machine via state splitting."""
    report = validate_mealy(machine)
    if not report.is_valid:
        raise ValueError("Cannot convert invalid Mealy machine: " + "; ".join(report.errors))

    fallback_out = (
        default_initial_output
        if default_initial_output in machine.output_alphabet
        else machine.output_alphabet[0]
    )

    reachable = find_reachable_states(
        machine.states,
        machine.input_alphabet,
        machine.initial_state,
        machine.transitions,
    )
    active_states = (
        [s for s in machine.states if s in reachable]
        if prune_unreachable
        else list(machine.states)
    )
    active_set = set(active_states)

    # Step 1: Collect incoming output symbols O(q) for every state q.
    incoming_sets: dict[str, set[str]] = {q: set() for q in active_states}
    incoming_sources: dict[str, list[str]] = {q: [] for q in active_states}
    for src in active_states:
        for sym in machine.input_alphabet:
            dst = machine.transitions[(src, sym)]
            out = machine.outputs[(src, sym)]
            if dst in active_set:
                incoming_sets[dst].add(out)
                incoming_sources[dst].append(f"δ({src}, {sym}) → {dst} / {out}")

    incoming_ordered: dict[str, list[str]] = {}
    for q in active_states:
        ordered = [y for y in machine.output_alphabet if y in incoming_sets[q]]
        incoming_ordered[q] = ordered

    step1_details = []
    for q in active_states:
        outs = incoming_ordered[q]
        outs_str = "{" + ", ".join(outs) + "}" if outs else "∅ (no incoming transitions)"
        step1_details.append(f"O({q}) = {outs_str}")

    steps: list[ConversionStep] = [
        ConversionStep(
            step_number=1,
            title="Analyze Incoming Transition Outputs O(q)",
            explanation=(
                "Because a Moore machine associates outputs with states rather than edges, "
                "scan all transitions to find every distinct output symbol produced when entering each state q."
            ),
            formula="O(q) = { λ(p, a) | p ∈ Q, a ∈ Σ, δ(p, a) = q }",
            details=step1_details,
        )
    ]

    # Step 2: Split states with multiple incoming outputs and assign Moore state outputs.
    pair_to_label: dict[tuple[str, str], str] = {}
    reverse_state_map: dict[str, tuple[str, str]] = {}
    state_mapping: dict[str, list[str]] = {}
    moore_states: list[str] = []
    moore_outputs: dict[str, str] = {}
    used_labels: set[str] = set()
    notes: list[str] = []
    split_details: list[str] = []

    for q in active_states:
        outs = incoming_ordered[q]
        if not outs:
            outs_to_create = [fallback_out]
            if q == machine.initial_state:
                notes.append(
                    f"Initial state '{q}' has no incoming transitions; assigned default initial output '{fallback_out}'."
                )
            else:
                notes.append(
                    f"State '{q}' has no incoming transitions; assigned default output '{fallback_out}'."
                )
        else:
            outs_to_create = outs

        created_for_q: list[str] = []
        for out in outs_to_create:
            label = _make_unique_label(f"{q}/{out}", used_labels)
            pair_to_label[(q, out)] = label
            reverse_state_map[label] = (q, out)
            moore_states.append(label)
            moore_outputs[label] = out
            created_for_q.append(label)

        state_mapping[q] = created_for_q
        if len(created_for_q) > 1:
            split_details.append(
                f"{q} splits into {', '.join(created_for_q)} (outputs: {', '.join(outs_to_create)})"
            )
        else:
            split_details.append(
                f"{q} maps to {created_for_q[0]} (output: {outs_to_create[0]})"
            )

    steps.append(
        ConversionStep(
            step_number=2,
            title="Split States & Assign State Outputs λ'",
            explanation=(
                "For each state q, create one Moore state (q, y) per distinct incoming output y ∈ O(q). "
                "If O(q) = ∅, create a single state with a default output symbol. "
                "Each new state emits its paired output y."
            ),
            formula="Q' = ⋃_{q∈Q} { (q, y) | y ∈ O(q) },   λ'((q, y)) = y",
            details=split_details,
        )
    )

    # Step 3: Select initial state q0'.
    init_candidates = state_mapping[machine.initial_state]
    if default_initial_output and (machine.initial_state, default_initial_output) in pair_to_label:
        moore_initial = pair_to_label[(machine.initial_state, default_initial_output)]
    else:
        moore_initial = init_candidates[0]

    init_reason = (
        f"Initial state '{machine.initial_state}' had no incoming transitions, so '{moore_initial}' is chosen as q₀'."
        if not incoming_ordered[machine.initial_state]
        else (
            f"Chosen '{moore_initial}' from {init_candidates} as q₀'. "
            "All split copies of q₀ have identical outgoing transitions, so equivalence holds for all non-empty inputs Σ⁺."
        )
    )
    steps.append(
        ConversionStep(
            step_number=3,
            title="Determine Initial Moore State q₀'",
            explanation=init_reason,
            formula=f"q₀' = {moore_initial}",
            details=[f"Candidates from q₀ = {machine.initial_state}: {', '.join(init_candidates)}"],
        )
    )

    # Step 4: Construct Moore transition function delta'.
    moore_transitions: dict[tuple[str, str], str] = {}
    trans_details: list[str] = []
    for moore_state in moore_states:
        orig_q, _ = reverse_state_map[moore_state]
        for sym in machine.input_alphabet:
            orig_next = machine.transitions[(orig_q, sym)]
            orig_out = machine.outputs[(orig_q, sym)]
            target_moore = pair_to_label[(orig_next, orig_out)]
            moore_transitions[(moore_state, sym)] = target_moore
            trans_details.append(
                f"δ'({moore_state}, {sym}) = {target_moore}   [from δ({orig_q}, {sym})={orig_next}, λ={orig_out}]"
            )

    steps.append(
        ConversionStep(
            step_number=4,
            title="Construct Moore Transition Function δ'",
            explanation=(
                "For every split state (q, y) and input symbol a ∈ Σ, route the transition to the "
                "Moore state corresponding to (δ(q, a), λ(q, a))."
            ),
            formula="δ'((q, y), a) = (δ(q, a), λ(q, a))",
            details=trans_details,
        )
    )

    moore_machine = MooreMachine(
        name=f"{machine.name} (Moore Equivalent)",
        description=f"Moore machine converted from Mealy machine '{machine.name}'.",
        states=moore_states,
        input_alphabet=list(machine.input_alphabet),
        output_alphabet=list(machine.output_alphabet),
        initial_state=moore_initial,
        transitions=moore_transitions,
        state_outputs=moore_outputs,
    )

    return ConversionResult(
        direction="mealy_to_moore",
        source_machine=machine,
        target_machine=moore_machine,
        steps=steps,
        state_mapping=state_mapping,
        incoming_outputs=incoming_ordered,
        reverse_state_map=reverse_state_map,
        notes=notes,
    )


def moore_to_mealy(machine: MooreMachine) -> ConversionResult:
    """Convert a deterministic Moore machine into an equivalent Mealy machine."""
    report = validate_moore(machine)
    if not report.is_valid:
        raise ValueError("Cannot convert invalid Moore machine: " + "; ".join(report.errors))

    state_mapping = {q: [q] for q in machine.states}
    steps: list[ConversionStep] = [
        ConversionStep(
            step_number=1,
            title="Preserve States, Alphabets & Initial State",
            explanation=(
                "Converting Moore to Mealy never requires state splitting because edge outputs can "
                "absorb destination state outputs directly. The state set Q, alphabets Σ and Δ, "
                "initial state q₀, and transition targets δ remain unchanged."
            ),
            formula="Q' = Q,   Σ' = Σ,   Δ' = Δ,   q₀' = q₀,   δ'(q, a) = δ(q, a)",
            details=[
                f"Q' = {{{', '.join(machine.states)}}}",
                f"q₀' = {machine.initial_state}",
            ],
        )
    ]

    mealy_transitions: dict[tuple[str, str], str] = {}
    mealy_outputs: dict[tuple[str, str], str] = {}
    mapping_details: list[str] = []

    for q in machine.states:
        for sym in machine.input_alphabet:
            dst = machine.transitions[(q, sym)]
            dst_out = machine.state_outputs[dst]
            mealy_transitions[(q, sym)] = dst
            mealy_outputs[(q, sym)] = dst_out
            mapping_details.append(
                f"δ'({q}, {sym}) = {dst},   λ'({q}, {sym}) = λ({dst}) = {dst_out}"
            )

    steps.append(
        ConversionStep(
            step_number=2,
            title="Push State Outputs Onto Incoming Transitions",
            explanation=(
                "For every state q and input symbol a, inspect the destination state p = δ(q, a) "
                "and assign its Moore state output λ(p) to the Mealy transition (q, a)."
            ),
            formula="λ'(q, a) = λ(δ(q, a))",
            details=mapping_details,
        )
    )

    init_out = machine.state_outputs[machine.initial_state]
    steps.append(
        ConversionStep(
            step_number=3,
            title="Note Initial Output Convention (ε Input)",
            explanation=(
                f"On the empty string ε, the Moore machine emits initial state output λ({machine.initial_state}) = '{init_out}', "
                "whereas a Mealy machine emits nothing (ε) before reading the first input symbol. "
                "For every non-empty string w ∈ Σ⁺, the Mealy output matches Moore's output starting at step 1."
            ),
            formula="∀w ∈ Σ⁺:  Mealy(w) = Moore(w)[1:]",
            details=[
                f"Moore output on ε: '{init_out}' | Mealy output on ε: ε",
            ],
        )
    )

    mealy_machine = MealyMachine(
        name=f"{machine.name} (Mealy Equivalent)",
        description=f"Mealy machine converted from Moore machine '{machine.name}'.",
        states=list(machine.states),
        input_alphabet=list(machine.input_alphabet),
        output_alphabet=list(machine.output_alphabet),
        initial_state=machine.initial_state,
        transitions=mealy_transitions,
        outputs=mealy_outputs,
    )

    return ConversionResult(
        direction="moore_to_mealy",
        source_machine=machine,
        target_machine=mealy_machine,
        steps=steps,
        state_mapping=state_mapping,
        notes=[
            f"Moore initial state output λ({machine.initial_state}) = '{init_out}' applies only at t=0 (ε input)."
        ],
    )


def verify_equivalence(
    mealy: MealyMachine,
    moore: MooreMachine,
    max_length: int = 4,
    max_cases: int = 200,
) -> dict[str, Any]:
    """Verify input-output equivalence between a Mealy and Moore machine over Σ⁺."""
    if mealy.input_alphabet != moore.input_alphabet:
        return {
            "all_passed": False,
            "tested_count": 0,
            "passed_count": 0,
            "counterexamples": [
                {
                    "input": "",
                    "mealy": "N/A",
                    "moore_aligned": "N/A",
                    "reason": "Input alphabets Σ differ.",
                }
            ],
            "samples": [],
        }

    alphabet = mealy.input_alphabet
    sep = "" if all(len(s) == 1 for s in alphabet) else " "

    test_strings: list[str] = []
    for length in range(1, max_length + 1):
        for combo in product(alphabet, repeat=length):
            test_strings.append(sep.join(combo))
            if len(test_strings) >= max_cases:
                break
        if len(test_strings) >= max_cases:
            break

    passed = 0
    counterexamples: list[dict[str, str]] = []
    samples: list[dict[str, str]] = []

    for test_str in test_strings:
        res_mealy = simulate_mealy(mealy, test_str)
        res_moore = simulate_moore(moore, test_str)
        match = (
            res_mealy.valid
            and res_moore.valid
            and res_mealy.aligned_output_sequence == res_moore.aligned_output_sequence
        )
        if match:
            passed += 1
        elif len(counterexamples) < 5:
            counterexamples.append(
                {
                    "input": test_str,
                    "mealy": res_mealy.output_string,
                    "moore_full": res_moore.output_string,
                    "moore_aligned": res_moore.aligned_output_string,
                }
            )

        if len(samples) < 8:
            samples.append(
                {
                    "input": test_str,
                    "mealy_output": res_mealy.output_string,
                    "moore_full": res_moore.output_string,
                    "moore_aligned": res_moore.aligned_output_string,
                    "match": "Equivalent" if match else "Mismatch",
                }
            )

    return {
        "all_passed": passed == len(test_strings) and len(test_strings) > 0,
        "tested_count": len(test_strings),
        "passed_count": passed,
        "counterexamples": counterexamples,
        "samples": samples,
    }
