"""Konstanta bersama untuk skema fitur, label gejala klinis, dan contoh kasus."""

from __future__ import annotations

SYMPTOM_COLUMNS: list[str] = [
    "Polyuria",
    "Polydipsia",
    "sudden weight loss",
    "weakness",
    "Polyphagia",
    "Genital thrush",
    "visual blurring",
    "Itching",
    "Irritability",
    "delayed healing",
    "partial paresis",
    "muscle stiffness",
    "Alopecia",
    "Obesity",
]

FEATURE_COLUMNS: list[str] = ["Age", "Gender", *SYMPTOM_COLUMNS]

SYMPTOM_CATALOG: list[dict[str, str]] = [
    {
        "column": "Polyuria",
        "label": "Sering Buang Air Kecil (Poliuria)",
        "group": "Gejala Osmotik (Trias)",
        "description": "Produksi urine berlebih karena ginjal menyaring kelebihan glukosa dalam darah.",
    },
    {
        "column": "Polydipsia",
        "label": "Sering Merasa Haus (Polidipsia)",
        "group": "Gejala Osmotik (Trias)",
        "description": "Rasa haus berlebihan akibat kehilangan cairan dari sering buang air kecil.",
    },
    {
        "column": "Polyphagia",
        "label": "Nafsu Makan Berlebih (Polifagia)",
        "group": "Gejala Osmotik (Trias)",
        "description": "Rasa lapar terus-menerus karena sel tubuh kesulitan menyerap glukosa sebagai energi.",
    },
    {
        "column": "sudden weight loss",
        "label": "Penurunan Berat Badan Mendadak",
        "group": "Gejala Sistemik & Energi",
        "description": "Berat badan turun tanpa diet karena tubuh memecah lemak dan otot sebagai energi alternatif.",
    },
    {
        "column": "weakness",
        "label": "Tubuh Terasa Lemas / Lelah",
        "group": "Gejala Sistemik & Energi",
        "description": "Kelelahan fisik akibat glukosa tidak dapat masuk secara optimal ke dalam sel tubuh.",
    },
    {
        "column": "visual blurring",
        "label": "Penglihatan Kabur",
        "group": "Gejala Sistemik & Energi",
        "description": "Fluktuasi kadar gula darah memengaruhi keseimbangan cairan pada lensa mata.",
    },
    {
        "column": "Itching",
        "label": "Gatal-Gatal pada Kulit",
        "group": "Gejala Sistemik & Energi",
        "description": "Kulit kering dan gatal akibat gangguan sirkulasi darah perifer serta dehidrasi ringan.",
    },
    {
        "column": "Irritability",
        "label": "Mudah Marah / Emosi Tidak Stabil",
        "group": "Gejala Sistemik & Energi",
        "description": "Perubahan suasana hati yang dipicu lonjakan atau penurunan kadar gula darah.",
    },
    {
        "column": "delayed healing",
        "label": "Luka Sulit / Lama Sembuh",
        "group": "Kondisi Fisik & Komplikasi",
        "description": "Proses regenerasi jaringan melambat akibat gangguan pembuluh darah kecil dan imunitas.",
    },
    {
        "column": "partial paresis",
        "label": "Kelemahan Sebagian Otot (Paresis)",
        "group": "Kondisi Fisik & Komplikasi",
        "description": "Penurunan kekuatan otot sebagian yang berkaitan dengan gangguan saraf perifer.",
    },
    {
        "column": "muscle stiffness",
        "label": "Otot Terasa Kaku / Kram",
        "group": "Kondisi Fisik & Komplikasi",
        "description": "Kekakuan otot akibat gangguan sirkulasi darah, elektrolit, atau saraf.",
    },
    {
        "column": "Genital thrush",
        "label": "Infeksi Jamur Area Genital",
        "group": "Kondisi Fisik & Komplikasi",
        "description": "Pertumbuhan jamur Candida yang dipicu tingginya kadar glukosa pada cairan tubuh.",
    },
    {
        "column": "Alopecia",
        "label": "Kerontokan Rambut (Alopesia)",
        "group": "Kondisi Fisik & Komplikasi",
        "description": "Rambut rontok tidak wajar yang dapat berkaitan dengan gangguan vaskular folikel rambut.",
    },
    {
        "column": "Obesity",
        "label": "Obesitas (IMT Tinggi)",
        "group": "Kondisi Fisik & Komplikasi",
        "description": "Kelebihan berat badan yang meningkatkan risiko resistensi hormon insulin.",
    },
]

SYMPTOM_BY_COLUMN: dict[str, dict[str, str]] = {
    item["column"]: item for item in SYMPTOM_CATALOG
}

PRESET_PATIENTS: dict[str, dict[str, int | str]] = {
    "Kosong": {
        "Age": 35,
        "Gender": "Male",
        **{col: "Tidak" for col in SYMPTOM_COLUMNS},
    },
    "Risiko Tinggi (Contoh Positif)": {
        "Age": 55,
        "Gender": "Male",
        "Polyuria": "Ya",
        "Polydipsia": "Ya",
        "sudden weight loss": "Ya",
        "weakness": "Ya",
        "Polyphagia": "Ya",
        "Genital thrush": "Tidak",
        "visual blurring": "Ya",
        "Itching": "Ya",
        "Irritability": "Ya",
        "delayed healing": "Ya",
        "partial paresis": "Ya",
        "muscle stiffness": "Tidak",
        "Alopecia": "Ya",
        "Obesity": "Ya",
    },
    "Risiko Sedang (Contoh Borderline)": {
        "Age": 45,
        "Gender": "Male",
        **{col: "Tidak" for col in SYMPTOM_COLUMNS},
        "Polydipsia": "Ya",
        "weakness": "Ya",
        "Polyphagia": "Ya",
    },
    "Risiko Rendah (Contoh Negatif)": {
        "Age": 28,
        "Gender": "Female",
        **{col: "Tidak" for col in SYMPTOM_COLUMNS},
    },
}
