"""Tests for Mealy <-> Moore conversion algorithms and equivalence verification."""

import pytest

from core.converter import mealy_to_moore, moore_to_mealy, verify_equivalence
from core.models import MealyMachine, MooreMachine
from core.presets import get_mealy_presets, get_moore_presets
from core.validation import validate_mealy, validate_moore


def test_all_mealy_presets_convert_and_preserve_equivalence():
    for name, mealy in get_mealy_presets().items():
        res = mealy_to_moore(mealy)
        moore = res.target_machine
        assert isinstance(moore, MooreMachine)
        assert validate_moore(moore).is_valid
        verif = verify_equivalence(mealy, moore, max_length=5)
        assert verif["all_passed"], f"Equivalence failed for {name}: {verif['counterexamples']}"


def test_all_moore_presets_convert_and_preserve_equivalence():
    for name, moore in get_moore_presets().items():
        res = moore_to_mealy(moore)
        mealy = res.target_machine
        assert isinstance(mealy, MealyMachine)
        assert validate_mealy(mealy).is_valid
        verif = verify_equivalence(mealy, moore, max_length=5)
        assert verif["all_passed"], f"Equivalence failed for {name}: {verif['counterexamples']}"


def test_101_detector_splits_q1_correctly():
    mealy = get_mealy_presets()["101 Overlapping Sequence Detector"]
    res = mealy_to_moore(mealy)
    assert res.incoming_outputs["q1"] == ["0", "1"]
    assert len(res.state_mapping["q1"]) == 2
    assert len(res.target_machine.states) == 4


def test_roundtrip_mealy_to_moore_to_mealy():
    for name, orig_mealy in get_mealy_presets().items():
        moore = mealy_to_moore(orig_mealy).target_machine
        assert isinstance(moore, MooreMachine)
        roundtrip_mealy = moore_to_mealy(moore).target_machine
        assert isinstance(roundtrip_mealy, MealyMachine)
        verif = verify_equivalence(roundtrip_mealy, moore, max_length=5)
        assert verif["all_passed"], f"Roundtrip failed for {name}"


def test_q0_without_incoming_transitions():
    # q0 transitions out to q1 and never returns to q0
    mealy = MealyMachine(
        name="NoIncomingQ0",
        states=["q0", "q1"],
        input_alphabet=["0", "1"],
        output_alphabet=["a", "b"],
        initial_state="q0",
        transitions={
            ("q0", "0"): "q1",
            ("q0", "1"): "q1",
            ("q1", "0"): "q1",
            ("q1", "1"): "q1",
        },
        outputs={
            ("q0", "0"): "a",
            ("q0", "1"): "b",
            ("q1", "0"): "b",
            ("q1", "1"): "a",
        },
    )
    res = mealy_to_moore(mealy, default_initial_output="b")
    moore = res.target_machine
    assert isinstance(moore, MooreMachine)
    assert moore.state_outputs[moore.initial_state] == "b"
    assert res.incoming_outputs["q0"] == []
    verif = verify_equivalence(mealy, moore, max_length=4)
    assert verif["all_passed"]


def test_q0_with_multiple_incoming_outputs_splits_q0():
    mealy = MealyMachine(
        name="SplitQ0",
        states=["q0"],
        input_alphabet=["0", "1"],
        output_alphabet=["x", "y"],
        initial_state="q0",
        transitions={("q0", "0"): "q0", ("q0", "1"): "q0"},
        outputs={("q0", "0"): "x", ("q0", "1"): "y"},
    )
    res = mealy_to_moore(mealy)
    moore = res.target_machine
    assert isinstance(moore, MooreMachine)
    assert len(moore.states) == 2
    verif = verify_equivalence(mealy, moore, max_length=4)
    assert verif["all_passed"]


def test_prune_unreachable_states_option():
    mealy = MealyMachine(
        name="WithDeadState",
        states=["q0", "dead"],
        input_alphabet=["0"],
        output_alphabet=["0", "1"],
        initial_state="q0",
        transitions={("q0", "0"): "q0", ("dead", "0"): "dead"},
        outputs={("q0", "0"): "0", ("dead", "0"): "1"},
    )
    res_pruned = mealy_to_moore(mealy, prune_unreachable=True)
    assert len(res_pruned.target_machine.states) == 1
    res_kept = mealy_to_moore(mealy, prune_unreachable=False)
    assert len(res_kept.target_machine.states) == 2


def test_invalid_machine_raises_value_error():
    bad_mealy = MealyMachine(
        name="Bad",
        states=["q0"],
        input_alphabet=["0"],
        output_alphabet=["0"],
        initial_state="q0",
    )
    with pytest.raises(ValueError):
        mealy_to_moore(bad_mealy)
