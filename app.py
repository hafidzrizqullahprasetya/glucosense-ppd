"""GlucoSense: Aplikasi Web Deteksi Dini Risiko Diabetes Melitus Tipe 2.

UAS Praktikum Penambangan Data (SVPL261503), Kelompok 3 (PL5A1), TRPL SV UGM.
Anggota:
  1. Lilis Puspita Haria             -> src/form.py
  2. Aurell Achmad Madina Hartama    -> src/visualizations.py
  3. Hafidz Rizqullah Prasetya       -> train_model.py, src/inference.py, src/theme.py
  4. Muhammad Zidan Alhilali         -> src/education.py, deployment Streamlit Cloud
"""

from __future__ import annotations

import streamlit as st

from src.education import render_education_tab, render_medical_recommendations
from src.form import render_preset_controls, render_screening_form
from src.inference import (
    get_deduplicated_dataset,
    get_model_and_metadata,
    predict_diabetes_risk,
    verify_artifact_integrity,
)
from src.theme import BRAND_LOGO_SVG, inject_clinical_theme
from src.visualizations import render_diagnosis_result, render_model_and_data_overview

st.set_page_config(
    page_title="GlucoSense: Deteksi Dini Risiko Diabetes",
    page_icon=":material/monitor_heart:",
    layout="wide",
    initial_sidebar_state="auto",
)


def _render_sidebar(metadata: dict, integrity: dict) -> None:
    """Render sidebar berisi identitas aplikasi, preset uji cepat, dan status integritas pipeline."""
    stats = metadata.get("dataset_stats", {})
    artifact = metadata.get("artifact_info", {})
    scaler_seen = integrity.get("scaler_n_samples_seen", stats.get("n_train", 175))
    sha_short = str(artifact.get("sha256", ""))[:10] or "-"
    size_kb = artifact.get("size_kb")
    size_text = f"{size_kb:.1f} KB" if size_kb is not None else "-"
    integrity_ok = bool(integrity.get("ok"))
    integrity_dot_cls = "gs-integrity-dot" if integrity_ok else "gs-integrity-dot gs-integrity-dot--warn"
    integrity_text = (
        f"Bebas data leakage ({scaler_seen} sampel latih)"
        if integrity_ok
        else "Perlu pemeriksaan ulang integritas artefak"
    )

    with st.sidebar:
        st.markdown(
            f"""
            <div class="gs-sidebar-brand">
              {BRAND_LOGO_SVG}
              <div>
                <div class="gs-sidebar-brand-title">GlucoSense</div>
                <div class="gs-sidebar-brand-sub">Kelompok 3, D.4 TRPL SV UGM</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.divider()

        render_preset_controls()

        st.divider()
        st.markdown(
            f"""
            <div class="gs-sidebar-card">
              <div class="gs-sidebar-card-title">Status Artefak Pipeline</div>
              <div class="gs-spec-row">
                <span class="gs-spec-label">Format</span>
                <span class="gs-spec-val">Pipeline .joblib</span>
              </div>
              <div class="gs-spec-row">
                <span class="gs-spec-label">Ukuran Model</span>
                <span class="gs-spec-val">{size_text}</span>
              </div>
              <div class="gs-spec-row">
                <span class="gs-spec-label">scikit-learn</span>
                <span class="gs-spec-val">{metadata.get('sklearn_version', '-')}</span>
              </div>
              <div class="gs-spec-row">
                <span class="gs-spec-label">SHA-256</span>
                <span class="gs-spec-val">{sha_short}</span>
              </div>
              <div class="gs-integrity-row">
                <span class="{integrity_dot_cls}" aria-hidden="true"></span>
                <span>{integrity_text}</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _render_hero_header(metadata: dict) -> None:
    """Render header klinis utama dengan ringkasan fakta pipeline terukur."""
    metrics = metadata.get("metrics", {})
    stats = metadata.get("dataset_stats", {})

    st.markdown(
        f"""
        <section class="gs-hero">
          <h1 class="gs-hero-title">GlucoSense: Skrining Dini Risiko Diabetes Melitus Tipe 2</h1>
          <p class="gs-hero-desc">
            Alat bantu penapisan awal berbasis pipeline <strong>StandardScaler + SVM (RBF)</strong>
            dari 16 fitur demografis dan gejala klinis untuk memetakan tingkat risiko secara
            transparan sebelum pemeriksaan laboratorium konfirmasi.
          </p>
          <div class="gs-hero-meta">
            <div class="gs-meta-item">
              <span class="gs-meta-label">Model Aktif</span>
              <span class="gs-meta-value">{metadata.get('model_name', 'SVM (RBF)')}</span>
            </div>
            <div class="gs-meta-item">
              <span class="gs-meta-label">CV F1 (5-Fold)</span>
              <span class="gs-meta-value">{metrics.get('cv_f1', 0) * 100:.2f}%</span>
            </div>
            <div class="gs-meta-item">
              <span class="gs-meta-label">Test F1 / ROC-AUC</span>
              <span class="gs-meta-value">{metrics.get('test_f1', 0) * 100:.2f}% / {metrics.get('test_roc_auc', 0):.4f}</span>
            </div>
            <div class="gs-meta-item">
              <span class="gs-meta-label">Sampel Unik (Latih / Uji)</span>
              <span class="gs-meta-value">{stats.get('dedup_rows', 251)} ({stats.get('n_train', 175)} / {stats.get('n_test', 76)})</span>
            </div>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    inject_clinical_theme()

    try:
        model, metadata = get_model_and_metadata()
    except (FileNotFoundError, ValueError) as exc:
        st.error(f"Gagal memuat artefak model GlucoSense: {exc}")
        st.stop()

    integrity = verify_artifact_integrity(model=model, metadata=metadata)
    df_clean = get_deduplicated_dataset()

    _render_sidebar(metadata, integrity)
    _render_hero_header(metadata)

    tab_screening, tab_model, tab_education = st.tabs(
        [
            "Skrining Klinis",
            "Info Model & Data",
            "Edukasi & Pencegahan",
        ]
    )

    with tab_screening:
        submitted, raw_input = render_screening_form()
        if submitted and raw_input is not None:
            try:
                with st.spinner("Menjalankan inferensi pipeline SVM dan menghitung kontribusi gejala..."):
                    result = predict_diabetes_risk(raw_input, model=model, metadata=metadata)
            except ValueError as exc:
                st.error(f"Input skrining tidak valid: {exc}")
            else:
                st.markdown('<div class="gs-result-anchor">', unsafe_allow_html=True)
                render_diagnosis_result(result, metadata)
                render_medical_recommendations(result)
                st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.markdown(
                """
                <div class="gs-empty-state">
                  <p class="gs-empty-title">Belum ada hasil analisis yang ditampilkan</p>
                  <p class="gs-empty-body">
                    Lengkapi usia, jenis kelamin, dan 14 gejala klinis pada formulir di atas, atau gunakan
                    <strong>Preset Uji Cepat</strong> di panel samping, lalu tekan
                    <strong>Jalankan Analisis Prediksi Risiko</strong> untuk melihat skor risiko,
                    profil gejala, dan rekomendasi tindak lanjut.
                  </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with tab_model:
        render_model_and_data_overview(metadata, df_clean)

    with tab_education:
        render_education_tab()


if __name__ == "__main__":
    main()
