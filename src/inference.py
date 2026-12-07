"""Backend pipeline inferensi dan pemuatan artefak model GlucoSense.

Pemilik modul: Hafidz Rizqullah Prasetya
Tanggung jawab:
  - Memuat pipeline terlatih (StandardScaler + SVM RBF) dan metadata dengan caching.
  - Memvalidasi serta mengodekan input pasien baru sesuai urutan 16 fitur pelatihan.
  - Menjalankan inferensi kelas prediksi, probabilitas risiko, dan ringkasan gejala.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
import streamlit as st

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


def load_artifacts() -> tuple[Any, dict[str, Any]]:
    """Muat berkas model (.joblib) dan metadata (.json) langsung dari disk."""
    if not MODEL_PATH.exists() or not METADATA_PATH.exists():
        raise FileNotFoundError(
            "Artefak model belum ditemukan. Jalankan `python train_model.py` terlebih dahulu."
        )
    model = joblib.load(MODEL_PATH)
    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        metadata = json.load(f)
    return model, metadata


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


def encode_patient_input(raw_input: dict[str, Any]) -> dict[str, int]:
    """Validasi dan ubah input mentah pasien menjadi numerik siap inferensi."""
    encoded: dict[str, int] = {}

    if "Age" not in raw_input:
        raise ValueError("Field 'Age' wajib diisi.")
    try:
        age = int(raw_input["Age"])
    except (TypeError, ValueError) as exc:
        raise ValueError("Usia harus berupa bilangan bulat.") from exc
    if not 1 <= age <= 120:
        raise ValueError("Usia harus berada pada rentang 1 sampai 120 tahun.")
    encoded["Age"] = age

    gender_raw = str(raw_input.get("Gender", "")).strip().lower()
    if gender_raw not in GENDER_MAP:
        raise ValueError("Jenis kelamin tidak valid. Gunakan 'Male'/'Female' atau 'Laki-laki'/'Perempuan'.")
    encoded["Gender"] = GENDER_MAP[gender_raw]

    for col in SYMPTOM_COLUMNS:
        if col not in raw_input:
            raise ValueError(f"Gejala '{col}' wajib diisi.")
        val = raw_input[col]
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


def predict_diabetes_risk(
    raw_input: dict[str, Any],
    model: Any | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Jalankan inferensi risiko diabetes untuk satu data pasien baru."""
    if model is None or metadata is None:
        model, metadata = load_artifacts()

    encoded = encode_patient_input(raw_input)
    feature_order = metadata.get("feature_names", FEATURE_COLUMNS)
    df_input = pd.DataFrame([[encoded[col] for col in feature_order]], columns=feature_order)

    pred_class = int(model.predict(df_input)[0])
    proba = model.predict_proba(df_input)[0]
    prob_negative = float(proba[0])
    prob_positive = float(proba[1])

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
    }
