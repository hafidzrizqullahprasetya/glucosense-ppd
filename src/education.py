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
    st.markdown("#### Rekomendasi Tindak Lanjut")
    risk_category = result.get("risk_category")
    if risk_category not in {"Tinggi", "Sedang", "Rendah"}:
        risk_category = "Tinggi" if result.get("prediction") == 1 else "Rendah"

    if risk_category == "Tinggi":
        st.error(
            """
            1. **Pemeriksaan Laboratorium Konfirmasi:** Segera lakukan pengecekan Gula Darah Puasa (GDP),
               Gula Darah 2 Jam Post-Prandial (GD2PP), dan **HbA1c** di fasilitas kesehatan.
            2. **Konsultasi Tenaga Medis:** Bawa daftar gejala yang dialami saat berkonsultasi dengan dokter.
            3. **Langkah Awal Harian:** Batasi minuman atau makanan tinggi gula sederhana, cukupi kebutuhan cairan,
               dan pantau perubahan berat badan serta pola buang air kecil.
            """,
            icon=":material/clinical_notes:",
        )
    elif risk_category == "Sedang":
        st.warning(
            """
            1. **Pemantauan Gejala & Cek Berkala:** Jadwalkan pemeriksaan gula darah (GDP atau HbA1c) dalam
               waktu dekat untuk memastikan kondisi metabolik secara objektif.
            2. **Evaluasi Pola Hidup:** Kurangi asupan minuman manis dan karbohidrat olahan, serta tingkatkan
               aktivitas fisik harian secara bertahap.
            3. **Konsultasi Bila Menetap:** Apabila gejala klasik seperti poliuria atau polidipsia bertambah
               atau tidak membaik, segera konsultasikan dengan tenaga kesehatan.
            """,
            icon=":material/monitor_heart:",
        )
    else:
        st.info(
            """
            1. **Skrining Berkala:** Tetap lakukan pemeriksaan gula darah rutin minimal setahun sekali,
               terutama jika memiliki riwayat keluarga diabetes.
            2. **Pola Makan Seimbang:** Perbanyak konsumsi serat, sayur, dan batasi karbohidrat olahan.
            3. **Aktivitas Fisik Rutin:** Upayakan olahraga aerobik intensitas sedang minimal 150 menit per minggu.
            """,
            icon=":material/health_and_safety:",
        )

    st.caption(
        "**Disclaimer Medis:** GlucoSense merupakan alat bantu skrining awal berbasis *machine learning* "
        "untuk keperluan edukasi atau akademik dan **bukan pengganti diagnosis dokter**."
    )


