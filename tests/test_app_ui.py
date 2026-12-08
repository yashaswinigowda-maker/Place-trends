"""End-to-end Streamlit AppTest suite for PlaceTrends UI, navigation, filters, and dark mode."""

import time
from pathlib import Path
from streamlit.testing.v1 import AppTest


def test_placetrends_app():
    t0 = time.perf_counter()
    app_path = str(Path(__file__).resolve().parent.parent / "app.py")
    at = AppTest.from_file(app_path, default_timeout=20)
    at.run()
    print(f"1. Init: {time.perf_counter() - t0:.2f}s | exc={at.exception}", flush=True)
    assert not at.exception
    assert at.session_state["nav_section"] == "Overview"

    # Regression check: Overview Explore Analytics button (previously threw StreamlitWidgetAlreadyInstantiatedError)
    t1 = time.perf_counter()
    [b for b in at.button if b.key == "ov_analytics"][0].click().run()
    print(f"2. ov_analytics: {time.perf_counter() - t1:.2f}s | nav={at.session_state['nav_section']} | exc={at.exception}", flush=True)
    assert not at.exception
    assert at.session_state["nav_section"] == "Placement Analytics"

    # Switch across all 7 navigation sections
    for sec in ["Department Insights", "Company Intelligence", "AI Assistant", "Innovation Lab", "Records & Reports", "Overview"]:
        ts = time.perf_counter()
        at.sidebar.radio[0].set_value(sec).run()
        print(f"3. {sec}: {time.perf_counter() - ts:.2f}s | exc={at.exception}", flush=True)
        assert not at.exception

    # Overview Ask AI button
    t2 = time.perf_counter()
    [b for b in at.button if b.key == "ov_ai"][0].click().run()
    print(f"4. ov_ai: {time.perf_counter() - t2:.2f}s | nav={at.session_state['nav_section']} | exc={at.exception}", flush=True)
    assert not at.exception
    assert at.session_state["nav_section"] == "AI Assistant"

    # Dark mode toggle
    td = time.perf_counter()
    at.toggle[0].set_value(True).run()
    print(f"5. Dark mode toggle: {time.perf_counter() - td:.2f}s | dark={at.session_state['dark_mode']} | exc={at.exception}", flush=True)
    assert not at.exception
    assert at.session_state["dark_mode"] is True

    # Filter change + Clear All Filters
    t3 = time.perf_counter()
    at.sidebar.multiselect[0].set_value(["2024–25"]).run()
    [b for b in at.sidebar.button if b.key == "clear_filters_btn"][0].click().run()
    print(f"6. Filter+Clear: {time.perf_counter() - t3:.2f}s | f_years={at.session_state['f_years']} | exc={at.exception}", flush=True)
    assert not at.exception
    assert at.session_state["f_years"] == ["ALL"]
    print("ALL REDESIGNED STREAMLIT APPTEST CHECKS PASSED!", flush=True)


if __name__ == "__main__":
    test_placetrends_app()
