# GlucoSense — Deteksi Dini Risiko Diabetes Melitus Tipe 2

**Live Demo:** [glucosense-id.streamlit.app](https://glucosense-id.streamlit.app/)

Aplikasi web berbasis **Streamlit** untuk **UAS Praktikum Penambangan Data (`SVPL261503`)**, D.4 Teknologi Rekayasa Perangkat Lunak, Sekolah Vokasi Universitas Gadjah Mada — **Kelompok 3 (PL5A1)**.

Aplikasi ini merupakan tahap *model deployment* dari proyek UTS GlucoSense dengan dataset *UCI Early Stage Diabetes Risk Prediction* (520 baris awal -> 251 sampel unik setelah deduplikasi, 16 fitur klinis) menggunakan pipeline **`StandardScaler` + `SVM (RBF)` terkalibrasi** (`C=5.0, gamma='scale'`, CV F1 `96.73%`, Test F1 `90.00%`, ROC-AUC `0.9519`).

## Anggota & Pembagian Modul

Struktur kode dipisah per file agar setiap anggota dapat mengerjakan bagiannya secara paralel dengan minim konflik Git:

| Anggota | File / Area Tanggung Jawab | Fokus UAS |
| :--- | :--- | :--- |
| **Lilis Puspita Haria** (`24/533425/SV/23907`) | `src/form.py` | Form kuesioner 16 fitur klinis, validasi input, preset uji cepat, tombol reset. |
| **Aurell Achmad Madina Hartama** (`24/543963/SV/25299`) | `src/visualizations.py` | Visualisasi hasil diagnosa (Risk Meter Gauge Chart, Radar Chart profil gejala, grafik dashboard). |
| **Hafidz Rizqullah Prasetya** (`24/543732/SV/25259`) | `train_model.py`, `src/inference.py`, `models/`, `tests/` | Pipeline training & ekspor SVM RBF (`.joblib` + metadata), caching & inferensi real-time. |
| **Muhammad Zidan Alhilali** (`24/543673/SV/25244`) | `src/education.py`, `requirements.txt`, Streamlit Cloud | Halaman edukasi medis, rekomendasi tindak lanjut, & deployment hosting ke Streamlit Community Cloud. |

> File bersama: `app.py` (entry point & tata letak tab) dan `src/constants.py` (daftar kolom fitur & katalog gejala).

## Struktur Folder

```text
glucosense-ppd/
├── app.py                        # Entry point aplikasi Streamlit
├── train_model.py                # Skrip latih ulang & ekspor pipeline SVM RBF
├── models/
│   ├── glucosense_model.joblib   # Pipeline StandardScaler + SVM RBF terkalibrasi
│   └── model_metadata.json       # Skema 16 fitur, metrik evaluasi, prevalensi gejala
├── data/
│   └── diabetes_data_upload.csv  # Dataset UCI Early Stage Diabetes
├── src/
│   ├── constants.py              # Skema fitur, katalog gejala, preset pasien
│   ├── inference.py              # Backend loading model & fungsi inferensi (Hafidz)
│   ├── form.py                   # Form input kuesioner pasien (Lilis)
│   ├── visualizations.py         # Gauge chart, radar chart, ringkasan model (Aurell)
│   └── education.py              # Edukasi gejala & rekomendasi medis (Zidan)
├── tests/
│   └── test_inference.py         # Pengujian unit pipeline inferensi
├── .streamlit/config.toml        # Konfigurasi tema tampilan
└── requirements.txt              # Dependensi Python (versi terkunci untuk Cloud)
```

## Menjalankan Secara Lokal

Pastikan Python 3.10–3.12 sudah terpasang.

```bash
# 1. Clone repositori
git clone https://github.com/hafidzrizqullahprasetya/glucosense-ppd.git
cd glucosense-ppd

# 2. Buat dan aktifkan virtual environment
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows (PowerShell):
# .venv\Scripts\Activate.ps1

# 3. Install dependensi
pip install -r requirements.txt

# 4. Jalankan aplikasi Streamlit
streamlit run app.py
```

Jika ingin melatih ulang model dari dataset atau menjalankan unit test:

```bash
python train_model.py
pytest
```

## Alur Kerja Kolaborasi Git

1. Sebelum mulai mengedit, selalu tarik pembaruan terbaru:
   ```bash
   git pull origin main
   ```
2. Edit file sesuai pembagian modul masing-masing (atau buat branch baru seperti `feat/form-lilis`, `feat/viz-aurell`, `feat/edukasi-zidan`).
3. Uji aplikasi secara lokal dengan `streamlit run app.py`.
4. Commit dan push perubahan:
   ```bash
   git add <file-yang-diedit>
   git commit -m "feat(<modul>): deskripsi singkat perubahan"
   git push origin main
   ```

## Panduan Deploy ke Streamlit Community Cloud

1. Buka [share.streamlit.io](https://share.streamlit.io) dan login menggunakan akun GitHub.
2. Klik **Create app** -> pilih repositori `hafidzrizqullahprasetya/glucosense-ppd`.
3. Isi konfigurasi:
   - **Branch:** `main`
   - **Main file path:** `app.py`
   - **Python version (Advanced settings):** `3.12`
4. Klik **Deploy!** — Streamlit Cloud akan otomatis memasang paket dari `requirements.txt` dan setiap `git push` ke `main` akan memperbarui aplikasi secara otomatis.

> **Catatan:** Jangan mengubah versi `scikit-learn` di `requirements.txt` tanpa menjalankan ulang `python train_model.py`, agar file `models/glucosense_model.joblib` tetap kompatibel.
