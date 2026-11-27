"""Validation and parsing utilities for Mealy and Moore state machines."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from core.models import MealyMachine, MooreMachine


@dataclass
class ValidationReport:
    """Result of validating a Mealy or Moore machine definition."""

    is_valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def parse_csv_tokens(raw: str) -> list[str]:
    """Parse a comma-separated string into unique, non-empty stripped tokens preserving order."""
    seen: set[str] = set()
    tokens: list[str] = []
    for part in raw.split(","):
        cleaned = part.strip()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            tokens.append(cleaned)
    return tokens


def find_reachable_states(
    states: list[str],
    input_alphabet: list[str],
    initial_state: str,
    transitions: dict[tuple[str, str], str],
) -> set[str]:
    """Return the set of states reachable from `initial_state` via BFS."""
    if initial_state not in states:
        return set()

    visited: set[str] = {initial_state}
    queue: deque[str] = deque([initial_state])
    state_set = set(states)

    while queue:
        current = queue.popleft()
        for symbol in input_alphabet:
            nxt = transitions.get((current, symbol))
            if nxt and nxt in state_set and nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)
    return visited


def _validate_common_structure(
    states: list[str],
    input_alphabet: list[str],
    output_alphabet: list[str],
    initial_state: str,
    transitions: dict[tuple[str, str], str],
) -> tuple[list[str], list[str]]:
    """Validate shared 6-tuple fields and transition completeness."""
    errors: list[str] = []
    warnings: list[str] = []

    if not states:
        errors.append("State set Q cannot be empty.")
    elif len(set(states)) != len(states):
        errors.append("State names in Q must be unique.")

    if not input_alphabet:
        errors.append("Input alphabet Σ cannot be empty.")
    elif len(set(input_alphabet)) != len(input_alphabet):
        errors.append("Input alphabet Σ symbols must be unique.")

    if not output_alphabet:
        errors.append("Output alphabet Δ cannot be empty.")
    elif len(set(output_alphabet)) != len(output_alphabet):
        errors.append("Output alphabet Δ symbols must be unique.")

    state_set = set(states)
    if states and initial_state not in state_set:
        errors.append(f"Initial state '{initial_state}' must belong to Q.")

    for state in states:
        for symbol in input_alphabet:
            target = transitions.get((state, symbol))
            if target is None or target == "":
                errors.append(f"Missing transition δ({state}, {symbol}).")
            elif target not in state_set:
                errors.append(
                    f"Transition δ({state}, {symbol}) = '{target}' points to an undefined state."
                )

    if not errors and states and input_alphabet:
        reachable = find_reachable_states(states, input_alphabet, initial_state, transitions)
        unreachable = [s for s in states if s not in reachable]
        if unreachable:
            warnings.append(
                "Unreachable state(s) from initial state "
                f"'{initial_state}': {', '.join(unreachable)}."
            )

    return errors, warnings


def validate_mealy(machine: MealyMachine) -> ValidationReport:
    """Validate completeness and consistency of a MealyMachine."""
    errors, warnings = _validate_common_structure(
        machine.states,
        machine.input_alphabet,
        machine.output_alphabet,
        machine.initial_state,
        machine.transitions,
    )

    output_set = set(machine.output_alphabet)
    for state in machine.states:
        for symbol in machine.input_alphabet:
            out = machine.outputs.get((state, symbol))
            if out is None or out == "":
                errors.append(f"Missing output λ({state}, {symbol}).")
            elif out not in output_set:
                errors.append(
                    f"Output λ({state}, {symbol}) = '{out}' is not in output alphabet Δ."
                )

    return ValidationReport(is_valid=len(errors) == 0, errors=errors, warnings=warnings)


def validate_moore(machine: MooreMachine) -> ValidationReport:
    """Validate completeness and consistency of a MooreMachine."""
    errors, warnings = _validate_common_structure(
        machine.states,
        machine.input_alphabet,
        machine.output_alphabet,
        machine.initial_state,
        machine.transitions,
    )

    output_set = set(machine.output_alphabet)
    for state in machine.states:
        out = machine.state_outputs.get(state)
        if out is None or out == "":
            errors.append(f"Missing state output λ({state}).")
        elif out not in output_set:
            errors.append(
                f"State output λ({state}) = '{out}' is not in output alphabet Δ."
            )

    return ValidationReport(is_valid=len(errors) == 0, errors=errors, warnings=warnings)
