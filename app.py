"""GlucoSense: Aplikasi Web Deteksi Dini Risiko Diabetes Melitus Tipe 2.

UAS Praktikum Penambangan Data (SVPL261503) — Kelompok 3 (PL5A1), TRPL SV UGM.
Anggota:
  1. Lilis Puspita Haria             -> src/form.py
  2. Aurell Achmad Madina Hartama    -> src/visualizations.py
  3. Hafidz Rizqullah Prasetya       -> train_model.py, src/inference.py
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
)
from src.visualizations import render_diagnosis_result, render_model_and_data_overview

st.set_page_config(
    page_title="GlucoSense — Deteksi Dini Risiko Diabetes",
    page_icon="🩸",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main() -> None:
    model, metadata = get_model_and_metadata()
    df_clean = get_deduplicated_dataset()
    metrics = metadata.get("metrics", {})

    with st.sidebar:
        st.title("GlucoSense")
        st.markdown(
            """
            **Deteksi Dini Risiko Diabetes Melitus Tipe 2**  
            *UAS Praktikum Penambangan Data — Kelompok 3*  
            D.4 Teknologi Rekayasa Perangkat Lunak, SV UGM
            """
        )
        st.divider()

        render_preset_controls()

        st.divider()
        st.markdown(
            f"""
            **Informasi Model Terpasang:**
            - Algoritma: `{metadata.get('model_name', 'SVM (RBF)')}`
            - CV F1-Score: `{metrics.get('cv_f1', 0) * 100:.2f}%`
            - Test Accuracy: `{metrics.get('test_accuracy', 0) * 100:.2f}%`
            - Test F1-Score: `{metrics.get('test_f1', 0) * 100:.2f}%`
            - Test ROC-AUC: `{metrics.get('test_roc_auc', 0):.4f}`
            """
        )

    st.title("GlucoSense: Skrining Dini Risiko Diabetes Melitus Tipe 2")
    st.markdown(
        "Aplikasi web berbasis **Streamlit** yang men-deploy pipeline *machine learning* "
        "**StandardScaler + SVM (RBF)** hasil evaluasi UTS untuk memprediksi risiko diabetes "
        "secara *real-time* berdasarkan 16 fitur demografis dan gejala klinis awal."
    )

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
            with st.spinner("Menjalankan inferensi model SVM..."):
                result = predict_diabetes_risk(raw_input, model=model, metadata=metadata)
            render_diagnosis_result(result, metadata)
            render_medical_recommendations(result)

    with tab_model:
        render_model_and_data_overview(metadata, df_clean)

    with tab_education:
        render_education_tab()


if __name__ == "__main__":
    main()
