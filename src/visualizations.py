"""Modul visualisasi hasil diagnosa dan ringkasan performa model.

Pemilik modul: Aurell Achmad Madina Hartama
Tanggung jawab UAS:
  - Membuat visualisasi hasil diagnosa (Risk Meter Gauge Chart & Radar Chart gejala).
  - Menyajikan ringkasan output risiko agar informatif dan mudah dipahami pengguna.

Kontrak data yang diterima dari backend (`src/inference.py`):
  result = {
      "prediction": 0 | 1,
      "label": "Negative" | "Positive",
      "probability_positive": float (0.0 - 1.0),
      "probability_negative": float (0.0 - 1.0),
      "risk_category": "Rendah" | "Sedang" | "Tinggi",
      "active_symptoms": list[dict],
      "active_symptom_count": int,
      "total_symptoms": int,
      "group_scores": dict[str, float],  # % gejala aktif per kategori klinis
  }
  metadata["symptom_prevalence"] -> prevalensi tiap gejala pada pasien Positif vs Negatif.

TODO (Aurell):
  1. Kustomisasi Risk Meter Gauge Chart (`go.Indicator`) di `render_risk_gauge()` (warna zona, anotasi ambang 50%, gaya).
  2. Perkaya Radar Chart (`go.Scatterpolar`) di `render_symptom_radar()` agar membandingkan profil gejala pasien
     dengan rata-rata prevalensi pasien positif/negatif dari `metadata["symptom_prevalence"]`.
  3. Tambahkan visualisasi interaktif Plotly pada tab Info Model & Data (misal confusion matrix atau bar chart prevalensi gejala).
"""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


def render_risk_gauge(probability_positive: float) -> None:
    """Visualisasi tingkat risiko diabetes (starter -> upgrade ke Plotly Gauge Chart)."""
    prob_pct = probability_positive * 100

    # TODO (Aurell): Kustomisasi Gauge Chart ini (warna zona Rendah/Sedang/Tinggi, judul, gaya).
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=round(prob_pct, 1),
            number={"suffix": "%"},
            title={"text": "Skor Risiko Diabetes"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#0F766E"},
                "steps": [
                    {"range": [0, 35], "color": "#DCFCE7"},
                    {"range": [35, 65], "color": "#FEF9C3"},
                    {"range": [65, 100], "color": "#FEE2E2"},
                ],
                "threshold": {
                    "line": {"color": "#DC2626", "width": 3},
                    "thickness": 0.75,
                    "value": 50,
                },
            },
        )
    )
    fig.update_layout(height=280, margin=dict(l=20, r=20, t=40, b=10))
    st.plotly_chart(fig, width="stretch")


def render_symptom_radar(result: dict[str, Any]) -> None:
    """Visualisasi profil gejala pasien per kategori klinis (starter Radar Chart)."""
    group_scores: dict[str, float] = result.get("group_scores", {})
    categories = list(group_scores.keys())
    values = list(group_scores.values())

    if not categories:
        st.info("Data kategori gejala belum tersedia.")
        return

    # Tutup poligon radar dengan mengulang titik awal di akhir
    categories_closed = [*categories, categories[0]]
    values_closed = [*values, values[0]]

    # TODO (Aurell): Perkaya radar chart ini (misal bandingkan profil pasien vs rata-rata positif).
    fig = go.Figure(
        go.Scatterpolar(
            r=values_closed,
            theta=categories_closed,
            fill="toself",
            name="Profil Pasien",
            line_color="#0F766E",
        )
    )
    fig.update_layout(
        title="Profil Gejala Aktif per Kategori (%)",
        polar={"radialaxis": {"visible": True, "range": [0, 100]}},
        height=280,
        margin=dict(l=40, r=40, t=50, b=20),
        showlegend=False,
    )
    st.plotly_chart(fig, width="stretch")


def render_diagnosis_result(result: dict[str, Any], metadata: dict[str, Any]) -> None:
    """Tampilkan ringkasan hasil diagnosa lengkap beserta visualisasi."""
    st.divider()
    st.subheader("Hasil Evaluasi Risiko Klinis")

    pred = result["prediction"]
    prob_pos = result["probability_positive"]
    risk_category = result["risk_category"]

    if pred == 1:
        st.error(
            f"**TERDETEKSI RISIKO POSITIF (Kategori Risiko: {risk_category})** — "
            "Model mengindikasikan pola gejala yang mengarah pada risiko Diabetes Melitus Tipe 2. "
            "Disarankan segera melakukan pemeriksaan laboratorium konfirmasi."
        )
    else:
        st.success(
            f"**TERDETEKSI RISIKO NEGATIF (Kategori Risiko: {risk_category})** — "
            "Pola gejala yang dilaporkan saat ini berada pada kategori risiko rendah."
        )

    m1, m2, m3 = st.columns(3)
    m1.metric("Prediksi Kelas", result["label"])
    m2.metric("Probabilitas Positif", f"{prob_pos * 100:.2f}%")
    m3.metric(
        "Jumlah Gejala Aktif",
        f"{result['active_symptom_count']} / {result['total_symptoms']}",
    )

    c_gauge, c_radar = st.columns(2)
    with c_gauge:
        render_risk_gauge(prob_pos)
    with c_radar:
        render_symptom_radar(result)

    with st.expander("Lihat Daftar Gejala Aktif yang Dilaporkan", expanded=True):
        active = result["active_symptoms"]
        if not active:
            st.info("Tidak ada gejala klinis positif yang dilaporkan.")
        else:
            prevalence = metadata.get("symptom_prevalence", {})
            for item in active:
                prev_pos = prevalence.get(item["column"], {}).get("positive_pct")
                suffix = f" *(muncul pada {prev_pos:.1f}% pasien positif di dataset)*" if prev_pos is not None else ""
                st.markdown(f"- **{item['label']}**{suffix}")


def render_model_and_data_overview(
    metadata: dict[str, Any],
    df_clean: pd.DataFrame | None,
) -> None:
    """Tampilkan ringkasan performa model dan eksplorasi dataset pada Tab 2."""
    metrics = metadata.get("metrics", {})
    stats = metadata.get("dataset_stats", {})

    st.subheader("Ringkasan Model yang Di-Deploy")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Model Terpilih", metadata.get("model_name", "SVM (RBF)"))
    k2.metric("CV F1-Score (5-Fold)", f"{metrics.get('cv_f1', 0) * 100:.2f}%")
    k3.metric("Test Accuracy", f"{metrics.get('test_accuracy', 0) * 100:.2f}%")
    k4.metric("Test F1-Score", f"{metrics.get('test_f1', 0) * 100:.2f}%")

    comparison = metadata.get("model_comparison", [])
    if comparison:
        st.markdown("#### Perbandingan Kandidat Model")
        st.dataframe(pd.DataFrame(comparison), width="stretch", hide_index=True)

    st.markdown("#### Konfigurasi Pipeline & Dataset")
    st.caption(
        f"Dataset UCI Early Stage Diabetes: {stats.get('raw_rows', 520)} baris awal -> "
        f"{stats.get('dedup_rows', 251)} sampel unik ({stats.get('n_train', 175)} train / "
        f"{stats.get('n_test', 76)} test) | scikit-learn {metadata.get('sklearn_version', '-')}"
    )

    if df_clean is not None:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Distribusi Kelas (Setelah Deduplikasi)**")
            st.bar_chart(df_clean["class"].value_counts())
        with c2:
            st.markdown("**Distribusi Usia Berdasarkan Kelas**")
            age_dist = df_clean.groupby(["Age", "class"]).size().unstack(fill_value=0)
            st.area_chart(age_dist)
