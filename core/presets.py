"""Academic preset examples for Mealy and Moore finite state machines."""

from __future__ import annotations

from core.models import MealyMachine, MooreMachine


def get_mealy_presets() -> dict[str, MealyMachine]:
    """Return a curated collection of classic Mealy machine examples."""
    seq_101 = MealyMachine(
        name="101 Overlapping Sequence Detector",
        description="Outputs 1 whenever the input stream ends with the pattern '101' (overlapping).",
        states=["q0", "q1", "q2"],
        input_alphabet=["0", "1"],
        output_alphabet=["0", "1"],
        initial_state="q0",
        transitions={
            ("q0", "0"): "q0",
            ("q0", "1"): "q1",
            ("q1", "0"): "q2",
            ("q1", "1"): "q1",
            ("q2", "0"): "q0",
            ("q2", "1"): "q1",
        },
        outputs={
            ("q0", "0"): "0",
            ("q0", "1"): "0",
            ("q1", "0"): "0",
            ("q1", "1"): "0",
            ("q2", "0"): "0",
            ("q2", "1"): "1",
        },
    )

    twos_comp = MealyMachine(
        name="2's Complement (LSB-First)",
        description="Computes binary 2's complement from LSB to MSB: preserves up to first 1, then flips.",
        states=["q0", "q1"],
        input_alphabet=["0", "1"],
        output_alphabet=["0", "1"],
        initial_state="q0",
        transitions={
            ("q0", "0"): "q0",
            ("q0", "1"): "q1",
            ("q1", "0"): "q1",
            ("q1", "1"): "q1",
        },
        outputs={
            ("q0", "0"): "0",
            ("q0", "1"): "1",
            ("q1", "0"): "1",
            ("q1", "1"): "0",
        },
    )

    rising_edge = MealyMachine(
        name="0→1 Rising Edge Detector",
        description="Emits 1 on a 0-to-1 input transition and 0 otherwise.",
        states=["S0", "S1"],
        input_alphabet=["0", "1"],
        output_alphabet=["0", "1"],
        initial_state="S0",
        transitions={
            ("S0", "0"): "S0",
            ("S0", "1"): "S1",
            ("S1", "0"): "S0",
            ("S1", "1"): "S1",
        },
        outputs={
            ("S0", "0"): "0",
            ("S0", "1"): "1",
            ("S1", "0"): "0",
            ("S1", "1"): "0",
        },
    )

    ones_comp = MealyMachine(
        name="1's Complement Bit Inverter",
        description="Single-state Mealy machine that inverts every binary input bit.",
        states=["q0"],
        input_alphabet=["0", "1"],
        output_alphabet=["0", "1"],
        initial_state="q0",
        transitions={
            ("q0", "0"): "q0",
            ("q0", "1"): "q0",
        },
        outputs={
            ("q0", "0"): "1",
            ("q0", "1"): "0",
        },
    )

    return {
        seq_101.name: seq_101,
        twos_comp.name: twos_comp,
        rising_edge.name: rising_edge,
        ones_comp.name: ones_comp,
    }


def get_moore_presets() -> dict[str, MooreMachine]:
    """Return a curated collection of classic Moore machine examples."""
    mod3 = MooreMachine(
        name="Binary Mod-3 Remainder",
        description="Outputs the remainder modulo 3 of a binary integer read MSB-first.",
        states=["r0", "r1", "r2"],
        input_alphabet=["0", "1"],
        output_alphabet=["0", "1", "2"],
        initial_state="r0",
        transitions={
            ("r0", "0"): "r0",
            ("r0", "1"): "r1",
            ("r1", "0"): "r2",
            ("r1", "1"): "r0",
            ("r2", "0"): "r1",
            ("r2", "1"): "r2",
        },
        state_outputs={
            "r0": "0",
            "r1": "1",
            "r2": "2",
        },
    )

    parity = MooreMachine(
        name="Odd-Parity Bit Detector",
        description="Outputs 1 when an odd number of 1s has been read, and 0 when even.",
        states=["Even", "Odd"],
        input_alphabet=["0", "1"],
        output_alphabet=["0", "1"],
        initial_state="Even",
        transitions={
            ("Even", "0"): "Even",
            ("Even", "1"): "Odd",
            ("Odd", "0"): "Odd",
            ("Odd", "1"): "Even",
        },
        state_outputs={
            "Even": "0",
            "Odd": "1",
        },
    )

    ending_11 = MooreMachine(
        name="Ends-With-'11' Detector",
        description="Outputs 1 whenever the two most recent bits are '11'.",
        states=["A", "B", "C"],
        input_alphabet=["0", "1"],
        output_alphabet=["0", "1"],
        initial_state="A",
        transitions={
            ("A", "0"): "A",
            ("A", "1"): "B",
            ("B", "0"): "A",
            ("B", "1"): "C",
            ("C", "0"): "A",
            ("C", "1"): "C",
        },
        state_outputs={
            "A": "0",
            "B": "0",
            "C": "1",
        },
    )

    traffic = MooreMachine(
        name="Traffic Signal Controller",
        description="Symbolic-alphabet Moore machine modeling RED → GRN → YEL signal phases.",
        states=["RED", "GRN", "YEL"],
        input_alphabet=["tick", "ped"],
        output_alphabet=["STOP", "GO", "SLOW"],
        initial_state="RED",
        transitions={
            ("RED", "tick"): "GRN",
            ("RED", "ped"): "RED",
            ("GRN", "tick"): "YEL",
            ("GRN", "ped"): "YEL",
            ("YEL", "tick"): "RED",
            ("YEL", "ped"): "RED",
        },
        state_outputs={
            "RED": "STOP",
            "GRN": "GO",
            "YEL": "SLOW",
        },
    )

    return {
        mod3.name: mod3,
        parity.name: parity,
        ending_11.name: ending_11,
        traffic.name: traffic,
    }
