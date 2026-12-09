"""Modul edukasi medis gejala diabetes dan rekomendasi tindak lanjut.

Pemilik modul: Muhammad Zidan Alhilali
Tanggung jawab UAS:
  - Mengintegrasikan halaman edukasi medis dan rekomendasi pencegahan/tindak lanjut.
  - Menyiapkan deployment & hosting aplikasi ke Streamlit Community Cloud.

Tanggung jawab deployment dan verifikasi requirements tercatat terpisah dari implementasi modul ini.
"""

from __future__ import annotations

from typing import Any

import streamlit as st

from src.constants import SYMPTOM_CATALOG


def render_medical_recommendations(result: dict[str, Any]) -> None:
    """Tampilkan rekomendasi tindak lanjut yang selaras dengan tiga kategori risiko."""
    st.markdown("#### Saran Tindak Lanjut")
    risk_category = result.get("risk_category")
    if risk_category not in {"Tinggi", "Sedang", "Rendah"}:
        risk_category = "Tinggi" if result.get("prediction") == 1 else "Rendah"

    if risk_category == "Tinggi":
        st.error(
            """
            1. Cek Gula Darah Puasa (GDP), Gula Darah 2 Jam Post-Prandial (GD2PP), dan HbA1c di fasilitas kesehatan.
            2. Bawa daftar gejala yang dialami saat berkonsultasi dengan dokter.
            3. Kurangi makanan atau minuman tinggi gula sederhana, cukupi cairan, dan pantau perubahan berat badan serta frekuensi buang air kecil.
            """,
            icon=":material/clinical_notes:",
        )
    elif risk_category == "Sedang":
        st.warning(
            """
            1. Jadwalkan cek gula darah (GDP atau HbA1c) dalam waktu dekat untuk memastikan kondisi.
            2. Kurangi minuman manis serta karbohidrat olahan, dan tambah aktivitas fisik harian.
            3. Periksa ke dokter bila gejala seperti sering buang air kecil atau rasa haus tidak membaik.
            """,
            icon=":material/monitor_heart:",
        )
    else:
        st.info(
            """
            1. Cek gula darah minimal setahun sekali, terutama bila ada riwayat diabetes di keluarga.
            2. Perbanyak serat dan sayur, serta batasi karbohidrat olahan.
            3. Lakukan aktivitas aerobik intensitas sedang minimal 150 menit per minggu.
            """,
            icon=":material/health_and_safety:",
        )

    st.caption(
        "Catatan: GlucoSense adalah alat skrining awal untuk keperluan edukasi dan bukan pengganti diagnosis dokter."
    )


