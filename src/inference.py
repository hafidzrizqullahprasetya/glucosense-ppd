"""Backend pipeline inferensi, validasi artefak, dan analitik dampak gejala GlucoSense.

Pemilik modul: Hafidz Rizqullah Prasetya
Tanggung jawab:
  - Memuat pipeline terlatih (StandardScaler + SVM RBF) dan metadata dengan caching.
  - Memverifikasi integritas artefak (skema 16 fitur, SHA-256, audit bebas data leakage).
  - Memvalidasi serta mengodekan input pasien baru secara ketat sesuai urutan pelatihan.
  - Menjalankan inferensi tunggal & batch, menghitung kontribusi per gejala (counterfactual),
    dan mencatat latensi inferensi secara real-time.
"""

from __future__ import annotations

import hashlib
import json
import math
import time
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
import sklearn
import streamlit as st
from sklearn.preprocessing import StandardScaler

from src.constants import FEATURE_COLUMNS, SYMPTOM_BY_COLUMN, SYMPTOM_CATALOG, SYMPTOM_COLUMNS

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "glucosense_model.joblib"
METADATA_PATH = BASE_DIR / "models" / "model_metadata.json"
DATASET_PATH = BASE_DIR / "data" / "diabetes_data_upload.csv"

YES_VALUES = {"ya", "yes", "1", "true"}
NO_VALUES = {"tidak", "no", "0", "false"}
GENDER_MAP = {
    "male": 1,
    "laki-laki": 1,
    "pria": 1,
    "1": 1,
    "female": 0,
    "perempuan": 0,
    "wanita": 0,
    "0": 0,
}


def _file_sha256(file_path: Path) -> str:
    """Hitung SHA-256 suatu berkas secara bertahap."""
    digest = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_artifacts() -> tuple[Any, dict[str, Any]]:
    """Muat berkas model (.joblib) dan metadata (.json) langsung dari disk."""
    if not MODEL_PATH.exists() or not METADATA_PATH.exists():
        raise FileNotFoundError(
            "Artefak model belum ditemukan. Jalankan `python train_model.py` terlebih dahulu."
        )
    model = joblib.load(MODEL_PATH)
    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    if metadata.get("feature_names") != FEATURE_COLUMNS:
        raise ValueError(
            "Skema fitur pada model_metadata.json tidak sinkron dengan src/constants.py."
        )
    return model, metadata


