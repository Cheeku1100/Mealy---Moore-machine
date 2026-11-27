"""Data models for Mealy and Moore machines, conversions, and simulations."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


def _encode_pair_map(mapping: dict[tuple[str, str], str]) -> dict[str, dict[str, str]]:
    """Convert `(state, symbol) -> value` mapping into nested JSON-friendly dicts."""
    encoded: dict[str, dict[str, str]] = {}
    for (state, symbol), value in mapping.items():
        encoded.setdefault(state, {})[symbol] = value
    return encoded


def _decode_pair_map(raw: dict[str, dict[str, Any]]) -> dict[tuple[str, str], str]:
    """Convert nested `{state: {symbol: value}}` dict back into `(state, symbol) -> value`."""
    decoded: dict[tuple[str, str], str] = {}
    for state, inner in raw.items():
        if not isinstance(inner, dict):
            continue
        for symbol, value in inner.items():
            decoded[(str(state), str(symbol))] = str(value)
    return decoded


@dataclass
class MealyMachine:
    """Formal 6-tuple representation of a deterministic Mealy machine: (Q, Sigma, Delta, delta, lambda, q0)."""

    name: str
    states: list[str]
    input_alphabet: list[str]
    output_alphabet: list[str]
    initial_state: str
    transitions: dict[tuple[str, str], str] = field(default_factory=dict)
    outputs: dict[tuple[str, str], str] = field(default_factory=dict)
    description: str = ""

    def next_state(self, state: str, symbol: str) -> str | None:
        """Return delta(state, symbol) or None if undefined."""
        return self.transitions.get((state, symbol))

    def output_for(self, state: str, symbol: str) -> str | None:
        """Return lambda(state, symbol) or None if undefined."""
        return self.outputs.get((state, symbol))

    def to_dict(self) -> dict[str, Any]:
        """Serialize machine to a JSON-compatible dictionary."""
        return {
            "type": "Mealy",
            "name": self.name,
            "description": self.description,
            "states": list(self.states),
            "input_alphabet": list(self.input_alphabet),
            "output_alphabet": list(self.output_alphabet),
            "initial_state": self.initial_state,
            "transitions": _encode_pair_map(self.transitions),
            "outputs": _encode_pair_map(self.outputs),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> MealyMachine:
        """Deserialize a MealyMachine from a dictionary."""
        return cls(
            name=str(data.get("name", "Imported Mealy Machine")),
            description=str(data.get("description", "")),
            states=[str(s) for s in data.get("states", [])],
            input_alphabet=[str(a) for a in data.get("input_alphabet", [])],
            output_alphabet=[str(y) for y in data.get("output_alphabet", [])],
            initial_state=str(data.get("initial_state", "")),
            transitions=_decode_pair_map(data.get("transitions", {})),
            outputs=_decode_pair_map(data.get("outputs", {})),
        )


@dataclass
class MooreMachine:
    """Formal 6-tuple representation of a deterministic Moore machine: (Q, Sigma, Delta, delta, lambda, q0)."""

    name: str
    states: list[str]
    input_alphabet: list[str]
    output_alphabet: list[str]
    initial_state: str
    transitions: dict[tuple[str, str], str] = field(default_factory=dict)
    state_outputs: dict[str, str] = field(default_factory=dict)
    description: str = ""

    def next_state(self, state: str, symbol: str) -> str | None:
        """Return delta(state, symbol) or None if undefined."""
        return self.transitions.get((state, symbol))

    def output_for(self, state: str) -> str | None:
        """Return lambda(state) or None if undefined."""
        return self.state_outputs.get(state)

    def to_dict(self) -> dict[str, Any]:
        """Serialize machine to a JSON-compatible dictionary."""
        return {
            "type": "Moore",
            "name": self.name,
            "description": self.description,
            "states": list(self.states),
            "input_alphabet": list(self.input_alphabet),
            "output_alphabet": list(self.output_alphabet),
            "initial_state": self.initial_state,
            "transitions": _encode_pair_map(self.transitions),
            "state_outputs": {str(k): str(v) for k, v in self.state_outputs.items()},
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> MooreMachine:
        """Deserialize a MooreMachine from a dictionary."""
        raw_outputs = data.get("state_outputs", {})
        return cls(
            name=str(data.get("name", "Imported Moore Machine")),
            description=str(data.get("description", "")),
            states=[str(s) for s in data.get("states", [])],
            input_alphabet=[str(a) for a in data.get("input_alphabet", [])],
            output_alphabet=[str(y) for y in data.get("output_alphabet", [])],
            initial_state=str(data.get("initial_state", "")),
            transitions=_decode_pair_map(data.get("transitions", {})),
            state_outputs={str(k): str(v) for k, v in raw_outputs.items()},
        )


@dataclass
class ConversionStep:
    """Represents one pedagogical step in a Mealy <-> Moore conversion."""

    step_number: int
    title: str
    explanation: str
    formula: str = ""
    details: list[str] = field(default_factory=list)


@dataclass
class ConversionResult:
    """Complete output of a Mealy -> Moore or Moore -> Mealy conversion."""

    direction: str  # "mealy_to_moore" or "moore_to_mealy"
    source_machine: MealyMachine | MooreMachine
    target_machine: MooreMachine | MealyMachine
    steps: list[ConversionStep] = field(default_factory=list)
    state_mapping: dict[str, list[str]] = field(default_factory=dict)
    incoming_outputs: dict[str, list[str]] = field(default_factory=dict)
    reverse_state_map: dict[str, tuple[str, str]] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)


@dataclass
class SimulationStep:
    """A single step in executing a finite state machine on an input string."""

    step_index: int
    input_symbol: str | None
    from_state: str
    to_state: str
    output_symbol: str


@dataclass
class SimulationResult:
    """Full execution trace of a Mealy or Moore machine on an input sequence."""

    machine_type: str  # "Mealy" or "Moore"
    input_string: str
    tokens: list[str]
    initial_state: str
    final_state: str
    steps: list[SimulationStep] = field(default_factory=list)
    output_sequence: list[str] = field(default_factory=list)
    output_string: str = ""
    aligned_output_sequence: list[str] = field(default_factory=list)
    aligned_output_string: str = ""
    valid: bool = True
    error: str | None = None
