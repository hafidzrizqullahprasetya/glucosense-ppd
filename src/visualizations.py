"""Modul visualisasi hasil diagnosa dan ringkasan performa model.

Pemilik modul: Aurell Achmad Madina Hartama
Tanggung jawab UAS:
  - Membuat visualisasi hasil diagnosa (Risk Meter Gauge Chart & Radar Chart profil gejala).
  - Menyajikan grafik dashboard evaluasi model dan eksplorasi dataset pada tab Info Model & Data.
"""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.constants import SYMPTOM_BY_COLUMN, SYMPTOM_CATALOG


def _resolve_risk_category(probability_positive: float, risk_category: str | None) -> str:
    """Pastikan kategori risiko selalu tersedia meski pemanggil hanya mengirim probabilitas."""
    if risk_category in {"Rendah", "Sedang", "Tinggi"}:
        return risk_category
    if probability_positive >= 0.65:
        return "Tinggi"
    if probability_positive >= 0.35:
        return "Sedang"
    return "Rendah"


def render_risk_gauge(probability_positive: float, risk_category: str | None = None) -> None:
    """Visualisasi tingkat risiko diabetes menggunakan Plotly Risk Meter Gauge Chart."""
    prob_pct = round(probability_positive * 100, 1)
    category = _resolve_risk_category(probability_positive, risk_category)
    bar_colors = {
        "Rendah": "#16A34A",
        "Sedang": "#D97706",
        "Tinggi": "#DC2626",
    }

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=prob_pct,
            number={"suffix": "%", "font": {"size": 34, "color": "#0F172A"}},
            title={
                "text": (
                    "Skor Risiko Diabetes<br>"
                    f"<span style='font-size:12px;color:#475569'>Kategori: {category} (Ambang Keputusan: 50%)</span>"
                ),
                "font": {"size": 16, "color": "#0F172A"},
            },
            gauge={
                "axis": {
                    "range": [0, 100],
                    "tickmode": "array",
                    "tickvals": [0, 35, 50, 65, 100],
                    "ticktext": ["0%", "35%", "50%", "65%", "100%"],
                },
                "bar": {"color": bar_colors[category], "thickness": 0.32},
                "bgcolor": "#FFFFFF",
                "borderwidth": 1,
                "bordercolor": "#E2E8F0",
                "steps": [
                    {"range": [0, 35], "color": "#DCFCE7"},
                    {"range": [35, 65], "color": "#FEF9C3"},
                    {"range": [65, 100], "color": "#FEE2E2"},
                ],
                "threshold": {
                    "line": {"color": "#991B1B", "width": 3},
                    "thickness": 0.8,
                    "value": 50,
                },
            },
        )
    )
    fig.update_layout(height=300, margin=dict(l=45, r=45, t=65, b=10))
    st.plotly_chart(
        fig,
        width="stretch",
        alt=f"Skor risiko diabetes sebesar {prob_pct:.1f}% dengan kategori {category}",
    )
    st.caption("Zona: Rendah (<35%) | Sedang (35–64,9%) | Tinggi (≥65%)")


def _compute_group_prevalence(
    categories: list[str],
    prevalence: dict[str, dict[str, float]],
) -> tuple[list[float], list[float]]:
    """Hitung rata-rata prevalensi (%) pasien positif dan negatif per kategori gejala."""
    pos_averages: list[float] = []
    neg_averages: list[float] = []

    for group in categories:
        cols = [item["column"] for item in SYMPTOM_CATALOG if item["group"] == group]
        pos_vals = [prevalence[col]["positive_pct"] for col in cols if col in prevalence]
        neg_vals = [prevalence[col]["negative_pct"] for col in cols if col in prevalence]
        pos_averages.append(round(sum(pos_vals) / len(pos_vals), 1) if pos_vals else 0.0)
        neg_averages.append(round(sum(neg_vals) / len(neg_vals), 1) if neg_vals else 0.0)

    return pos_averages, neg_averages


def render_symptom_radar(
    result: dict[str, Any],
    metadata: dict[str, Any] | None = None,
) -> None:
    """Visualisasi profil gejala pasien dibandingkan rata-rata pasien positif dan negatif."""
    group_scores: dict[str, float] = result.get("group_scores", {})
    categories = list(group_scores.keys())
    values = list(group_scores.values())

    if not categories:
        st.info("Data kategori gejala belum tersedia.")
        return

    categories_closed = [*categories, categories[0]]
    values_closed = [*values, values[0]]

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=values_closed,
            theta=categories_closed,
            fill="toself",
            fillcolor="rgba(15, 118, 110, 0.22)",
            name="Profil Pasien",
            line={"color": "#0F766E", "width": 2.5},
        )
    )

    prevalence = (metadata or {}).get("symptom_prevalence", {})
    if prevalence:
        pos_avg, neg_avg = _compute_group_prevalence(categories, prevalence)
        fig.add_trace(
            go.Scatterpolar(
                r=[*pos_avg, pos_avg[0]],
                theta=categories_closed,
                name="Rata-rata Positif (Dataset)",
                line={"color": "#DC2626", "width": 2, "dash": "dash"},
            )
        )
        fig.add_trace(
            go.Scatterpolar(
                r=[*neg_avg, neg_avg[0]],
                theta=categories_closed,
                name="Rata-rata Negatif (Dataset)",
                line={"color": "#64748B", "width": 2, "dash": "dot"},
            )
        )

    fig.update_layout(
        title="Profil Gejala Aktif vs Rata-rata Dataset (%)",
        polar={
            "radialaxis": {"visible": True, "range": [0, 100], "ticksuffix": "%"},
            "angularaxis": {"rotation": 90},
        },
        height=320,
        margin=dict(l=80, r=80, t=65, b=55),
        legend={"orientation": "h", "yanchor": "top", "y": -0.15, "xanchor": "center", "x": 0.5},
        showlegend=bool(prevalence),
    )
    st.plotly_chart(
        fig,
        width="stretch",
        alt="Perbandingan profil gejala aktif pasien terhadap rata-rata pasien positif dan negatif",
    )


