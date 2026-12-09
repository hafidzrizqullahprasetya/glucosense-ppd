"""Modul formulir kuesioner input gejala klinis pasien."""

from __future__ import annotations

from typing import Any

import streamlit as st

from src.constants import PRESET_PATIENTS, SYMPTOM_CATALOG

FORM_STATE_KEY = "glucosense_form_values"
WIDGET_PREFIX = "glucosense_input_"
PRESET_KEY = "glucosense_selected_preset"


def widget_key(column: str) -> str:
    """Menghasilkan key unik untuk setiap komponen input."""
    return f"{WIDGET_PREFIX}{column}"


def init_form_state() -> None:
    """Inisialisasi state formulir dan widget."""
    if FORM_STATE_KEY not in st.session_state:
        st.session_state[FORM_STATE_KEY] = dict(PRESET_PATIENTS["Kosong"])

    values = st.session_state[FORM_STATE_KEY]

    for column, value in values.items():
        key = widget_key(column)
        if key not in st.session_state:
            st.session_state[key] = value


def apply_selected_preset() -> None:
    """Menerapkan preset melalui callback sebelum form dirender."""
    selected = st.session_state[PRESET_KEY]
    values = dict(PRESET_PATIENTS[selected])

    st.session_state[FORM_STATE_KEY] = values

    for column, value in values.items():
        st.session_state[widget_key(column)] = value


def reset_form() -> None:
    """Mengembalikan seluruh isian form dan pilihan preset ke kondisi kosong."""
    values = dict(PRESET_PATIENTS["Kosong"])

    st.session_state[FORM_STATE_KEY] = values
    st.session_state[PRESET_KEY] = "Kosong"

    for column, value in values.items():
        st.session_state[widget_key(column)] = value


def render_preset_controls() -> None:
    """Menampilkan preset pasien dan tombol reset di sidebar."""
    init_form_state()

    st.subheader("Preset Uji Cepat")
    st.caption("Muat contoh profil pasien untuk simulasi dan demonstrasi singkat.")

    if PRESET_KEY not in st.session_state:
        st.session_state[PRESET_KEY] = "Kosong"

    preset_display = {
        "Kosong": "Kosong (Default)",
        "Risiko Tinggi (Contoh Positif)": "Risiko Tinggi (Positif)",
        "Risiko Sedang (Contoh Borderline)": "Risiko Sedang (Borderline)",
        "Risiko Rendah (Contoh Negatif)": "Risiko Rendah (Negatif)",
    }

    st.selectbox(
        "Pilih contoh profil pasien:",
        options=list(PRESET_PATIENTS.keys()),
        format_func=lambda opt: preset_display.get(opt, opt),
        key=PRESET_KEY,
    )

    st.button(
        "Terapkan Preset",
        width="stretch",
        on_click=apply_selected_preset,
    )

    st.button(
        "Reset Formulir",
        width="stretch",
        on_click=reset_form,
    )


def render_screening_form() -> tuple[bool, dict[str, Any] | None]:
    """Render form kuesioner 16 fitur klinis tanpa kartu bersarang."""
    init_form_state()

    st.subheader("Formulir Skrining Gejala Klinis")
    st.caption(
        "Isi data demografis dan pilih Ya atau Tidak untuk setiap gejala klinis yang dialami saat ini."
    )

    groups = [
        "Gejala Osmotik (Trias)",
        "Gejala Sistemik & Energi",
        "Kondisi Fisik & Komplikasi",
    ]

    grouped_symptoms = {
        group: [item for item in SYMPTOM_CATALOG if item["group"] == group]
        for group in groups
    }

    with st.form("form_skrining_glucosense", border=False):
        answers: dict[str, Any] = {}

        # Baris 1: Data Demografis (lebar penuh, 2 kolom seimbang)
        with st.container(border=True):
            st.markdown('<div class="gs-section-head">Data Demografis Pasien</div>', unsafe_allow_html=True)
            demo_col1, demo_col2 = st.columns(2, gap="medium")
            with demo_col1:
                answers["Age"] = st.number_input(
                    "Usia Pasien (Tahun)",
                    min_value=1,
                    max_value=120,
                    step=1,
                    key=widget_key("Age"),
                    help="Masukkan usia pasien dalam rentang 1 hingga 120 tahun.",
                )
            with demo_col2:
                gender_labels = {
                    "Male": "Laki-laki (Male)",
                    "Female": "Perempuan (Female)",
                }
                answers["Gender"] = st.selectbox(
                    "Jenis Kelamin",
                    options=["Male", "Female"],
                    format_func=lambda opt: gender_labels[opt],
                    key=widget_key("Gender"),
                )

        # Baris 2: Tiga kelompok gejala sejajar dengan tinggi seragam
        col1, col2, col3 = st.columns(3, gap="medium")

        with col1:
            with st.container(border=True):
                st.markdown(f'<div class="gs-section-head">{groups[0]}</div>', unsafe_allow_html=True)

                for item in grouped_symptoms[groups[0]]:
                    column = item["column"]

                    answers[column] = st.radio(
                        item["label"],
                        options=["Ya", "Tidak"],
                        horizontal=True,
                        key=widget_key(column),
                        help=item["description"],
                    )

                st.markdown(
                    '<div class="gs-trias-note">'
                    "<strong>Catatan klinis:</strong> Poliuria dan Polidipsia adalah dua "
                    "indikator dengan kontribusi prediksi paling dominan pada dataset UCI "
                    "(prevalensi 73,4% dan 69,4% pada pasien positif)."
                    "</div>",
                    unsafe_allow_html=True,
                )

        with col2:
            with st.container(border=True):
                st.markdown(f'<div class="gs-section-head">{groups[1]}</div>', unsafe_allow_html=True)

                for item in grouped_symptoms[groups[1]]:
                    column = item["column"]

                    answers[column] = st.radio(
                        item["label"],
                        options=["Ya", "Tidak"],
                        horizontal=True,
                        key=widget_key(column),
                        help=item["description"],
                    )

        with col3:
            with st.container(border=True):
                st.markdown(f'<div class="gs-section-head">{groups[2]}</div>', unsafe_allow_html=True)

                for item in grouped_symptoms[groups[2]]:
                    column = item["column"]

                    answers[column] = st.radio(
                        item["label"],
                        options=["Ya", "Tidak"],
                        horizontal=True,
                        key=widget_key(column),
                        help=item["description"],
                    )

        submitted = st.form_submit_button(
            "Jalankan Analisis Prediksi Risiko",
            width="stretch",
            type="primary",
        )

    if submitted:
        st.session_state[FORM_STATE_KEY] = dict(answers)
        return True, answers

    return False, None
