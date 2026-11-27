"""Step-by-step execution simulator for Mealy and Moore finite state machines."""

from __future__ import annotations

import re

from core.models import MealyMachine, MooreMachine, SimulationResult, SimulationStep
from core.validation import validate_mealy, validate_moore


def tokenize_input(raw_input: str, alphabet: list[str]) -> tuple[list[str], str | None]:
    """Tokenize an input string against `alphabet`, returning `(tokens, error_message)`."""
    stripped = raw_input.strip()
    if stripped == "" or stripped in {"ε", "eps", "lambda"}:
        return [], None

    alphabet_set = set(alphabet)

    # Support explicit whitespace/comma-separated input when delimiters are used.
    if re.search(r"[\s,]+", stripped):
        tokens = [tok for tok in re.split(r"[\s,]+", stripped) if tok]
        invalid = [tok for tok in tokens if tok not in alphabet_set]
        if invalid:
            return [], (
                f"Invalid input symbol(s): {', '.join(invalid)}. "
                f"Expected symbols from Σ = {{{', '.join(alphabet)}}}."
            )
        return tokens, None

    # Greedy longest-match supports both single-char and multi-char symbols.
    sorted_symbols = sorted(alphabet, key=len, reverse=True)
    tokens: list[str] = []
    idx = 0
    while idx < len(stripped):
        matched: str | None = None
        for sym in sorted_symbols:
            if sym and stripped.startswith(sym, idx):
                matched = sym
                break
        if matched is None:
            return [], (
                f"Unexpected symbol starting at '{stripped[idx:]}' (index {idx}). "
                f"Expected symbols from Σ = {{{', '.join(alphabet)}}}."
            )
        tokens.append(matched)
        idx += len(matched)

    return tokens, None


def _format_output_sequence(outputs: list[str]) -> str:
    """Format output tokens cleanly (compact if single-char, space-separated otherwise)."""
    if not outputs:
        return "ε"
    if all(len(tok) == 1 for tok in outputs):
        return "".join(outputs)
    return " ".join(outputs)


def simulate_mealy(machine: MealyMachine, raw_input: str) -> SimulationResult:
    """Execute a Mealy machine on `raw_input` and capture full transition & output trace."""
    report = validate_mealy(machine)
    if not report.is_valid:
        return SimulationResult(
            machine_type="Mealy",
            input_string=raw_input,
            tokens=[],
            initial_state=machine.initial_state,
            final_state=machine.initial_state,
            valid=False,
            error="Invalid Mealy machine: " + "; ".join(report.errors[:3]),
        )

    tokens, tok_error = tokenize_input(raw_input, machine.input_alphabet)
    if tok_error:
        return SimulationResult(
            machine_type="Mealy",
            input_string=raw_input,
            tokens=[],
            initial_state=machine.initial_state,
            final_state=machine.initial_state,
            valid=False,
            error=tok_error,
        )

    current = machine.initial_state
    steps: list[SimulationStep] = []
    outputs: list[str] = []

    for idx, symbol in enumerate(tokens, start=1):
        nxt = machine.transitions[(current, symbol)]
        out = machine.outputs[(current, symbol)]
        steps.append(
            SimulationStep(
                step_index=idx,
                input_symbol=symbol,
                from_state=current,
                to_state=nxt,
                output_symbol=out,
            )
        )
        outputs.append(out)
        current = nxt

    formatted = _format_output_sequence(outputs)
    return SimulationResult(
        machine_type="Mealy",
        input_string=raw_input,
        tokens=tokens,
        initial_state=machine.initial_state,
        final_state=current,
        steps=steps,
        output_sequence=outputs,
        output_string=formatted,
        aligned_output_sequence=list(outputs),
        aligned_output_string=formatted,
        valid=True,
    )


def simulate_moore(machine: MooreMachine, raw_input: str) -> SimulationResult:
    """Execute a Moore machine on `raw_input`, including initial state output at step 0."""
    report = validate_moore(machine)
    if not report.is_valid:
        return SimulationResult(
            machine_type="Moore",
            input_string=raw_input,
            tokens=[],
            initial_state=machine.initial_state,
            final_state=machine.initial_state,
            valid=False,
            error="Invalid Moore machine: " + "; ".join(report.errors[:3]),
        )

    tokens, tok_error = tokenize_input(raw_input, machine.input_alphabet)
    if tok_error:
        return SimulationResult(
            machine_type="Moore",
            input_string=raw_input,
            tokens=[],
            initial_state=machine.initial_state,
            final_state=machine.initial_state,
            valid=False,
            error=tok_error,
        )

    current = machine.initial_state
    init_out = machine.state_outputs[current]
    steps: list[SimulationStep] = [
        SimulationStep(
            step_index=0,
            input_symbol=None,
            from_state=current,
            to_state=current,
            output_symbol=init_out,
        )
    ]
    outputs: list[str] = [init_out]

    for idx, symbol in enumerate(tokens, start=1):
        nxt = machine.transitions[(current, symbol)]
        out = machine.state_outputs[nxt]
        steps.append(
            SimulationStep(
                step_index=idx,
                input_symbol=symbol,
                from_state=current,
                to_state=nxt,
                output_symbol=out,
            )
        )
        outputs.append(out)
        current = nxt

    aligned = outputs[1:]
    return SimulationResult(
        machine_type="Moore",
        input_string=raw_input,
        tokens=tokens,
        initial_state=machine.initial_state,
        final_state=current,
        steps=steps,
        output_sequence=outputs,
        output_string=_format_output_sequence(outputs),
        aligned_output_sequence=aligned,
        aligned_output_string=_format_output_sequence(aligned),
        valid=True,
    )
