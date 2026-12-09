"""Pengujian unit komprehensif untuk backend inferensi & integritas artefak GlucoSense."""

from __future__ import annotations

import pandas as pd
import pytest

from src.constants import FEATURE_COLUMNS, PRESET_PATIENTS
from src.inference import (
    encode_patient_input,
    load_artifacts,
    predict_batch,
    predict_diabetes_risk,
    verify_artifact_integrity,
)


def test_artifacts_loaded_and_schema_matches() -> None:
    model, metadata = load_artifacts()
    assert model is not None
    assert metadata["feature_names"] == FEATURE_COLUMNS
    assert metadata["feature_count"] == 16
    assert metadata["target_classes"] == {"0": "Negative", "1": "Positive"}
    assert "balancing_comparison" in metadata
    assert len(metadata["balancing_comparison"]) >= 3


def test_artifact_integrity_and_zero_data_leakage_scaler() -> None:
    """Bukti otomatis: checksum cocok dan StandardScaler hanya di-fit pada 175 sampel X_train."""
    audit = verify_artifact_integrity()
    assert audit["ok"] is True
    assert audit["sha256_match"] is True
    assert audit["feature_schema_match"] is True
    assert audit["zero_leakage_scaler"] is True
    assert audit["scaler_n_samples_seen"] == 175
    assert audit["expected_n_train"] == 175


def test_predict_high_risk_patient() -> None:
    result = predict_diabetes_risk(PRESET_PATIENTS["Risiko Tinggi (Contoh Positif)"])
    assert result["prediction"] == 1
    assert result["label"] == "Positive"
    assert result["probability_positive"] >= 0.70
    assert result["risk_category"] == "Tinggi"
    assert result["active_symptom_count"] == 12
    assert pytest.approx(result["probability_positive"] + result["probability_negative"], abs=1e-3) == 1.0
    assert result["inference_time_ms"] >= 0.0
    assert len(result["symptom_impacts"]) == 12
    # Terurut dari kontribusi terbesar ke terkecil
    deltas = [item["delta_probability"] for item in result["symptom_impacts"]]
    assert deltas == sorted(deltas, reverse=True)


def test_predict_low_risk_patient() -> None:
    result = predict_diabetes_risk(PRESET_PATIENTS["Risiko Rendah (Contoh Negatif)"])
    assert result["prediction"] == 0
    assert result["label"] == "Negative"
    assert result["probability_positive"] <= 0.30
    assert result["risk_category"] == "Rendah"
    assert result["active_symptom_count"] == 0
    assert result["symptom_impacts"] == []


def test_predict_medium_risk_patient() -> None:
    result = predict_diabetes_risk(PRESET_PATIENTS["Risiko Sedang (Contoh Borderline)"])
    assert 0.35 <= result["probability_positive"] < 0.65
    assert result["risk_category"] == "Sedang"
    assert result["active_symptom_count"] == 3
    assert len(result["symptom_impacts"]) == 3


def test_counterfactual_identifies_polyuria_and_polydipsia_as_positive_drivers() -> None:
    sample = dict(PRESET_PATIENTS["Kosong"])
    sample["Age"] = 50
    sample["Polyuria"] = "Ya"
    sample["Polydipsia"] = "Ya"

    result = predict_diabetes_risk(sample)
    assert result["prediction"] == 1
    impact_by_col = {item["column"]: item["delta_probability"] for item in result["symptom_impacts"]}
    assert impact_by_col["Polyuria"] > 0
    assert impact_by_col["Polydipsia"] > 0


def test_predict_batch_matches_single_predictions() -> None:
    records = [
        PRESET_PATIENTS["Risiko Tinggi (Contoh Positif)"],
        PRESET_PATIENTS["Risiko Rendah (Contoh Negatif)"],
    ]
    batch_df = predict_batch(records)
    assert len(batch_df) == 2

    for idx, rec in enumerate(records):
        single = predict_diabetes_risk(rec)
        assert batch_df.loc[idx, "prediction"] == single["prediction"]
        assert batch_df.loc[idx, "label"] == single["label"]
        assert batch_df.loc[idx, "probability_positive"] == pytest.approx(
            single["probability_positive"], abs=1e-4
        )
        assert batch_df.loc[idx, "active_symptom_count"] == single["active_symptom_count"]

    # Juga mendukung input berupa DataFrame
    df_batch_out = predict_batch(pd.DataFrame(records))
    assert df_batch_out["prediction"].tolist() == [1, 0]


@pytest.mark.parametrize("bad_age", [0, -5, 121, True, False, 45.7, float("nan"), "", "abc", None])
def test_encode_rejects_invalid_age(bad_age) -> None:
    bad_input = dict(PRESET_PATIENTS["Kosong"])
    bad_input["Age"] = bad_age
    with pytest.raises(ValueError):
        encode_patient_input(bad_input)


@pytest.mark.parametrize("bad_gender", ["", "Unknown", True, None, "2"])
def test_encode_rejects_invalid_gender(bad_gender) -> None:
    bad_input = dict(PRESET_PATIENTS["Kosong"])
    bad_input["Gender"] = bad_gender
    with pytest.raises(ValueError, match="Jenis kelamin tidak valid"):
        encode_patient_input(bad_input)


@pytest.mark.parametrize("bad_symptom", ["Mungkin", 2, -1, None])
def test_encode_rejects_invalid_symptom_value(bad_symptom) -> None:
    bad_input = dict(PRESET_PATIENTS["Kosong"])
    bad_input["Polyuria"] = bad_symptom
    with pytest.raises(ValueError):
        encode_patient_input(bad_input)


def test_encode_rejects_missing_symptom_field() -> None:
    incomplete = dict(PRESET_PATIENTS["Kosong"])
    del incomplete["Polydipsia"]
    with pytest.raises(ValueError, match="Polydipsia"):
        encode_patient_input(incomplete)


def test_encode_accepts_indonesian_gender_and_shuffled_keys() -> None:
    sample = dict(PRESET_PATIENTS["Risiko Tinggi (Contoh Positif)"])
    sample["Gender"] = "Laki-laki"
    shuffled = {k: sample[k] for k in reversed(list(sample.keys()))}
    result = predict_diabetes_risk(shuffled)
    assert result["prediction"] == 1


def test_predict_batch_rejects_empty_input() -> None:
    with pytest.raises(ValueError, match="tidak boleh kosong"):
        predict_batch([])
