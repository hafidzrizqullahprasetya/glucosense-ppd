"""Modul edukasi medis gejala diabetes dan rekomendasi tindak lanjut.

Pemilik modul: Muhammad Zidan Alhilali
Tanggung jawab UAS:
  - Mengintegrasikan halaman edukasi medis dan rekomendasi pencegahan/tindak lanjut.
  - Menyiapkan deployment & hosting aplikasi ke Streamlit Community Cloud.

TODO (Zidan):
  1. Perkaya konten edukasi medis (faktor risiko, pola makan, aktivitas fisik, pemeriksaan HbA1c/GDP).
  2. Tambahkan bagian FAQ atau panduan membaca hasil skrining untuk pengguna awam.
  3. Verifikasi `requirements.txt` dan deploy repo ini ke Streamlit Community Cloud (share.streamlit.io).
"""

from __future__ import annotations

from typing import Any

import streamlit as st

from src.constants import SYMPTOM_CATALOG


def render_medical_recommendations(result: dict[str, Any]) -> None:
    """Tampilkan rekomendasi tindak lanjut berdasarkan hasil prediksi."""
    st.markdown("#### Rekomendasi Tindak Lanjut")
    if result["prediction"] == 1:
        st.warning(
            """
            1. **Pemeriksaan Laboratorium Konfirmasi:** Lakukan pengecekan Gula Darah Puasa (GDP),
               Gula Darah 2 Jam Post-Prandial (GD2PP), dan **HbA1c** di fasilitas kesehatan.
            2. **Konsultasi Tenaga Medis:** Bawa daftar gejala yang dialami saat berkonsultasi dengan dokter.
            3. **Langkah Awal Harian:** Batasi minuman/makanan tinggi gula sederhana, cukupi kebutuhan cairan,
               dan pantau perubahan berat badan serta pola buang air kecil.
            """
        )
    else:
        st.info(
            """
            1. **Skrining Berkala:** Tetap lakukan pemeriksaan gula darah rutin minimal setahun sekali,
               terutama jika memiliki riwayat keluarga diabetes.
            2. **Pola Makan Seimbang:** Perbanyak konsumsi serat, sayur, dan batasi karbohidrat olahan.
            3. **Aktivitas Fisik Rutin:** Upayakan olahraga aerobik intensitas sedang minimal 150 menit per minggu.
            """
        )

    st.caption(
        "**Disclaimer Medis:** GlucoSense merupakan alat bantu skrining awal berbasis *machine learning* "
        "untuk keperluan edukasi/akademik dan **bukan pengganti diagnosis dokter**."
    )


def render_education_tab() -> None:
    """Tampilkan halaman ensiklopedia gejala dan panduan pencegahan Diabetes Melitus Tipe 2."""
    st.subheader("Panduan Gejala & Edukasi Diabetes Melitus Tipe 2")
    st.markdown(
        """
        Diabetes Melitus Tipe 2 sering berkembang perlahan tanpa keluhan mencolok pada tahap awal.
        Mengenali gejala klasik sejak dini membantu pasien memperoleh pemeriksaan laboratorium
        dan intervensi gaya hidup sebelum komplikasi muncul.
        """
    )

    st.info(
        "**Gejala Paling Berpengaruh dari Hasil Analisis Model:** "
        "**Poliuria** (sering buang air kecil) dan **Polidipsia** (rasa haus berlebih) merupakan "
        "dua indikator klinis dengan bobot prediksi paling tinggi pada dataset UCI."
    )

    st.markdown("#### Ensiklopedia 14 Gejala Klinis")
    for item in SYMPTOM_CATALOG:
        with st.expander(f"{item['label']} — {item['group']}"):
            st.write(f"**Nama Fitur Dataset:** `{item['column']}`")
            st.write(f"**Penjelasan Klinis:** {item['description']}")

    st.divider()
    st.markdown("#### Panduan Pencegahan Dasar")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            """
            **Pola Makan**
            - Batasi gula tambahan & minuman manis.
            - Utamakan karbohidrat kompleks dan serat.
            - Jaga porsi makan tetap teratur.
            """
        )
    with col2:
        st.markdown(
            """
            **Aktivitas Fisik**
            - Minimal 150 menit aktivitas sedang per minggu.
            - Kurangi duduk terlalu lama tanpa jeda gerak.
            - Pertahankan berat badan ideal.
            """
        )
    with col3:
        st.markdown(
            """
            **Pemantauan Rutin**
            - Cek Gula Darah Puasa (GDP) secara berkala.
            - Lakukan tes HbA1c jika muncul gejala klasik.
            - Konsultasi dokter bila gejala menetap.
            """
        )
