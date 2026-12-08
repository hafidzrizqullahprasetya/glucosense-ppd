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
    """Mengembalikan form ke kondisi kosong."""
    values = dict(PRESET_PATIENTS["Kosong"])

    st.session_state[FORM_STATE_KEY] = values

    for column, value in values.items():
        st.session_state[widget_key(column)] = value


def render_preset_controls() -> None:
    """Menampilkan preset pasien dan tombol reset."""
    init_form_state()

    st.subheader("Preset Uji Cepat")

    if PRESET_KEY not in st.session_state:
        st.session_state[PRESET_KEY] = "Kosong"

    st.selectbox(
        "Pilih contoh profil pasien:",
        options=list(PRESET_PATIENTS.keys()),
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
    """Render form kuesioner 16 fitur klinis."""
    init_form_state()

    st.subheader("Formulir Skrining Gejala Klinis")
    st.caption(
        "Isi data demografis dan pilih Ya/Tidak untuk setiap gejala klinis yang dialami."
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

    with st.form("form_skrining_glucosense"):
        col1, col2, col3 = st.columns(3)
        answers: dict[str, Any] = {}

        with col1:
            st.markdown("#### Data Demografis")

            answers["Age"] = st.number_input(
                "Usia Pasien (Tahun)",
                min_value=1,
                max_value=120,
                step=1,
                key=widget_key("Age"),
                help="Masukkan usia pasien dalam rentang 1 hingga 120 tahun.",
            )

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

            st.markdown(f"#### {groups[0]}")

            for item in grouped_symptoms[groups[0]]:
                column = item["column"]

                answers[column] = st.radio(
                    item["label"],
                    options=["Ya", "Tidak"],
                    horizontal=True,
                    key=widget_key(column),
                    help=item["description"],
                )

        with col2:
            st.markdown(f"#### {groups[1]}")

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
            st.markdown(f"#### {groups[2]}")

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
