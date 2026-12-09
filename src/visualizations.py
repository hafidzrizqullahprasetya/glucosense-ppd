"""Modul visualisasi hasil diagnosa dan ringkasan performa model.

Pemilik modul: Aurell Achmad Madina Hartama
Tanggung jawab UAS:
  - Membuat visualisasi hasil diagnosa (Risk Meter Gauge Chart & Radar Chart profil gejala).
  - Menyajikan grafik dashboard evaluasi model dan eksplorasi dataset pada tab Info Model & Data.
"""

from __future__ import annotations

from html import escape
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.constants import SYMPTOM_BY_COLUMN, SYMPTOM_CATALOG

PLOTLY_FONT = {"family": "Plus Jakarta Sans, -apple-system, sans-serif", "color": "#0F1F1C"}
PLOTLY_CONFIG = {"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]}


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
    prob_pct = round(probability_positive * 100, 2)
    category = _resolve_risk_category(probability_positive, risk_category)
    bar_colors = {
        "Rendah": "#15803D",
        "Sedang": "#D97706",
        "Tinggi": "#B91C1C",
    }

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=prob_pct,
            domain={"x": [0.0, 1.0], "y": [0.0, 0.80]},
            number={
                "suffix": "%",
                "valueformat": ".2f",
                "font": {"size": 34, "family": "IBM Plex Mono, monospace", "color": "#0F1F1C"},
            },
            title={
                "text": (
                    "Skor Risiko Diabetes<br>"
                    f"<span style='font-size:12px;color:#445A55'>Kategori: {category} (Ambang Keputusan: 50%)</span>"
                ),
                "font": {"size": 15, "family": "Plus Jakarta Sans, sans-serif", "color": "#0F1F1C"},
            },
            gauge={
                "axis": {
                    "range": [0, 100],
                    "tickmode": "array",
                    "tickvals": [0, 35, 50, 65, 100],
                    "ticktext": ["0%", "35%", "50%", "65%", "100%"],
                    "tickfont": {"size": 11, "color": "#445A55"},
                },
                "bar": {"color": bar_colors[category], "thickness": 0.32},
                "bgcolor": "#FFFFFF",
                "borderwidth": 1,
                "bordercolor": "#DCE5E2",
                "steps": [
                    {"range": [0, 35], "color": "#DCFCE7"},
                    {"range": [35, 65], "color": "#FEF3C7"},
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
    fig.update_layout(
        font=PLOTLY_FONT,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=330,
        margin=dict(l=35, r=35, t=78, b=10),
    )
    st.plotly_chart(
        fig,
        width="stretch",
        config=PLOTLY_CONFIG,
        alt=f"Skor risiko diabetes sebesar {prob_pct:.2f}% dengan kategori {category}",
    )
    st.caption("Zona risiko: Rendah (<35%), Sedang (35 sampai 64,9%), Tinggi (65% atau lebih).")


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


def _format_radar_axis_label(group_name: str) -> str:
    """Format label kategori radar menjadi dua baris agar tidak terpotong di layar sempit."""
    replacements = {
        "Gejala Osmotik (Trias)": "Gejala Osmotik<br>(Trias)",
        "Gejala Sistemik & Energi": "Gejala Sistemik<br>& Energi",
        "Kondisi Fisik & Komplikasi": "Kondisi Fisik<br>& Komplikasi",
    }
    return replacements.get(group_name, group_name)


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

    display_labels = [_format_radar_axis_label(cat) for cat in categories]
    categories_closed = [*display_labels, display_labels[0]]
    values_closed = [*values, values[0]]

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=values_closed,
            theta=categories_closed,
            fill="toself",
            fillcolor="rgba(11, 110, 102, 0.20)",
            name="Profil Pasien",
            line={"color": "#0B6E66", "width": 2.5},
        )
    )

    prevalence = (metadata or {}).get("symptom_prevalence", {})
    if prevalence:
        pos_avg, neg_avg = _compute_group_prevalence(categories, prevalence)
        fig.add_trace(
            go.Scatterpolar(
                r=[*pos_avg, pos_avg[0]],
                theta=categories_closed,
                name="Rata-rata Positif",
                line={"color": "#B91C1C", "width": 2, "dash": "dash"},
            )
        )
        fig.add_trace(
            go.Scatterpolar(
                r=[*neg_avg, neg_avg[0]],
                theta=categories_closed,
                name="Rata-rata Negatif",
                line={"color": "#64748B", "width": 2, "dash": "dot"},
            )
        )

    fig.update_layout(
        title={
            "text": "Profil Gejala Aktif vs Rata-rata Dataset (%)",
            "font": {"size": 15},
            "y": 0.96,
            "x": 0.5,
            "xanchor": "center",
        },
        font=PLOTLY_FONT,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        polar={
            "domain": {"y": [0.10, 0.76]},
            "bgcolor": "rgba(255,255,255,0.75)",
            "radialaxis": {
                "visible": True,
                "range": [0, 100],
                "tickvals": [0, 50, 100],
                "ticktext": ["0%", "50%", "100%"],
                "angle": 30,
                "tickangle": 0,
                "gridcolor": "#DCE5E2",
                "tickfont": {"size": 10, "color": "#445A55"},
            },
            "angularaxis": {
                "rotation": 90,
                "gridcolor": "#DCE5E2",
                "tickfont": {"size": 11, "color": "#0F1F1C"},
            },
        },
        height=330,
        margin=dict(l=90, r=90, t=58, b=32),
        legend={
            "orientation": "h",
            "yanchor": "top",
            "y": 0.02,
            "xanchor": "center",
            "x": 0.5,
            "font": {"size": 11},
        },
        showlegend=bool(prevalence),
    )
    st.plotly_chart(
        fig,
        width="stretch",
        config=PLOTLY_CONFIG,
        alt="Perbandingan profil gejala aktif pasien terhadap rata-rata pasien positif dan negatif",
    )
    st.caption("Hijau: profil pasien saat ini; merah putus: rata-rata positif dataset; abu titik: rata-rata negatif.")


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
    """Tampilkan ringkasan hasil diagnosa lengkap beserta visualisasi dan kontribusi gejala."""
    st.divider()
    st.subheader("Hasil Evaluasi Risiko Klinis")

    pred = result["prediction"]
    prob_pos = result["probability_positive"]
    risk_category = result["risk_category"]

    _render_risk_banner(pred, risk_category)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Prediksi Kelas", result["label"])
    m2.metric("Probabilitas Positif", f"{prob_pos * 100:.2f}%")
    m3.metric(
        "Jumlah Gejala Aktif",
        f"{result['active_symptom_count']} / {result['total_symptoms']}",
    )
    latency = result.get("inference_time_ms")
    m4.metric("Waktu Inferensi", f"{latency:.1f} ms" if latency is not None else "-")

    c_gauge, c_radar = st.columns(2, gap="medium")
    with c_gauge:
        with st.container(border=True):
            render_risk_gauge(prob_pos, risk_category)
    with c_radar:
        with st.container(border=True):
            render_symptom_radar(result, metadata)

    with st.expander("Rincian Gejala Aktif & Kontribusi terhadap Skor Risiko", expanded=True):
        active = result["active_symptoms"]
        if not active:
            st.info("Tidak ada gejala klinis positif yang dilaporkan pada skrining ini.")
        else:
            prevalence = metadata.get("symptom_prevalence", {})
            impacts = result.get("symptom_impacts", [])
            if impacts:
                st.caption(
                    "Diurutkan berdasarkan estimasi kontribusi marginal tiap gejala terhadap "
                    "probabilitas risiko positif pasien saat ini (analisis counterfactual)."
                )
                rows_html = []
                for item in impacts:
                    col = item["column"]
                    prev_pos = prevalence.get(col, {}).get("positive_pct")
                    prev_text = (
                        f"Muncul pada {prev_pos:.1f}% pasien positif di dataset"
                        if prev_pos is not None
                        else item["group"]
                    )
                    delta_pct = item["delta_pct"]
                    badge_cls = "gs-driver-delta--pos" if delta_pct > 0 else "gs-driver-delta--neutral"
                    sign = "+" if delta_pct > 0 else ""
                    rows_html.append(
                        f'<div class="gs-driver-row">'
                        f'  <div><strong>{escape(item["label"])}</strong>'
                        f'  <div class="gs-driver-meta">{escape(prev_text)}</div></div>'
                        f'  <span class="gs-driver-delta {badge_cls}">{sign}{delta_pct:.2f}%</span>'
                        f"</div>"
                    )
                st.markdown("".join(rows_html), unsafe_allow_html=True)
            else:
                for item in active:
                    prev_pos = prevalence.get(item["column"], {}).get("positive_pct")
                    suffix = (
                        f" *(muncul pada {prev_pos:.1f}% pasien positif di dataset)*"
                        if prev_pos is not None
                        else ""
                    )
                    st.markdown(f"- **{item['label']}**{suffix}")


def _render_confusion_matrix_chart(cm: list[list[int]]) -> None:
    """Render Confusion Matrix interaktif dengan kontras teks WCAG AA per sel."""
    labels_x = ["Prediksi Negatif", "Prediksi Positif"]
    labels_y = ["Aktual Negatif", "Aktual Positif"]
    cell_tags = [["TN", "FP"], ["FN", "TP"]]
    max_val = max(max(row) for row in cm) or 1

    annotations = []
    for r in range(2):
        for c in range(2):
            val = cm[r][c]
            text_color = "#FFFFFF" if val >= max_val * 0.5 else "#0F1F1C"
            annotations.append(
                {
                    "x": labels_x[c],
                    "y": labels_y[r],
                    "text": f"{cell_tags[r][c]}<br><b>{val}</b>",
                    "showarrow": False,
                    "font": {
                        "size": 15,
                        "family": "IBM Plex Mono, monospace",
                        "color": text_color,
                    },
                }
            )

    fig = go.Figure(
        go.Heatmap(
            z=cm,
            x=labels_x,
            y=labels_y,
            colorscale=[[0, "#EEF4F2"], [1, "#0B6E66"]],
            showscale=False,
            hovertemplate="%{y} | %{x}: %{z} pasien<extra></extra>",
        )
    )
    fig.update_layout(
        title={"text": "Confusion Matrix Data Uji (76 Sampel)", "font": {"size": 15}, "y": 0.96},
        font=PLOTLY_FONT,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        annotations=annotations,
        yaxis={"autorange": "reversed"},
        height=460,
        margin=dict(l=20, r=20, t=64, b=30),
    )
    st.plotly_chart(
        fig,
        width="stretch",
        config=PLOTLY_CONFIG,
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
            marker_color="#0B6E66",
        )
    )
    fig.update_layout(
        title={"text": "Prevalensi Gejala: Pasien Positif vs Negatif (%)", "font": {"size": 15}, "y": 0.97},
        font=PLOTLY_FONT,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        barmode="group",
        xaxis={"title": "Prevalensi (%)", "range": [0, 100], "gridcolor": "#E2EAE7"},
        yaxis={"tickfont": {"size": 11}},
        height=460,
        margin=dict(l=10, r=20, t=64, b=52),
        legend={
            "orientation": "h",
            "yanchor": "top",
            "y": -0.14,
            "xanchor": "center",
            "x": 0.5,
            "font": {"size": 11},
        },
    )
    st.plotly_chart(
        fig,
        width="stretch",
        config=PLOTLY_CONFIG,
        alt="Perbandingan prevalensi 14 gejala antara pasien positif dan negatif",
    )


