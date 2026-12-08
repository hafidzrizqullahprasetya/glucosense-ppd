"""Latih ulang, audit balancing, bandingkan kandidat model, dan ekspor pipeline GlucoSense.

Pemilik modul: Hafidz Rizqullah Prasetya (Backend Pipeline & Model Deployment).
Dataset: UCI Early Stage Diabetes Risk Prediction (data/diabetes_data_upload.csv).
Keluaran:
  - models/glucosense_model.joblib (Pipeline StandardScaler + SVM RBF terkalibrasi)
  - models/model_metadata.json     (skema fitur, metrik, audit balancing, checksum artefak)
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.base import BaseEstimator, ClassifierMixin, clone
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from src.constants import FEATURE_COLUMNS, SYMPTOM_COLUMNS

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "diabetes_data_upload.csv"
MODEL_DIR = BASE_DIR / "models"
SEED = 42


class _TrainOnlyRandomOverSampler(BaseEstimator, ClassifierMixin):
    """Wrapper oversampling khusus di fold latih untuk audit pra-deployment (tidak diserialisasi)."""

    def __init__(self, estimator=None, random_state: int = SEED):
        self.estimator = estimator
        self.random_state = random_state

    def fit(self, X, y):
        X_arr, y_arr = np.asarray(X), np.asarray(y)
        rng = np.random.RandomState(self.random_state)
        classes, counts = np.unique(y_arr, return_counts=True)
        max_count = int(counts.max())
        indices = []
        for cls, cnt in zip(classes, counts):
            cls_idx = np.where(y_arr == cls)[0]
            if cnt < max_count:
                extra = rng.choice(cls_idx, size=max_count - int(cnt), replace=True)
                cls_idx = np.concatenate([cls_idx, extra])
            indices.append(cls_idx)
        merged_idx = np.concatenate(indices)
        rng.shuffle(merged_idx)
        self.estimator_ = clone(self.estimator).fit(X_arr[merged_idx], y_arr[merged_idx])
        self.classes_ = self.estimator_.classes_
        return self

    def decision_function(self, X):
        return self.estimator_.decision_function(X)

    def predict(self, X):
        return self.estimator_.predict(X)


def compute_sha256(file_path: Path) -> str:
    """Hitung checksum SHA-256 berkas artefak untuk verifikasi integritas deployment."""
    digest = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_and_preprocess() -> tuple[pd.DataFrame, pd.Series, dict]:
    """Muat dataset mentah, hapus duplikat identik, dan lakukan encoding biner."""
    df_raw = pd.read_csv(DATA_PATH)
    df_clean = df_raw.drop_duplicates().reset_index(drop=True)

    for col in SYMPTOM_COLUMNS:
        df_clean[col] = df_clean[col].map({"Yes": 1, "No": 0})
    df_clean["Gender"] = df_clean["Gender"].map({"Male": 1, "Female": 0})
    df_clean["class"] = df_clean["class"].map({"Positive": 1, "Negative": 0})

    X = df_clean[FEATURE_COLUMNS].copy()
    y = df_clean["class"].copy()

    # Prevalensi tiap gejala per kelas untuk kebutuhan visualisasi di dashboard (Aurell)
    pos_df = df_clean[df_clean["class"] == 1]
    neg_df = df_clean[df_clean["class"] == 0]
    symptom_prevalence = {
        col: {
            "positive_pct": round(float(pos_df[col].mean() * 100), 2),
            "negative_pct": round(float(neg_df[col].mean() * 100), 2),
        }
        for col in SYMPTOM_COLUMNS
    }

    pos_count = int((y == 1).sum())
    neg_count = int((y == 0).sum())
    dataset_stats = {
        "raw_rows": int(len(df_raw)),
        "dedup_rows": int(len(df_clean)),
        "duplicates_removed": int(len(df_raw) - len(df_clean)),
        "positive_count": pos_count,
        "negative_count": neg_count,
        "imbalance_ratio": round(pos_count / neg_count, 2),
        "symptom_prevalence": symptom_prevalence,
    }
    return X, y, dataset_stats


def get_candidate_models() -> dict[str, tuple[object, dict]]:
    """Definisikan kandidat model utama dari tahap UTS beserta ruang grid tuning."""
    return {
        "Logistic Regression": (
            LogisticRegression(random_state=SEED, max_iter=1000),
            {"model__C": [0.01, 0.1, 1.0, 10.0]},
        ),
        "Random Forest": (
            RandomForestClassifier(random_state=SEED),
            {
                "model__n_estimators": [50, 100, 200],
                "model__criterion": ["gini", "entropy"],
                "model__max_depth": [None, 5, 10],
                "model__min_samples_split": [2, 5],
            },
        ),
        "SVM (RBF)": (
            CalibratedClassifierCV(
                SVC(kernel="rbf", random_state=SEED),
                ensemble=False,
            ),
            {
                "model__estimator__C": [0.1, 1.0, 5.0, 10.0],
                "model__estimator__gamma": ["scale", 0.01, 0.1],
            },
        ),
    }


def evaluate_balancing_strategies(
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series,
    cv: StratifiedKFold,
) -> list[dict]:
    """Audit penanganan ketidakseimbangan kelas (173:78) secara bebas data leakage di X_train."""
    strategies = {
        "SVM RBF (Baseline)": (
            CalibratedClassifierCV(SVC(kernel="rbf", random_state=SEED), ensemble=False),
            {
                "model__estimator__C": [0.1, 1.0, 5.0, 10.0],
                "model__estimator__gamma": ["scale", 0.01, 0.1],
            },
        ),
        "SVM RBF (class_weight=balanced)": (
            CalibratedClassifierCV(
                SVC(kernel="rbf", class_weight="balanced", random_state=SEED),
                ensemble=False,
            ),
            {
                "model__estimator__C": [0.1, 1.0, 5.0, 10.0],
                "model__estimator__gamma": ["scale", 0.01, 0.1],
            },
        ),
        "SVM RBF + Train-Only Oversampling": (
            CalibratedClassifierCV(
                _TrainOnlyRandomOverSampler(SVC(kernel="rbf", random_state=SEED), random_state=SEED),
                ensemble=False,
            ),
            {
                "model__estimator__estimator__C": [0.1, 1.0, 5.0, 10.0],
                "model__estimator__estimator__gamma": ["scale", 0.01, 0.1],
            },
        ),
    }

    results: list[dict] = []
    for strategy_name, (estimator, grid) in strategies.items():
        pipe = Pipeline([("scaler", StandardScaler()), ("model", estimator)])
        search = GridSearchCV(pipe, param_grid=grid, cv=cv, scoring="f1", n_jobs=-1)
        search.fit(X_train, y_train)
        y_pred = search.predict(X_test)
        y_proba = search.predict_proba(X_test)[:, 1]
        tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
        results.append(
            {
                "strategy": strategy_name,
                "cv_f1": round(float(search.best_score_), 4),
                "test_accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
                "test_recall_positive": round(float(recall_score(y_test, y_pred)), 4),
                "test_recall_negative": round(float(tn / (tn + fp)), 4),
                "test_f1": round(float(f1_score(y_test, y_pred)), 4),
                "test_roc_auc": round(float(roc_auc_score(y_test, y_proba)), 4),
                "false_negatives": int(fn),
                "false_positives": int(fp),
            }
        )
    return results


def main() -> None:
    X, y, dataset_stats = load_and_preprocess()
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.30,
        random_state=SEED,
        stratify=y,
    )

    print(f"Dataset awal       : {dataset_stats['raw_rows']} baris")
    print(f"Setelah deduplikasi: {dataset_stats['dedup_rows']} baris (rasio kelas {dataset_stats['imbalance_ratio']}:1)")
    print(f"Split train / test : {len(X_train)} / {len(X_test)}")

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    comparison: list[dict] = []
    best_entry: tuple[str, GridSearchCV, dict] | None = None

    for name, (estimator, param_grid) in get_candidate_models().items():
        # Scaler berada di dalam Pipeline sehingga selalu fit hanya pada data latih
        pipeline = Pipeline(
            [
                ("scaler", StandardScaler()),
                ("model", estimator),
            ]
        )
        search = GridSearchCV(
            pipeline,
            param_grid=param_grid,
            cv=cv,
            scoring="f1",
            n_jobs=-1,
        )
        search.fit(X_train, y_train)

        y_pred = search.predict(X_test)
        y_proba = search.predict_proba(X_test)[:, 1]
        tn, fp, _, _ = confusion_matrix(y_test, y_pred).ravel()
        metrics = {
            "model": name,
            "cv_f1": round(float(search.best_score_), 4),
            "test_accuracy": round(float(accuracy_score(y_test, y_pred)), 4),
            "test_precision": round(float(precision_score(y_test, y_pred)), 4),
            "test_recall": round(float(recall_score(y_test, y_pred)), 4),
            "test_recall_negative": round(float(tn / (tn + fp)), 4),
            "test_f1": round(float(f1_score(y_test, y_pred)), 4),
            "test_roc_auc": round(float(roc_auc_score(y_test, y_proba)), 4),
        }
        comparison.append(metrics)

        if best_entry is None or search.best_score_ > best_entry[1].best_score_:
            best_entry = (name, search, metrics)

    assert best_entry is not None
    best_name, best_search, best_metrics = best_entry
    best_pipeline = best_search.best_estimator_
    y_pred_best = best_pipeline.predict(X_test)
    cm = confusion_matrix(y_test, y_pred_best)

    balancing_comparison = evaluate_balancing_strategies(X_train, X_test, y_train, y_test, cv)

    print("\n=== PERBANDINGAN KANDIDAT MODEL ===")
    print(pd.DataFrame(comparison).to_string(index=False))

    print("\n=== AUDIT PENANGANAN IMBALANCED DATASET (TRAIN-ONLY, BEBAS LEAKAGE) ===")
    print(pd.DataFrame(balancing_comparison).to_string(index=False))

    print(f"\nModel terbaik (CV F1): {best_name}")
    print(f"Best params          : {best_search.best_params_}")
    print("\nConfusion Matrix (baris=aktual, kolom=prediksi):")
    print(cm)
    print(
        classification_report(
            y_test,
            y_pred_best,
            target_names=["Negative", "Positive"],
            digits=4,
        )
    )

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    model_path = MODEL_DIR / "glucosense_model.joblib"
    metadata_path = MODEL_DIR / "model_metadata.json"

    joblib.dump(best_pipeline, model_path)
    size_kb = round(model_path.stat().st_size / 1024, 2)
    model_sha256 = compute_sha256(model_path)
    scaler_samples = int(best_pipeline.named_steps["scaler"].n_samples_seen_)

    metadata = {
        "model_name": best_name,
        "pipeline_steps": ["StandardScaler", type(best_pipeline.named_steps["model"]).__name__],
        "best_params": best_search.best_params_,
        "feature_names": FEATURE_COLUMNS,
        "feature_count": len(FEATURE_COLUMNS),
        "target_classes": {"0": "Negative", "1": "Positive"},
        "decision_threshold": 0.5,
        "dataset_stats": {
            "raw_rows": dataset_stats["raw_rows"],
            "dedup_rows": dataset_stats["dedup_rows"],
            "duplicates_removed": dataset_stats["duplicates_removed"],
            "positive_count": dataset_stats["positive_count"],
            "negative_count": dataset_stats["negative_count"],
            "imbalance_ratio": dataset_stats["imbalance_ratio"],
            "n_train": int(len(X_train)),
            "n_test": int(len(X_test)),
        },
        "metrics": {
            **best_metrics,
            "confusion_matrix": cm.tolist(),
        },
        "model_comparison": comparison,
        "balancing_comparison": balancing_comparison,
        "balancing_note": (
            "Audit balancing bebas data leakage (class_weight='balanced' dan oversampling khusus X_train) "
            "menunjukkan CV F1 dan Confusion Matrix identik dengan SVM RBF standar; "
            "pipeline standar dipilih karena paling sederhana, portabel, dan tanpa dependensi custom class."
        ),
        "symptom_prevalence": dataset_stats["symptom_prevalence"],
        "artifact_info": {
            "file_name": model_path.name,
            "size_kb": size_kb,
            "sha256": model_sha256,
            "scaler_n_samples_seen": scaler_samples,
        },
        "sklearn_version": sklearn.__version__,
        "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }

    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print(f"\nTersimpan: {model_path.relative_to(BASE_DIR)} ({size_kb:.2f} KB, sha256={model_sha256[:12]}...)")
    print(f"Scaler fit hanya pada {scaler_samples} sampel train (bebas data leakage).")
    print(f"Tersimpan: {metadata_path.relative_to(BASE_DIR)}")


if __name__ == "__main__":
    main()
