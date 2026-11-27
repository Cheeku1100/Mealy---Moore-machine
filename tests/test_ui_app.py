"""End-to-end UI smoke and interaction tests using Streamlit AppTest."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

from ui.state import NAV_PAGES

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


def test_app_boots_on_home_without_exceptions():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()
    assert not at.exception, f"Home page raised exception: {at.exception}"


def test_all_seven_navigation_pages_render_cleanly():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()
    for page in NAV_PAGES:
        at.sidebar.radio[0].set_value(page).run()
        assert not at.exception, f"Page '{page}' raised exception: {at.exception}"


def test_mealy_to_moore_conversion_and_simulator_navigation():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    # Click Home -> Convert Mealy -> Moore button
    at.button(key="home_m2mo").click().run()
    assert not at.exception
    assert at.session_state["nav_page"] == "Mealy → Moore Conversion"
    assert at.session_state["last_mealy_to_moore"] is not None

    # Navigate to String Simulator from conversion page
    at.button(key="m2mo_to_sim").click().run()
    assert not at.exception
    assert at.session_state["nav_page"] == "String Simulator"

    # Step forward and backward in simulator
    at.button(key="sim_next").click().run()
    assert not at.exception
    assert at.session_state["sim_step_idx"] == 1

    at.button(key="sim_prev").click().run()
    assert not at.exception
    assert at.session_state["sim_step_idx"] == 0


def test_moore_to_mealy_conversion_workflow():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()
    at.button(key="home_mo2m").click().run()
    assert not at.exception
    assert at.session_state["nav_page"] == "Moore → Mealy Conversion"
    assert at.session_state["last_moore_to_mealy"] is not None

    # Set converted Mealy as active Mealy machine
    at.button(key="mo2m_save_active").click().run()
    assert not at.exception
    assert "Mealy Equivalent" in at.session_state["mealy_machine"].name


def test_mealy_and_moore_builders_preset_loading_and_blank_reset():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    # Mealy Builder
    at.sidebar.radio[0].set_value("Mealy Machine Builder").run()
    assert not at.exception
    at.button(key="mealy_new_blank").click().run()
    assert not at.exception
    assert at.session_state["mealy_machine"].name == "Custom Mealy Machine"

    # Moore Builder
    at.sidebar.radio[0].set_value("Moore Machine Builder").run()
    assert not at.exception
    at.button(key="moore_new_blank").click().run()
    assert not at.exception
    assert at.session_state["moore_machine"].name == "Custom Moore Machine"


def test_string_simulator_batch_suite_and_random_clear():
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()
    at.sidebar.radio[0].set_value("String Simulator").run()
    assert not at.exception

    at.button(key="sim_run_batch").click().run()
    assert not at.exception

    at.button(key="sim_clear_btn").click().run()
    assert not at.exception
    assert at.session_state["sim_input"] == ""

    at.button(key="sim_rand_btn").click().run()
    assert not at.exception
    assert len(at.session_state["sim_input"]) > 0