def _render_class_distribution_chart(df_clean: pd.DataFrame) -> None:
    """Render distribusi kelas dataset setelah deduplikasi dengan Plotly."""
    counts = df_clean["class"].value_counts()
    labels = [str(idx) for idx in counts.index]
    values = [int(val) for val in counts.values]
    colors = ["#0B6E66" if lbl == "Positive" else "#64748B" for lbl in labels]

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
        title={"text": "Distribusi Kelas (Setelah Deduplikasi)", "font": {"size": 15}},
        font=PLOTLY_FONT,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis_title="Kelas",
        yaxis={"title": "Jumlah Sampel", "gridcolor": "#E2EAE7"},
        height=320,
        margin=dict(l=20, r=20, t=54, b=30),
    )
    st.plotly_chart(
        fig,
        width="stretch",
        config=PLOTLY_CONFIG,
        alt="Distribusi jumlah sampel kelas positif dan negatif setelah deduplikasi",
    )


def _render_age_distribution_chart(df_clean: pd.DataFrame) -> None:
    """Render distribusi usia pasien berdasarkan kelas dengan Plotly."""
    age_dist = df_clean.groupby(["Age", "class"]).size().unstack(fill_value=0).sort_index()
    fig = go.Figure()
    palette = {"Positive": "#0B6E66", "Negative": "#64748B"}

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
        title={"text": "Distribusi Usia Berdasarkan Kelas", "font": {"size": 15}},
        font=PLOTLY_FONT,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis={"title": "Usia (Tahun)", "gridcolor": "#E2EAE7"},
        yaxis={"title": "Jumlah Pasien", "gridcolor": "#E2EAE7"},
        height=330,
        margin=dict(l=20, r=20, t=54, b=58),
        legend={
            "orientation": "h",
            "yanchor": "top",
            "y": -0.22,
            "xanchor": "center",
            "x": 0.5,
            "font": {"size": 11},
        },
    )
    st.plotly_chart(
        fig,
        width="stretch",
        config=PLOTLY_CONFIG,
        alt="Distribusi usia pasien berdasarkan kelas positif dan negatif",
    )


