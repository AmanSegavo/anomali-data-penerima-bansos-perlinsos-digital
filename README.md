# anomali-data-penerima-bansos-perlinsos-digital
Analisis akar masalah, pola anomali data, dan kesenjangan ketepatan sasaran penerima bantuan sosial pada sistem Perlinsos Digital.

## Background

Perlinsos Digital bertujuan membuat bantuan sosial lebih tepat sasaran. Proyek ini menguji sejauh mana tujuan itu tercapai, siapa yang terbantu atau terkendala, dan apa risikonya. Status: tahap perencanaan, belum ada temuan.

## Research Purposes

1. Memetakan alur pendaftaran, verifikasi, pemutakhiran, dan sanggahan.
2. Menguji perubahan salah sasaran (*inclusion* dan *exclusion error*) berdasarkan kriteria resmi program.
3. Mengidentifikasi hambatan akses dan perlindungan data warga.

## Repository Structure

```text
├── data/
│   ├── raw/            # Dataset mentah hasil unduhan portal resmi (tidak di-commit)
│   └── processed/      # Dataset bersih yang siap dianalisis
├── docs/
│   └── 01-research-plan.md  # Rencana penelitian, hipotesis, dan pemetaan sumber data
├── notebooks/          # Jupyter Notebook untuk eksplorasi, pembersihan, dan visualisasi data
├── src/                # Skrip Python pendukung pengolahan data
├── .gitignore
└── README.md
```

## Data Sources

* **Statistik Kemiskinan dan Demografi:** Badan Pusat Statistik (BPS) dan Satu Data Indonesia
* **Anggaran dan Realisasi Transfer Daerah:** DPJK Kementrian Keuangan
* **Regulasi dan Standar Validasi:** JDIH BPK RI dan Kementrian Sosial
* **Catatan Audit Sebelumnya:** Laporan Hasil Pemeriksaan (LHP) BPK RI

## Stages of Work

- [x] Inisialisasi repositori dan struktur proyek
- [x] Penyusunan rencana penelitian (`docs/01-research-plan.md`)
- [ ] Pengumpulan regulasi dan alur bisnis sistem Perlinsos Digital
- [ ] Pengunduhan dataset pembanding (kemiskinan vs alokasi/realisasi KPM)
- [ ] Eksplorasi data (*Exploratory Data Analysis*) dan deteksi anomali
- [ ] Penulisan laporan temuan akar masalah