def _render_risk_banner(pred: int, risk_category: str) -> None:
    """Render banner status risiko dengan warna notifikasi dan keterangan sesuai kategori risiko."""
    status_label = "POSITIF" if pred == 1 else "NEGATIF"
    title = f"TERDETEKSI RISIKO {status_label} (Kategori Risiko: {risk_category})"

    descriptions = {
        ("Tinggi", 1): (
            "Model mengindikasikan pola gejala yang mengarah pada risiko tinggi Diabetes Melitus Tipe 2. "
            "Disarankan segera melakukan pemeriksaan laboratorium konfirmasi."
        ),
        ("Sedang", 1): (
            "Model mendeteksi pola gejala pada kategori risiko sedang (mendekati ambang batas). "
            "Disarankan berkonsultasi dengan tenaga medis dan melakukan pemeriksaan gula darah konfirmasi."
        ),
        ("Sedang", 0): (
            "Prediksi kelas saat ini negatif, namun pola gejala berada pada kategori risiko sedang. "
            "Disarankan tetap memantau gejala yang muncul dan melakukan pemeriksaan gula darah berkala."
        ),
        ("Rendah", 0): (
            "Pola gejala yang dilaporkan saat ini berada pada kategori risiko rendah."
        ),
    }
    body = descriptions.get(
        (risk_category, pred),
        f"Pola gejala yang dilaporkan saat ini berada pada kategori risiko {risk_category.lower()}.",
    )

    alert_config = {
        "Tinggi": (st.error, ":material/error:"),
        "Sedang": (st.warning, ":material/warning:"),
        "Rendah": (st.success, ":material/check_circle:"),
    }
    alert_fn, icon = alert_config.get(risk_category, (st.info, ":material/info:"))
    alert_fn(body, title=title, icon=icon)


def render_diagnosis_result(result: dict[str, Any], metadata: dict[str, Any]) -> None:
    """Tampilkan ringkasan hasil diagnosa lengkap beserta visualisasi."""
    st.divider()
    st.subheader("Hasil Evaluasi Risiko Klinis")

    pred = result["prediction"]
    prob_pos = result["probability_positive"]
    risk_category = result["risk_category"]

    _render_risk_banner(pred, risk_category)

    m1, m2, m3 = st.columns(3)
    m1.metric("Prediksi Kelas", result["label"])
    m2.metric("Probabilitas Positif", f"{prob_pos * 100:.2f}%")
    m3.metric(
        "Jumlah Gejala Aktif",
        f"{result['active_symptom_count']} / {result['total_symptoms']}",
    )

    c_gauge, c_radar = st.columns(2)
    with c_gauge:
        render_risk_gauge(prob_pos, risk_category)
    with c_radar:
        render_symptom_radar(result, metadata)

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


def _render_confusion_matrix_chart(cm: list[list[int]]) -> None:
    """Render Confusion Matrix interaktif menggunakan Plotly Heatmap."""
    labels_x = ["Prediksi Negatif", "Prediksi Positif"]
    labels_y = ["Aktual Negatif", "Aktual Positif"]
    cell_tags = [["TN", "FP"], ["FN", "TP"]]
    text_grid = [
        [f"{cell_tags[r][c]}<br><b>{cm[r][c]}</b>" for c in range(2)]
        for r in range(2)
    ]

    fig = go.Figure(
        go.Heatmap(
            z=cm,
            x=labels_x,
            y=labels_y,
            text=text_grid,
            texttemplate="%{text}",
            textfont={"size": 14},
            colorscale=[[0, "#F1F5F9"], [1, "#0F766E"]],
            showscale=False,
            hovertemplate="%{y} | %{x}: %{z} pasien<extra></extra>",
        )
    )
    fig.update_layout(
        title="Confusion Matrix Data Uji (76 Sampel)",
        yaxis={"autorange": "reversed"},
        height=340,
        margin=dict(l=20, r=20, t=50, b=20),
    )
    st.plotly_chart(
        fig,
        width="stretch",
        alt=f"Confusion matrix data uji: TN={cm[0][0]}, FP={cm[0][1]}, FN={cm[1][0]}, TP={cm[1][1]}",
    )


