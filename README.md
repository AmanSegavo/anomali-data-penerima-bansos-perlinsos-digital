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
anomali-data-penerima-bansos-perlinsos-digital/
│
├── dags/
│   └── perlinsos_bps_pipeline.py   # Airflow DAG untuk orkestrasi ETL
│
├── data/
│   ├── raw/                       # Dataset mentah (tidak di-commit)
│   └── processed/                 # Hasil pengolahan (tidak di-commit)
│
├── docs/
│   └── 01-research-plan.md        # Rencana dan metodologi penelitian
│
├── scripts/
│   └── normalisasi.py             # Entry point pengolahan data
│
├── src/
│   └── perlinsos/
│       ├── __init__.py
│       └── pipeline.py            # Logika ETL dan data processing
│
├── .dockerignore                  # Docker build exclusions
├── .gitignore                     # Git exclusions
├── Dockerfile                     # Custom Airflow image
├── docker-compose.yaml            # Konfigurasi layanan Docker
├── requirements.txt               # Python dependencies
├── INSTALL.md                     # Panduan instalasi pipeline
├── apply_airflow_upgrade.sh       # Script konfigurasi pipeline
└── README.md
```

### Runtime Directories

Direktori berikut digunakan oleh Docker dan Airflow, tetapi tidak disimpan dalam repository:

- `config/`: konfigurasi Airflow.
- `logs/`: log eksekusi Airflow.
- `plugins/`: custom Airflow plugins.
- `.env`: environment variables dan kredensial lokal.

Dataset mentah dan hasil pengolahan disimpan secara lokal di dalam `data/` dan tidak diunggah ke GitHub.

## Data Sources

Penelitian menggunakan kombinasi data sekunder, data primer, dan bukti investigatif untuk memperoleh gambaran yang lebih menyeluruh.

* **Statistik Kemiskinan dan Demografi:** Badan Pusat Statistik (BPS) dan Satu Data Indonesia
* **Anggaran dan Realisasi Transfer Daerah:** DPJK Kementrian Keuangan
* **Regulasi dan Standar Validasi:** JDIH BPK RI dan Kementrian Sosial
* **Catatan Audit:** Laporan Hasil Pemeriksaan (LHP) BPK RI

### 2. Data Primer
- Wawancara dengan penerima bantuan, masyarakat yang belum terdaftar, pendamping, agen, dan pihak terkait.
- Survei pengalaman dan hambatan akses masyarakat.
- Observasi proses layanan dan pendaftaran bantuan sosial.

### 3. Bukti Investigatif
- Dokumen dan arsip publik yang berkaitan dengan implementasi Perlinsos Digital.
- Dokumentasi temuan lapangan.
- Catatan ketidaksesuaian antara regulasi, data, dan pelaksanaan.
- Bukti elektronik yang diperoleh secara sah dan dapat diverifikasi.

Setiap sumber dan bukti harus memiliki asal-usul yang jelas, tanggal perolehan, metode pengumpulan, serta status verifikasi. Data pribadi yang sensitif tidak dipublikasikan dalam repository.

## Stages of Work

### Phase 1 — Research Preparation
- [x] Inisialisasi repository dan struktur proyek.
- [x] Penyusunan draf awal rencana penelitian.
- [ ] Penyempurnaan metodologi penelitian dan klasifikasi bukti.
- [ ] Pengumpulan regulasi dan pemetaan alur bisnis Perlinsos Digital.

### Phase 2 — Data Acquisition
- [x] Pengumpulan dataset awal BPS tingkat provinsi: kemiskinan dan akses internet (2020–2026), disimpan secara lokal.
- [ ] Pengumpulan data penyaluran, kuota, jumlah KPM, dan realisasi anggaran.
- [ ] Pengumpulan dokumen audit dan regulasi pendukung.
- [ ] Pengumpulan data primer melalui survei, wawancara, dan observasi.
- [ ] Pengumpulan dan dokumentasi bukti investigatif yang relevan.

### Phase 3 — Data Engineering
- [x] Menyiapkan lingkungan Apache Airflow menggunakan Docker.
- [x] Membuat DAG awal dan memastikan DAG terdeteksi Airflow.
- [ ] Menyelesaikan dan menguji pipeline ETL BPS.
- [ ] Menerapkan validasi kualitas dan konsistensi data.
- [ ] Mengintegrasikan dataset dari berbagai sumber.
- [ ] Menyimpan hasil pengolahan dalam CSV, Parquet, dan PostgreSQL.

### Phase 4 — Analysis and Verification
- [ ] Exploratory Data Analysis (EDA).
- [ ] Analisis kesenjangan dan ketepatan sasaran.
- [ ] Deteksi anomali statistik.
- [ ] Triangulasi data resmi, data primer, dan bukti investigatif.
- [ ] Verifikasi temuan dan pemeriksaan faktor alternatif.

### Phase 5 — Reporting
- [ ] Penyusunan laporan metodologi dan hasil penelitian.
- [ ] Dokumentasi temuan beserta bukti pendukung.
- [ ] Penyusunan kesimpulan, keterbatasan, dan rekomendasi.