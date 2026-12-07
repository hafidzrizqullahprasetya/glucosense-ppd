"""Modul formulir kuesioner input gejala klinis pasien.

Pemilik modul: Lilis Puspita Haria
Tanggung jawab UAS:
  - Merancang antarmuka form input 16 fitur klinis (Usia, Jenis Kelamin, 14 Gejala).
  - Menambahkan validasi, preset contoh pasien, dan tombol reset untuk kebutuhan demo.

TODO (Lilis):
  1. Lengkapi teks bantuan (`help=...`) pada setiap pertanyaan gejala agar ramah pengguna awam.
  2. Tambahkan variasi preset uji tambahan (misal kasus borderline / risiko sedang) untuk demo UAS.
  3. Poles tata letak, urutan pertanyaan, atau validasi tambahan pada form kuesioner.
"""

from __future__ import annotations

from typing import Any

import streamlit as st

from src.constants import PRESET_PATIENTS, SYMPTOM_CATALOG

FORM_STATE_KEY = "glucosense_form_values"


def init_form_state() -> None:
    """Inisialisasi state nilai formulir agar tombol preset dan reset bekerja konsisten."""
    if FORM_STATE_KEY not in st.session_state:
        st.session_state[FORM_STATE_KEY] = dict(PRESET_PATIENTS["Kosong"])


def render_preset_controls() -> None:
    """Tampilkan kontrol preset contoh pasien dan tombol reset di sidebar."""
    init_form_state()

    st.subheader("Preset Uji Cepat")
    selected_preset = st.selectbox(
        "Pilih contoh profil pasien:",
        options=list(PRESET_PATIENTS.keys()),
        index=0,
    )

    if st.button("Terapkan Preset", width="stretch"):
        st.session_state[FORM_STATE_KEY] = dict(PRESET_PATIENTS[selected_preset])
        st.rerun()

    if st.button("Reset Formulir", width="stretch"):
        st.session_state[FORM_STATE_KEY] = dict(PRESET_PATIENTS["Kosong"])
        st.rerun()


def render_screening_form() -> tuple[bool, dict[str, Any] | None]:
    """Render form kuesioner 16 fitur klinis dan kembalikan (submitted, raw_input)."""
    init_form_state()
    values = st.session_state[FORM_STATE_KEY]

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
                value=int(values.get("Age", 35)),
                step=1,
                help="Masukkan usia pasien dalam rentang 1 hingga 120 tahun.",
            )
            gender_options = ["Male", "Female"]
            gender_labels = {"Male": "Laki-laki (Male)", "Female": "Perempuan (Female)"}
            current_gender = str(values.get("Gender", "Male"))
            answers["Gender"] = st.selectbox(
                "Jenis Kelamin",
                options=gender_options,
                index=0 if current_gender == "Male" else 1,
                format_func=lambda opt: gender_labels[opt],
            )

            st.markdown(f"#### {groups[0]}")
            for item in grouped_symptoms[groups[0]]:
                col_name = item["column"]
                answers[col_name] = st.radio(
                    item["label"],
                    options=["Ya", "Tidak"],
                    index=0 if values.get(col_name) == "Ya" else 1,
                    horizontal=True,
                    help=item["description"],
                )

        with col2:
            st.markdown(f"#### {groups[1]}")
            for item in grouped_symptoms[groups[1]]:
                col_name = item["column"]
                answers[col_name] = st.radio(
                    item["label"],
                    options=["Ya", "Tidak"],
                    index=0 if values.get(col_name) == "Ya" else 1,
                    horizontal=True,
                    help=item["description"],
                )

        with col3:
            st.markdown(f"#### {groups[2]}")
            for item in grouped_symptoms[groups[2]]:
                col_name = item["column"]
                answers[col_name] = st.radio(
                    item["label"],
                    options=["Ya", "Tidak"],
                    index=0 if values.get(col_name) == "Ya" else 1,
                    horizontal=True,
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