def render_education_tab() -> None:
    """Tampilkan halaman ensiklopedia gejala dan panduan pencegahan Diabetes Melitus Tipe 2."""
    st.subheader("Panduan Gejala & Edukasi Diabetes Melitus Tipe 2")

    with st.container(border=True):
        st.markdown(
            """
            Diabetes Melitus Tipe 2 sering berkembang perlahan tanpa keluhan mencolok pada tahap awal.
            Mengenali gejala klasik sejak dini membantu pasien memperoleh pemeriksaan laboratorium
            dan intervensi gaya hidup sebelum komplikasi muncul.

            Pada diabetes tipe 2, tubuh mulai kurang responsif terhadap insulin
            (**resistensi insulin**). Pankreas awalnya berusaha memproduksi insulin lebih banyak,
            tetapi secara bertahap kemampuan tersebut dapat menurun. Akibatnya, glukosa tidak dapat
            masuk ke sel secara efisien dan kadar glukosa darah meningkat.
            """
        )

    st.info(
        "**Gejala Paling Berpengaruh dari Hasil Analisis Model:** "
        "**Poliuria** (sering buang air kecil) dan **Polidipsia** (rasa haus berlebih) merupakan "
        "dua indikator klinis dengan bobot prediksi paling tinggi pada dataset UCI.",
        icon=":material/analytics:",
    )

    with st.container(border=True):
        st.markdown("#### Faktor Risiko yang Perlu Diperhatikan")
        risk_col1, risk_col2 = st.columns(2, gap="medium")
        with risk_col1:
            st.markdown(
                """
                - Usia yang makin bertambah
                - Riwayat diabetes pada keluarga dekat
                - Obesitas atau berat badan berlebih
                - Pola hidup kurang aktif dan duduk terlalu lama
                """
            )
        with risk_col2:
            st.markdown(
                """
                - Kadar gula darah yang pernah tinggi
                - Tekanan darah atau kolesterol tinggi
                - Riwayat diabetes pada kehamilan
                - Merokok atau pola makan tinggi gula dan lemak
                """
            )
        st.caption(
            "Memiliki satu atau lebih faktor risiko tidak berarti seseorang pasti memiliki "
            "diabetes. Faktor risiko digunakan untuk menentukan siapa yang perlu skrining "
            "lebih dini atau lebih berkala."
        )

    st.markdown("#### Ensiklopedia 14 Gejala Klinis")
    for item in SYMPTOM_CATALOG:
        with st.expander(f"{item['label']} ({item['group']})"):
            st.write(f"**Nama Fitur Dataset:** `{item['column']}`")
            st.write(f"**Penjelasan Klinis:** {item['description']}")
    st.caption(
        "Age dan Gender merupakan variabel demografis pada model, bukan gejala klinis. "
        "Keduanya membantu model membentuk perkiraan risiko bersama dengan 14 gejala."
    )

    st.divider()
    st.markdown("#### Panduan Pencegahan Dasar")
    col1, col2, col3 = st.columns(3, gap="medium")
    with col1:
        with st.container(border=True):
            st.markdown(
                """
                **Pola Makan**
                - Batasi gula tambahan, minuman manis, dan makanan ultra-proses.
                - Pilih sayur, buah utuh, kacang-kacangan, dan biji-bijian utuh.
                - Sesuaikan porsi karbohidrat dan hindari makan berlebihan.
                - Jaga waktu makan teratur dan kadar cairan tubuh.
                """
            )
    with col2:
        with st.container(border=True):
            st.markdown(
                """
                **Aktivitas Fisik**
                - Minimal 150 menit aktivitas sedang per minggu.
                - Sebisa mungkin, sebar aktivitas sepanjang beberapa hari dalam seminggu.
                - Kurangi duduk terlalu lama tanpa jeda gerak.
                - Pilih aktivitas yang aman bagi kondisi tubuh dan konsultasikan terlebih dahulu
                  jika memiliki gangguan jantung, kaki, mata, atau kebugaran terbatas.
                """
            )
    with col3:
        with st.container(border=True):
            st.markdown(
                """
                **Pemantauan Rutin**
                - Cek Gula Darah Puasa (GDP) secara berkala.
                - Tes GD2PP dapat dipertimbangkan sesuai indikasi tenaga kesehatan.
                - Tes HbA1c dapat membantu menilai gambaran gula darah rata-rata sekitar 2 sampai 3 bulan.
                - Konsultasi dokter bila gejala menetap atau hasil skrining memerlukan tindak lanjut.
                """
            )

    st.markdown("#### Pemeriksaan Gula Darah")
    exam1, exam2, exam3 = st.columns(3, gap="medium")
    with exam1:
        with st.container(border=True):
            st.markdown(
                """
                **GDP: Gula Darah Puasa**

                Diperiksa setelah puasa sesuai instruksi fasilitas kesehatan.
                Digunakan sebagai salah satu pemeriksaan penapisan atau diagnosis.
                Interpretasi harus melihat standar laboratorium dan kondisi pengguna.
                """
            )
    with exam2:
        with st.container(border=True):
            st.markdown(
                """
                **GD2PP: Gula Darah 2 Jam Post-Prandial**

                Diperiksa sekitar 2 jam setelah makanan atau tes beban glukosa
                sesuai prosedur tenaga kesehatan. Hasil tidak dapat dipahami
                hanya dari angka tanpa konteks pemeriksaan.
                """
            )
    with exam3:
        with st.container(border=True):
            st.markdown(
                """
                **HbA1c**

                Menggambarkan kadar gula darah rata-rata dalam periode kurang lebih
                2 sampai 3 bulan terakhir. Pemeriksaan dan interpretasi dilakukan melalui
                laboratorium serta tenaga medis.
                """
            )

    st.warning(
        "Angka ambang diagnosis dapat berbeda menurut jenis pemeriksaan, kondisi klinis, "
        "dan pedoman fasilitas kesehatan. GlucoSense tidak menentukan diagnosis "
        "dan tidak menyediakan ambang diagnosis sendiri.",
        icon=":material/info:",
    )

    st.divider()
    st.markdown("#### FAQ dan Panduan Membaca Hasil Skrining")

    with st.expander("Apa arti hasil Positive?"):
        st.write(
            "Hasil Positive berarti model mendeteksi pola input yang lebih mirip dengan "
            "data pasien diabetes pada dataset pelatihan. Ini adalah sinyal untuk "
            "melakukan pemeriksaan lanjutan dan bukan diagnosis diabetes."
        )

    with st.expander("Apa arti hasil Negative?"):
        st.write(
            "Hasil Negative berarti model tidak mendeteksi pola risiko yang cukup kuat "
            "dari input saat ini. Hasil ini tidak meniadakan kemungkinan diabetes, "
            "terutama jika gejala terus muncul atau faktor risiko tinggi."
        )

    with st.expander("Apakah probabilitas model sama dengan risiko medis?"):
        st.write(
            "Probabilitas yang ditampilkan merupakan estimasi berdasarkan pola data "
            "dataset dan bukan hasil pemeriksaan laboratorium atau penilaian dokter. "
            "Probabilitas juga tidak memprediksi kepastian seseorang mengalami "
            "diabetes pada waktu tertentu."
        )

    with st.expander("Mengapa perubahan satu atau beberapa gejala dapat mengubah hasil?"):
        st.write(
            "Model mempelajari hubungan statistik antara seluruh 16 fitur, sehingga "
            "hasil dapat berubah ketika usia, jenis kelamin, atau gejala diinput berbeda. "
            "Ini bukan bukti bahwa satu gejala sendiri menyebabkan atau meniadakan "
            "diabetes."
        )

    with st.expander("Apakah GlucoSense dapat menggantikan dokter atau pemeriksaan lab?"):
        st.write(
            "Tidak. Diagnosis memerlukan penilaian tenaga kesehatan, riwayat pemeriksaan, "
            "pemeriksaan fisik, dan hasil laboratorium yang sesuai. GlucoSense hanya "
            "alat skrining awal untuk tujuan edukasi dan akademik."
        )

    with st.expander("Apa saja batasan model machine learning ini?"):
        st.write(
            "Model dilatih dari dataset tertentu yang memiliki keterbatasan jumlah sampel, "
            "profil populasi, dan kondisi pengumpulan data. Model dapat menghasilkan "
            "hasil positif palsu atau negatif palsu. Hasilnya tidak boleh digunakan "
            "sendiri untuk mengambil keputusan diagnosis atau pengobatan."
        )

    st.caption(
        "**Disclaimer Medis:** Informasi di halaman ini bersifat edukatif dan bukan pengganti "
        "nasihat, diagnosis, atau pengobatan dari tenaga kesehatan profesional."
    )