def render_education_tab() -> None:
    """Tampilkan halaman ensiklopedia gejala dan panduan pencegahan Diabetes Melitus Tipe 2."""
    st.subheader("Edukasi Diabetes Tipe 2")

    with st.container(border=True):
        st.markdown(
            """
            Diabetes tipe 2 sering berkembang pelan tanpa gejala mencolok di awal.
            Mengenali tandanya lebih cepat membantu pemeriksaan laboratorium dilakukan
            sebelum komplikasi muncul.

            Pada kondisi ini, sel tubuh kurang merespons insulin (resistensi insulin).
            Lama-kelamaan produksi insulin dari pankreas bisa menurun sehingga gula
            menumpuk di darah.
            """
        )

    st.info(
        "Pada dataset UCI, poliuria (sering buang air kecil) dan polidipsia (sering haus) "
        "adalah dua gejala dengan pengaruh terbesar terhadap hasil prediksi.",
        icon=":material/analytics:",
    )

    with st.container(border=True):
        st.markdown("#### Faktor Risiko")
        risk_col1, risk_col2 = st.columns(2, gap="medium")
        with risk_col1:
            st.markdown(
                """
                - Usia makin bertambah
                - Riwayat diabetes di keluarga dekat
                - Berat badan berlebih atau obesitas
                - Kurang aktivitas fisik dan terlalu lama duduk
                """
            )
        with risk_col2:
            st.markdown(
                """
                - Riwayat kadar gula darah tinggi
                - Tekanan darah atau kolesterol tinggi
                - Riwayat diabetes saat kehamilan
                - Merokok atau pola makan tinggi gula dan lemak
                """
            )
        st.caption(
            "Punya satu atau lebih faktor risiko bukan berarti pasti menderita diabetes, "
            "tetapi menjadi pertimbangan untuk cek gula darah lebih rutin."
        )

    st.markdown("#### Daftar 14 Gejala")
    for item in SYMPTOM_CATALOG:
        with st.expander(f"{item['label']} ({item['group']})"):
            st.write(f"Fitur dataset: `{item['column']}`")
            st.write(item["description"])
    st.caption(
        "Age dan Gender dipakai sebagai data demografis bersama 14 gejala di atas."
    )

    st.divider()
    st.markdown("#### Pencegahan Dasar")
    col1, col2, col3 = st.columns(3, gap="medium")
    with col1:
        with st.container(border=True):
            st.markdown(
                """
                **Pola Makan**
                - Batasi gula tambahan, minuman manis, dan makanan ultra-proses.
                - Pilih sayur, buah utuh, kacang-kacangan, dan biji-bijian utuh.
                - Jaga porsi karbohidrat agar tidak berlebihan.
                - Makan teratur dan cukupi kebutuhan cairan.
                """
            )
    with col2:
        with st.container(border=True):
            st.markdown(
                """
                **Aktivitas Fisik**
                - Lakukan minimal 150 menit aktivitas sedang per minggu.
                - Sebar latihan di beberapa hari dalam seminggu.
                - Kurangi duduk terlalu lama tanpa jeda gerak.
                - Sesuaikan intensitas dengan kondisi tubuh, terutama bila ada gangguan jantung, kaki, atau mata.
                """
            )
    with col3:
        with st.container(border=True):
            st.markdown(
                """
                **Pemantauan Rutin**
                - Cek Gula Darah Puasa (GDP) berkala.
                - Tes GD2PP sesuai anjuran tenaga kesehatan.
                - Tes HbA1c untuk melihat rata-rata gula darah 2 sampai 3 bulan terakhir.
                - Konsultasi ke dokter bila gejala menetap.
                """
            )

    st.markdown("#### Pemeriksaan Gula Darah")
    exam1, exam2, exam3 = st.columns(3, gap="medium")
    with exam1:
        with st.container(border=True):
            st.markdown(
                """
                **GDP (Gula Darah Puasa)**

                Diambil setelah puasa sesuai aturan fasilitas kesehatan.
                Dipakai untuk penapisan dan diagnosis bersama standar laboratorium.
                """
            )
    with exam2:
        with st.container(border=True):
            st.markdown(
                """
                **GD2PP (2 Jam Post-Prandial)**

                Diambil sekitar 2 jam setelah makan atau tes beban glukosa.
                Pembacaannya perlu dilihat bersama prosedur pemeriksaan yang dipakai.
                """
            )
    with exam3:
        with st.container(border=True):
            st.markdown(
                """
                **HbA1c**

                Menunjukkan rata-rata kadar gula darah dalam 2 sampai 3 bulan terakhir.
                Pemeriksaan dan interpretasinya dilakukan oleh tenaga medis.
                """
            )

    st.warning(
        "Ambang diagnosis bisa berbeda menurut jenis tes dan pedoman fasilitas kesehatan. "
        "GlucoSense tidak menentukan diagnosis.",
        icon=":material/info:",
    )

    st.divider()
    st.markdown("#### Pertanyaan Umum")

    with st.expander("Apa arti hasil Positive?"):
        st.write(
            "Pola gejala yang diisi lebih mirip dengan data pasien diabetes di dataset latih. "
            "Ini tanda untuk melakukan pemeriksaan lanjutan, bukan diagnosis."
        )

    with st.expander("Apa arti hasil Negative?"):
        st.write(
            "Model tidak melihat pola risiko yang cukup kuat dari input saat ini. "
            "Kemungkinan diabetes tetap ada bila gejala berlanjut atau faktor risiko tinggi."
        )

    with st.expander("Apakah probabilitas model sama dengan risiko medis?"):
        st.write(
            "Tidak. Angka probabilitas adalah estimasi dari pola dataset, "
            "bukan hasil pemeriksaan laboratorium atau penilaian dokter."
        )

    with st.expander("Mengapa mengubah satu gejala bisa mengubah hasil?"):
        st.write(
            "Model menghitung kombinasi dari seluruh 16 fitur sekaligus, jadi perubahan "
            "pada usia, jenis kelamin, atau satu gejala bisa menggeser skor."
        )

    with st.expander("Apakah GlucoSense bisa menggantikan dokter atau tes lab?"):
        st.write(
            "Tidak. Diagnosis butuh pemeriksaan fisik, riwayat medis, dan hasil laboratorium. "
            "GlucoSense hanya dipakai untuk skrining awal dan keperluan edukasi."
        )

    with st.expander("Apa batasan model machine learning ini?"):
        st.write(
            "Model dilatih dari jumlah sampel terbatas dengan profil populasi tertentu, "
            "sehingga tetap bisa menghasilkan positif palsu atau negatif palsu."
        )

    st.caption(
        "Informasi di halaman ini bersifat edukatif dan bukan pengganti diagnosis atau pengobatan dokter."
    )