def _format_comparison_df(rows: list[dict[str, Any]]) -> pd.DataFrame:
    """Format tabel kandidat model dengan label ringkas agar tidak terpotong."""
    formatted = []
    for row in rows:
        formatted.append(
            {
                "Model": row.get("model", "-"),
                "CV F1": f"{row.get('cv_f1', 0) * 100:.2f}%",
                "Akurasi": f"{row.get('test_accuracy', 0) * 100:.2f}%",
                "Presisi": f"{row.get('test_precision', 0) * 100:.2f}%",
                "Recall (+)": f"{row.get('test_recall', 0) * 100:.2f}%",
                "Recall (-)": f"{row.get('test_recall_negative', 0) * 100:.2f}%",
                "F1-Score": f"{row.get('test_f1', 0) * 100:.2f}%",
                "ROC-AUC": f"{row.get('test_roc_auc', 0):.4f}",
            }
        )
    return pd.DataFrame(formatted)


def _format_balancing_df(rows: list[dict[str, Any]]) -> pd.DataFrame:
    """Format tabel audit balancing dengan kolom ringkas agar seluruh kolom terbaca penuh."""
    formatted = []
    for row in rows:
        formatted.append(
            {
                "Strategi": row.get("strategy", "-"),
                "CV F1": f"{row.get('cv_f1', 0) * 100:.2f}%",
                "Akurasi": f"{row.get('test_accuracy', 0) * 100:.2f}%",
                "Recall (+)": f"{row.get('test_recall_positive', 0) * 100:.2f}%",
                "Recall (-)": f"{row.get('test_recall_negative', 0) * 100:.2f}%",
                "F1-Score": f"{row.get('test_f1', 0) * 100:.2f}%",
                "ROC-AUC": f"{row.get('test_roc_auc', 0):.4f}",
                "FN": int(row.get("false_negatives", 0)),
                "FP": int(row.get("false_positives", 0)),
            }
        )
    return pd.DataFrame(formatted)