def _render_symptom_prevalence_chart(prevalence: dict[str, dict[str, float]]) -> None:
    """Render perbandingan prevalensi 14 gejala pada pasien Positif vs Negatif."""
    rows = []
    for col, vals in prevalence.items():
        label = SYMPTOM_BY_COLUMN.get(col, {}).get("label", col)
        rows.append(
            {
                "label": label,
                "positive_pct": vals.get("positive_pct", 0.0),
                "negative_pct": vals.get("negative_pct", 0.0),
            }
        )
    df_prev = pd.DataFrame(rows).sort_values("positive_pct", ascending=True)

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=df_prev["label"],
            x=df_prev["negative_pct"],
            name="Negatif (%)",
            orientation="h",
            marker_color="#94A3B8",
        )
    )
    fig.add_trace(
        go.Bar(
            y=df_prev["label"],
            x=df_prev["positive_pct"],
            name="Positif (%)",
            orientation="h",
            marker_color="#0F766E",
        )
    )
    fig.update_layout(
        title="Prevalensi Gejala: Pasien Positif vs Negatif (%)",
        barmode="group",
        xaxis={"title": "Prevalensi (%)", "range": [0, 100]},
        height=460,
        margin=dict(l=10, r=20, t=50, b=30),
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1},
    )
    st.plotly_chart(
        fig,
        width="stretch",
        alt="Perbandingan prevalensi 14 gejala antara pasien positif dan negatif",
    )


def _render_class_distribution_chart(df_clean: pd.DataFrame) -> None:
    """Render distribusi kelas dataset setelah deduplikasi dengan Plotly."""
    counts = df_clean["class"].value_counts()
    labels = [str(idx) for idx in counts.index]
    values = [int(val) for val in counts.values]
    colors = ["#0F766E" if lbl == "Positive" else "#64748B" for lbl in labels]

    fig = go.Figure(
        go.Bar(
            x=labels,
            y=values,
            text=values,
            textposition="auto",
            marker_color=colors,
        )
    )
    fig.update_layout(
        title="Distribusi Kelas (Setelah Deduplikasi)",
        xaxis_title="Kelas",
        yaxis_title="Jumlah Sampel",
        height=320,
        margin=dict(l=20, r=20, t=50, b=30),
    )
    st.plotly_chart(
        fig,
        width="stretch",
        alt="Distribusi jumlah sampel kelas positif dan negatif setelah deduplikasi",
    )


def _render_age_distribution_chart(df_clean: pd.DataFrame) -> None:
    """Render distribusi usia pasien berdasarkan kelas dengan Plotly."""
    age_dist = df_clean.groupby(["Age", "class"]).size().unstack(fill_value=0).sort_index()
    fig = go.Figure()
    palette = {"Positive": "#0F766E", "Negative": "#64748B"}

    for cls_name in age_dist.columns:
        fig.add_trace(
            go.Scatter(
                x=age_dist.index.tolist(),
                y=age_dist[cls_name].tolist(),
                mode="lines",
                name=str(cls_name),
                fill="tozeroy",
                line={"color": palette.get(str(cls_name), "#0EA5E9"), "width": 2},
            )
        )

    fig.update_layout(
        title="Distribusi Usia Berdasarkan Kelas",
        xaxis_title="Usia (Tahun)",
        yaxis_title="Jumlah Pasien",
        height=320,
        margin=dict(l=20, r=20, t=50, b=30),
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "xanchor": "right", "x": 1},
    )
    st.plotly_chart(
        fig,
        width="stretch",
        alt="Distribusi usia pasien berdasarkan kelas positif dan negatif",
    )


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
        st.dataframe(
            pd.DataFrame(comparison),
            width="stretch",
            hide_index=True,
            alt="Tabel perbandingan metrik evaluasi tiga kandidat model",
        )

    st.markdown("#### Konfigurasi Pipeline & Dataset")
    st.caption(
        f"Dataset UCI Early Stage Diabetes: {stats.get('raw_rows', 520)} baris awal -> "
        f"{stats.get('dedup_rows', 251)} sampel unik ({stats.get('n_train', 175)} train / "
        f"{stats.get('n_test', 76)} test) | scikit-learn {metadata.get('sklearn_version', '-')}"
    )

    cm = metrics.get("confusion_matrix")
    prevalence = metadata.get("symptom_prevalence", {})
    if cm or prevalence:
        st.markdown("#### Visualisasi Evaluasi Model & Prevalensi Gejala")
        c_cm, c_prev = st.columns([1, 1.35])
        with c_cm:
            if cm:
                _render_confusion_matrix_chart(cm)
        with c_prev:
            if prevalence:
                _render_symptom_prevalence_chart(prevalence)

    if df_clean is not None:
        st.markdown("#### Eksplorasi Dataset Terdeduplikasi")
        c1, c2 = st.columns(2)
        with c1:
            _render_class_distribution_chart(df_clean)
        with c2:
            _render_age_distribution_chart(df_clean)
