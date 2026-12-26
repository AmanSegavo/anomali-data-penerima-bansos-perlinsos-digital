# anomali-data-penerima-bansos-perlinsos-digital
Analisis akar masalah, pola anomali data, dan kesenjangan ketepatan sasaran penerima bantuan sosial pada sistem Perlinsos Digital.

## Background

Transformasi digital pada sistem perlindungan social yang bertujuan untuk meningkatkan akurasi penyaluran bantuan agar tepat sasaran. Akan tetapi, temuan anomali data penerima bantuan social menunjukkan masih adanya celah integrasi database, pemuktahiran data di tingkat daerah, maupun validasi silang antar instansi yang berpotensi menimbulkan kebocoran anggaran dan ketidakadilan distribusi.

## Research Purposes

1. Mengidentifisi titik lemah didalam alur validasi dan pemuktahiran data penerima bansos pada sistem Perlinsos Digital.
2. Mengukur tingkat ketidaksesuaian antara data penerima bantuan sosial dengan garis dasar statistik kemiskinan resmi.
3. Memetakan pola *Penerima tidak layak masuk* dan *Warga yang terlewat* berdasarkan data terbuka yang tersedia.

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