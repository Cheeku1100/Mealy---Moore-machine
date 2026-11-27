"""Tests for string tokenization and Mealy/Moore simulation traces."""

from core.presets import get_mealy_presets, get_moore_presets
from core.simulator import simulate_mealy, simulate_moore, tokenize_input


def test_tokenize_single_and_multi_char_inputs():
    assert tokenize_input("1010", ["0", "1"]) == (["1", "0", "1", "0"], None)
    assert tokenize_input("", ["0", "1"]) == ([], None)
    assert tokenize_input("ε", ["0", "1"]) == ([], None)
    assert tokenize_input("tick ped tick", ["tick", "ped"]) == (["tick", "ped", "tick"], None)
    assert tokenize_input("tick,ped", ["tick", "ped"]) == (["tick", "ped"], None)
    tokens, err = tokenize_input("102", ["0", "1"])
    assert tokens == []
    assert err is not None


def test_mealy_101_detector_trace():
    mealy = get_mealy_presets()["101 Overlapping Sequence Detector"]
    res = simulate_mealy(mealy, "10101")
    assert res.valid
    assert res.output_string == "00101"
    assert len(res.steps) == 5
    assert res.final_state == "q1"


def test_moore_mod3_remainder_trace():
    mod3 = get_moore_presets()["Binary Mod-3 Remainder"]
    # 101 in binary is 5; 5 % 3 = 2
    res = simulate_moore(mod3, "101")
    assert res.valid
    assert res.output_string == "0122"  # t=0:0, 1->1, 10->2, 101->2
    assert res.aligned_output_string == "122"
    assert res.final_state == "r2"


def test_moore_empty_string_emits_initial_output():
    mod3 = get_moore_presets()["Binary Mod-3 Remainder"]
    res = simulate_moore(mod3, "")
    assert res.valid
    assert res.output_string == "0"
    assert res.aligned_output_string == "ε"


def test_traffic_symbolic_simulation():
    traffic = get_moore_presets()["Traffic Signal Controller"]
    res = simulate_moore(traffic, "tick tick ped")
    assert res.valid
    assert res.output_sequence == ["STOP", "GO", "SLOW", "STOP"]
    assert res.aligned_output_sequence == ["GO", "SLOW", "STOP"]
