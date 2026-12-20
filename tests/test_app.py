"""Uygulamanın farklı filtrelerle hatasız açıldığını kontrol eder (Streamlit AppTest)."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def run_app(**session):
    at = AppTest.from_file(APP, default_timeout=30)
    for key, value in session.items():
        at.session_state[key] = value
    at.run()
    assert not at.exception, at.exception
    return at


def test_default_view_opens_on_latest_month():
    at = run_app()
    assert at.session_state["filter_months"] == ["2025-12"]


@pytest.mark.parametrize("view", ["Özet", "Detay"])
@pytest.mark.parametrize("metric", ["Ciro", "Kilogram"])
def test_views_and_metrics(view, metric):
    run_app(view=view, metric=metric, filter_months=["2025-03"])


@pytest.mark.parametrize("filters", [
    {"filter_months": [], "filter_quarters": []},                  # tüm dönem
    {"filter_months": ["2025-01", "2025-02"]},                     # çoklu ay
    {"filter_months": [], "filter_quarters": ["2025Q2"]},           # çeyrek
    {"filter_months": ["2025-01"]},                                # önceki ayı olmayan ay
])
def test_period_selections(filters):
    for view in ("Özet", "Detay"):
        run_app(view=view, **filters)


def test_city_and_customer_filters():
    at = run_app(filter_months=["2025-03"])
    at.selectbox(key="sb_filter_city").set_value("Konya").run()
    assert not at.exception
    customer_box = at.selectbox(key="sb_filter_customer")
    customer_box.set_value(customer_box.options[1]).run()
    assert not at.exception
    at.session_state["view"] = "Detay"
    at.run()
    assert not at.exception