def render_model_and_data_overview(
    metadata: dict[str, Any],
    df_clean: pd.DataFrame | None,
) -> None:
    """Tampilkan ringkasan performa model, audit balancing, dan eksplorasi dataset pada Tab 2."""
    metrics = metadata.get("metrics", {})
    stats = metadata.get("dataset_stats", {})

    st.subheader("Evaluasi Data Uji & Audit Pipeline")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Test Accuracy", f"{metrics.get('test_accuracy', 0) * 100:.2f}%")
    k2.metric("Test Precision", f"{metrics.get('test_precision', 0) * 100:.2f}%")
    k3.metric("Test Recall (Positif)", f"{metrics.get('test_recall', 0) * 100:.2f}%")
    k4.metric("Test Recall (Negatif)", f"{metrics.get('test_recall_negative', 0) * 100:.2f}%")

    comparison = metadata.get("model_comparison", [])
    if comparison:
        with st.container(border=True):
            st.markdown("#### Perbandingan Kandidat Model")
            st.dataframe(
                _format_comparison_df(comparison),
                width="stretch",
                hide_index=True,
                alt="Tabel perbandingan metrik evaluasi tiga kandidat model",
            )

    balancing = metadata.get("balancing_comparison", [])
    if balancing:
        with st.container(border=True):
            st.markdown("#### Audit Penanganan Imbalanced Dataset (Khusus Data Latih)")
            st.dataframe(
                _format_balancing_df(balancing),
                width="stretch",
                hide_index=True,
                alt="Tabel audit penanganan kelas tidak seimbang pada data latih",
            )
            if metadata.get("balancing_note"):
                st.caption(metadata["balancing_note"])

    st.caption(
        f"Dataset UCI Early Stage Diabetes: {stats.get('raw_rows', 520)} baris awal menjadi "
        f"{stats.get('dedup_rows', 251)} sampel unik ({stats.get('n_train', 175)} train / "
        f"{stats.get('n_test', 76)} test) | scikit-learn {metadata.get('sklearn_version', '-')}"
    )

    cm = metrics.get("confusion_matrix")
    prevalence = metadata.get("symptom_prevalence", {})
    if cm or prevalence:
        st.markdown("#### Visualisasi Evaluasi Model & Prevalensi Gejala")
        c_cm, c_prev = st.columns([1, 1.35], gap="medium")
        with c_cm:
            if cm:
                with st.container(border=True):
                    _render_confusion_matrix_chart(cm)
        with c_prev:
            if prevalence:
                with st.container(border=True):
                    _render_symptom_prevalence_chart(prevalence)

    if df_clean is not None:
        st.markdown("#### Eksplorasi Dataset Terdeduplikasi")
        c1, c2 = st.columns(2, gap="medium")
        with c1:
            with st.container(border=True):
                _render_class_distribution_chart(df_clean)
        with c2:
            with st.container(border=True):
                _render_age_distribution_chart(df_clean)
