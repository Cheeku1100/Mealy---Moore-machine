"""Tests for DataFrame builders, exporters, JSON import, and DOT generation."""

from core.converter import mealy_to_moore, moore_to_mealy, verify_equivalence
from core.exporters import (
    export_conversion_markdown,
    export_machine_csv,
    export_machine_json,
    import_machine_json,
    mealy_to_dataframe,
    moore_to_dataframe,
)
from core.models import MealyMachine, MooreMachine
from core.presets import get_mealy_presets, get_moore_presets
from ui.visualizer import mealy_to_dot, moore_to_dot


def test_csv_and_json_roundtrip_mealy_and_moore():
    mealy = get_mealy_presets()["101 Overlapping Sequence Detector"]
    csv_m = export_machine_csv(mealy)
    assert "State" in csv_m
    assert "δ(q, 0)" in csv_m

    json_m = export_machine_json(mealy)
    restored_m = import_machine_json(json_m, expected_type="Mealy")
    assert isinstance(restored_m, MealyMachine)
    assert restored_m == mealy

    moore = get_moore_presets()["Binary Mod-3 Remainder"]
    csv_mo = export_machine_csv(moore)
    assert "Output λ(q)" in csv_mo

    json_mo = export_machine_json(moore)
    restored_mo = import_machine_json(json_mo, expected_type="Moore")
    assert isinstance(restored_mo, MooreMachine)
    assert restored_mo == moore


def test_markdown_conversion_report():
    mealy = get_mealy_presets()["2's Complement (LSB-First)"]
    conv = mealy_to_moore(mealy)
    verif = verify_equivalence(mealy, conv.target_machine, max_length=3)
    md = export_conversion_markdown(conv, verification=verif)
    assert "# Mealy → Moore Conversion Report" in md
    assert "Step-by-Step Conversion Derivation" in md
    assert "EQUIVALENT" in md

    moore = get_moore_presets()["Odd-Parity Bit Detector"]
    conv2 = moore_to_mealy(moore)
    md2 = export_conversion_markdown(conv2)
    assert "# Moore → Mealy Conversion Report" in md2


def test_dot_generation_with_highlights():
    mealy = get_mealy_presets()["101 Overlapping Sequence Detector"]
    dot_m = mealy_to_dot(mealy, active_state="q1", active_edge=("q0", "q1", "1"))
    assert "digraph" in dot_m
    assert "__start__" in dot_m
    assert "0 / 0" in dot_m

    moore = mealy_to_moore(mealy).target_machine
    dot_mo = moore_to_dot(moore, active_state=moore.initial_state)
    assert "digraph" in dot_mo
    assert "__start__" in dot_mo


def test_dataframes_non_empty():
    mealy = get_mealy_presets()["101 Overlapping Sequence Detector"]
    moore = get_moore_presets()["Binary Mod-3 Remainder"]
    assert len(mealy_to_dataframe(mealy)) == len(mealy.states)
    assert len(moore_to_dataframe(moore)) == len(moore.states)
