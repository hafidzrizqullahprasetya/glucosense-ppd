"""Pengujian unit untuk backend inferensi GlucoSense (`src/inference.py`)."""

from __future__ import annotations

import pytest

from src.constants import FEATURE_COLUMNS, PRESET_PATIENTS
from src.inference import encode_patient_input, load_artifacts, predict_diabetes_risk


def test_artifacts_loaded_and_schema_matches() -> None:
    model, metadata = load_artifacts()
    assert model is not None
    assert metadata["feature_names"] == FEATURE_COLUMNS
    assert metadata["feature_count"] == 16
    assert metadata["target_classes"] == {"0": "Negative", "1": "Positive"}


def test_predict_high_risk_patient() -> None:
    result = predict_diabetes_risk(PRESET_PATIENTS["Risiko Tinggi (Contoh Positif)"])
    assert result["prediction"] == 1
    assert result["label"] == "Positive"
    assert result["probability_positive"] >= 0.70
    assert result["risk_category"] == "Tinggi"
    assert result["active_symptom_count"] > 0


def test_predict_low_risk_patient() -> None:
    result = predict_diabetes_risk(PRESET_PATIENTS["Risiko Rendah (Contoh Negatif)"])
    assert result["prediction"] == 0
    assert result["label"] == "Negative"
    assert result["probability_positive"] <= 0.30
    assert result["risk_category"] == "Rendah"
    assert result["active_symptom_count"] == 0


def test_encode_rejects_invalid_age() -> None:
    bad_input = dict(PRESET_PATIENTS["Kosong"])
    bad_input["Age"] = 0
    with pytest.raises(ValueError, match="rentang 1 sampai 120"):
        encode_patient_input(bad_input)


def test_encode_accepts_indonesian_gender_and_shuffled_keys() -> None:
    sample = dict(PRESET_PATIENTS["Risiko Tinggi (Contoh Positif)"])
    sample["Gender"] = "Laki-laki"
    shuffled = {k: sample[k] for k in reversed(list(sample.keys()))}
    result = predict_diabetes_risk(shuffled)
    assert result["prediction"] == 1