def verify_artifact_integrity(
    model: Any | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Audit integritas artefak deployment: checksum, skema fitur, dan bebas data leakage."""
    if model is None or metadata is None:
        model, metadata = load_artifacts()

    artifact_info = metadata.get("artifact_info", {})
    expected_sha = artifact_info.get("sha256")
    actual_sha = _file_sha256(MODEL_PATH)
    sha256_match = (expected_sha is None) or (actual_sha == expected_sha)

    scaler = model.named_steps.get("scaler") if hasattr(model, "named_steps") else None
    expected_train = metadata.get("dataset_stats", {}).get("n_train")
    scaler_samples = int(scaler.n_samples_seen_) if isinstance(scaler, StandardScaler) else None
    zero_leakage_scaler = (
        isinstance(scaler, StandardScaler)
        and expected_train is not None
        and scaler_samples == expected_train
    )

    feature_schema_match = metadata.get("feature_names") == FEATURE_COLUMNS
    sklearn_version_match = metadata.get("sklearn_version") == sklearn.__version__

    return {
        "ok": bool(sha256_match and zero_leakage_scaler and feature_schema_match),
        "sha256_match": sha256_match,
        "zero_leakage_scaler": zero_leakage_scaler,
        "scaler_n_samples_seen": scaler_samples,
        "expected_n_train": expected_train,
        "feature_schema_match": feature_schema_match,
        "sklearn_version_match": sklearn_version_match,
        "runtime_sklearn_version": sklearn.__version__,
        "artifact_sklearn_version": metadata.get("sklearn_version"),
    }


@st.cache_resource(show_spinner="Memuat model SVM GlucoSense...")
def get_model_and_metadata() -> tuple[Any, dict[str, Any]]:
    """Muat model dan metadata sekali saja dengan cache resource Streamlit."""
    return load_artifacts()


@st.cache_data(show_spinner=False)
def get_deduplicated_dataset() -> pd.DataFrame | None:
    """Muat dataset referensi yang sudah dibersihkan dari baris duplikat."""
    if not DATASET_PATH.exists():
        return None
    return pd.read_csv(DATASET_PATH).drop_duplicates().reset_index(drop=True)


def _parse_age(raw_age: Any) -> int:
    """Validasi usia sebagai bilangan bulat murni pada rentang 1..120."""
    if isinstance(raw_age, bool) or raw_age is None:
        raise ValueError("Usia harus berupa bilangan bulat antara 1 sampai 120.")
    if isinstance(raw_age, float):
        if math.isnan(raw_age) or math.isinf(raw_age) or not raw_age.is_integer():
            raise ValueError("Usia harus berupa bilangan bulat tanpa desimal.")
        age = int(raw_age)
    elif isinstance(raw_age, int):
        age = raw_age
    else:
        age_str = str(raw_age).strip()
        if not age_str:
            raise ValueError("Usia tidak boleh kosong.")
        try:
            age = int(age_str)
        except ValueError as exc:
            raise ValueError("Usia harus berupa bilangan bulat.") from exc

    if not 1 <= age <= 120:
        raise ValueError("Usia harus berada pada rentang 1 sampai 120 tahun.")
    return age


def encode_patient_input(raw_input: dict[str, Any]) -> dict[str, int]:
    """Validasi dan ubah input mentah pasien menjadi numerik siap inferensi."""
    if not isinstance(raw_input, dict):
        raise ValueError("Input pasien harus berupa dictionary.")

    encoded: dict[str, int] = {}

    if "Age" not in raw_input:
        raise ValueError("Field 'Age' wajib diisi.")
    encoded["Age"] = _parse_age(raw_input["Age"])

    gender_val = raw_input.get("Gender")
    if isinstance(gender_val, bool) or gender_val is None:
        raise ValueError(
            "Jenis kelamin tidak valid. Gunakan 'Male'/'Female' atau 'Laki-laki'/'Perempuan'."
        )
    gender_raw = str(gender_val).strip().lower()
    if gender_raw not in GENDER_MAP:
        raise ValueError(
            "Jenis kelamin tidak valid. Gunakan 'Male'/'Female' atau 'Laki-laki'/'Perempuan'."
        )
    encoded["Gender"] = GENDER_MAP[gender_raw]

    for col in SYMPTOM_COLUMNS:
        if col not in raw_input:
            raise ValueError(f"Gejala '{col}' wajib diisi.")
        val = raw_input[col]
        if val is None:
            raise ValueError(f"Nilai gejala '{col}' tidak boleh kosong.")
        if isinstance(val, bool):
            encoded[col] = int(val)
            continue
        if isinstance(val, int) and val in (0, 1):
            encoded[col] = val
            continue
        val_str = str(val).strip().lower()
        if val_str in YES_VALUES:
            encoded[col] = 1
        elif val_str in NO_VALUES:
            encoded[col] = 0
        else:
            raise ValueError(f"Nilai tidak valid untuk gejala '{col}': {val!r}")

    return encoded


def _classify_risk_category(probability_positive: float) -> str:
    """Kelompokkan probabilitas positif menjadi kategori risiko yang mudah dibaca."""
    if probability_positive >= 0.65:
        return "Tinggi"
    if probability_positive >= 0.35:
        return "Sedang"
    return "Rendah"


def _compute_group_scores(encoded_input: dict[str, int]) -> dict[str, float]:
    """Hitung persentase gejala aktif per kategori klinis (input siap pakai untuk radar chart)."""
    totals: dict[str, int] = {}
    actives: dict[str, int] = {}
    for item in SYMPTOM_CATALOG:
        group = item["group"]
        totals[group] = totals.get(group, 0) + 1
        actives[group] = actives.get(group, 0) + int(encoded_input.get(item["column"], 0))
    return {
        group: round((actives[group] / count) * 100, 1)
        for group, count in totals.items()
    }


def compute_symptom_impacts(
    encoded_input: dict[str, int],
    model: Any,
    feature_order: list[str],
    base_prob_positive: float,
) -> list[dict[str, Any]]:
    """Hitung kontribusi marginal (counterfactual leave-one-out) setiap gejala aktif pasien.

    Untuk tiap gejala yang bernilai 1, diukur penurunan probabilitas risiko positif apabila
    gejala tersebut diubah menjadi 0 secara vektorisasi (1 batch `predict_proba`).
    """
    active_cols = [col for col in SYMPTOM_COLUMNS if encoded_input[col] == 1]
    if not active_cols:
        return []

    counterfactual_rows = []
    for col in active_cols:
        row = dict(encoded_input)
        row[col] = 0
        counterfactual_rows.append([row[f] for f in feature_order])

    df_cf = pd.DataFrame(counterfactual_rows, columns=feature_order)
    cf_probs = model.predict_proba(df_cf)[:, 1]

    impacts: list[dict[str, Any]] = []
    for col, prob_without in zip(active_cols, cf_probs):
        delta = float(base_prob_positive - float(prob_without))
        meta = SYMPTOM_BY_COLUMN[col]
        impacts.append(
            {
                "column": col,
                "label": meta["label"],
                "group": meta["group"],
                "delta_probability": round(delta, 4),
                "delta_pct": round(delta * 100, 2),
            }
        )

    impacts.sort(key=lambda item: item["delta_probability"], reverse=True)
    return impacts


def predict_diabetes_risk(
    raw_input: dict[str, Any],
    model: Any | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Jalankan inferensi risiko diabetes untuk satu data pasien baru secara real-time."""
    if model is None or metadata is None:
        model, metadata = load_artifacts()

    t_start = time.perf_counter()
    encoded = encode_patient_input(raw_input)
    feature_order = metadata.get("feature_names", FEATURE_COLUMNS)
    df_input = pd.DataFrame([[encoded[col] for col in feature_order]], columns=feature_order)

    pred_class = int(model.predict(df_input)[0])
    proba = model.predict_proba(df_input)[0]
    prob_negative = float(proba[0])
    prob_positive = float(proba[1])

    symptom_impacts = compute_symptom_impacts(
        encoded_input=encoded,
        model=model,
        feature_order=feature_order,
        base_prob_positive=prob_positive,
    )
    elapsed_ms = round((time.perf_counter() - t_start) * 1000, 2)

    active_symptoms = [
        SYMPTOM_BY_COLUMN[col]
        for col in SYMPTOM_COLUMNS
        if encoded[col] == 1
    ]

    return {
        "prediction": pred_class,
        "label": metadata["target_classes"][str(pred_class)],
        "probability_positive": round(prob_positive, 4),
        "probability_negative": round(prob_negative, 4),
        "risk_category": _classify_risk_category(prob_positive),
        "encoded_input": encoded,
        "active_symptoms": active_symptoms,
        "active_symptom_count": len(active_symptoms),
        "total_symptoms": len(SYMPTOM_COLUMNS),
        "group_scores": _compute_group_scores(encoded),
        "symptom_impacts": symptom_impacts,
        "inference_time_ms": elapsed_ms,
        "model_name": metadata.get("model_name", "SVM (RBF)"),
    }


def predict_batch(
    records: pd.DataFrame | list[dict[str, Any]],
    model: Any | None = None,
    metadata: dict[str, Any] | None = None,
) -> pd.DataFrame:
    """Jalankan inferensi batch secara vektorisasi untuk sekumpulan data pasien."""
    if model is None or metadata is None:
        model, metadata = load_artifacts()

    if isinstance(records, pd.DataFrame):
        rows = records.to_dict(orient="records")
    else:
        rows = list(records)

    if not rows:
        raise ValueError("Data batch tidak boleh kosong.")

    feature_order = metadata.get("feature_names", FEATURE_COLUMNS)
    encoded_rows = [encode_patient_input(row) for row in rows]
    df_batch = pd.DataFrame(
        [[enc[col] for col in feature_order] for enc in encoded_rows],
        columns=feature_order,
    )

    preds = model.predict(df_batch)
    probas = model.predict_proba(df_batch)

    results = []
    for enc, pred, prob in zip(encoded_rows, preds, probas):
        pred_int = int(pred)
        prob_pos = float(prob[1])
        prob_neg = float(prob[0])
        active_cnt = sum(enc[col] for col in SYMPTOM_COLUMNS)
        results.append(
            {
                "prediction": pred_int,
                "label": metadata["target_classes"][str(pred_int)],
                "probability_positive": round(prob_pos, 4),
                "probability_negative": round(prob_neg, 4),
                "risk_category": _classify_risk_category(prob_pos),
                "active_symptom_count": active_cnt,
            }
        )
    return pd.DataFrame(results)
