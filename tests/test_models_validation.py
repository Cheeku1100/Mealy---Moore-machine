"""Tests for machine models, serialization, and validation."""

from core.models import MealyMachine, MooreMachine
from core.presets import get_mealy_presets, get_moore_presets
from core.validation import parse_csv_tokens, validate_mealy, validate_moore


def test_parse_csv_tokens_dedup_and_trim():
    assert parse_csv_tokens(" q0 , q1, q0 , q2 , ") == ["q0", "q1", "q2"]
    assert parse_csv_tokens("") == []


def test_all_presets_are_valid():
    for name, mealy in get_mealy_presets().items():
        rep = validate_mealy(mealy)
        assert rep.is_valid, f"Mealy preset {name} invalid: {rep.errors}"
    for name, moore in get_moore_presets().items():
        rep = validate_moore(moore)
        assert rep.is_valid, f"Moore preset {name} invalid: {rep.errors}"


def test_mealy_roundtrip_dict():
    orig = next(iter(get_mealy_presets().values()))
    restored = MealyMachine.from_dict(orig.to_dict())
    assert restored == orig


def test_moore_roundtrip_dict():
    orig = next(iter(get_moore_presets().values()))
    restored = MooreMachine.from_dict(orig.to_dict())
    assert restored == orig


def test_validation_catches_missing_transition_and_unreachable():
    m = MealyMachine(
        name="Incomplete",
        states=["q0", "q1", "q2"],
        input_alphabet=["0", "1"],
        output_alphabet=["0", "1"],
        initial_state="q0",
        transitions={
            ("q0", "0"): "q0",
            ("q0", "1"): "q1",
            ("q1", "0"): "q0",
            ("q1", "1"): "q1",
            ("q2", "0"): "q2",
            # missing (q2, 1)
        },
        outputs={
            ("q0", "0"): "0",
            ("q0", "1"): "0",
            ("q1", "0"): "0",
            ("q1", "1"): "1",
            ("q2", "0"): "0",
            ("q2", "1"): "1",
        },
    )
    rep = validate_mealy(m)
    assert not rep.is_valid
    assert any("δ(q2, 1)" in err for err in rep.errors)

    # Now add missing transition -> valid with unreachable warning for q2
    m.transitions[("q2", "1")] = "q2"
    rep2 = validate_mealy(m)
    assert rep2.is_valid
    assert any("q2" in w for w in rep2.warnings)


def test_moore_validation_catches_bad_output():
    m = MooreMachine(
        name="BadMoore",
        states=["A"],
        input_alphabet=["0"],
        output_alphabet=["0", "1"],
        initial_state="A",
        transitions={("A", "0"): "A"},
        state_outputs={"A": "9"},
    )
    rep = validate_moore(m)
    assert not rep.is_valid
    assert any("λ(A)" in err for err in rep.errors)
