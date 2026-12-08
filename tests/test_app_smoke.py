"""Smoke test end-to-end antarmuka Streamlit GlucoSense menggunakan AppTest."""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parent.parent / "app.py"


def test_app_loads_without_exception() -> None:
    at = AppTest.from_file(str(APP_PATH), default_timeout=15)
    at.run()
    assert not at.exception


def test_app_high_risk_and_low_risk_flows() -> None:
    at = AppTest.from_file(str(APP_PATH), default_timeout=15)
    at.run()

    # Skenario 1: Risiko Tinggi (Positif)
    at.sidebar.selectbox[0].select("Risiko Tinggi (Contoh Positif)").run()
    at.sidebar.button[0].click().run()
    submit_btn = [b for b in at.button if "Analisis" in b.label][0]
    submit_btn.click().run()
    assert not at.exception
    metrics_high = {m.label: m.value for m in at.metric}
    assert metrics_high["Prediksi Kelas"] == "Positive"

    # Skenario 2: Risiko Rendah (Negatif)
    at.sidebar.selectbox[0].select("Risiko Rendah (Contoh Negatif)").run()
    at.sidebar.button[0].click().run()
    submit_btn = [b for b in at.button if "Analisis" in b.label][0]
    submit_btn.click().run()
    assert not at.exception
    metrics_low = {m.label: m.value for m in at.metric}
    assert metrics_low["Prediksi Kelas"] == "Negative"
