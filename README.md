# anomali-data-penerima-bansos-perlinsos-digital
Kajian ketepatan sasaran dan akses bantuan sosial pada Perlinsos Digital di Indonesia, berbasis observasi digital mendalam, dokumen, dan data publik.

## Background

Perlinsos Digital bertujuan membuat bantuan sosial lebih tepat sasaran. Proyek ini menguji sejauh mana tujuan itu tercapai, siapa yang terbantu atau terkendala, dan apa risikonya. Status: tahap perencanaan, belum ada temuan.

## Research Purposes

1. Memetakan alur pendaftaran, verifikasi, pemutakhiran, dan sanggahan.
2. Merangkum temuan audit dan kajian terbit tentang salah sasaran (*inclusion* dan *exclusion error*) berdasarkan kriteria resmi program.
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
│   ├── buat_manifes.py            # Pencatat asal dan SHA-256 data mentah
│   └── normalisasi.py             # Entry point pengolahan data
│
├── src/
│   └── perlinsos/
│       ├── __init__.py
│       └── pipeline.py            # Logika ETL dan data processing
│
├── tests/                         # Tes otomatis (data tiruan)
│
├── .dockerignore                  # Docker build exclusions
├── .env.example                   # Contoh konfigurasi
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

Penelitian ini dilakukan dari meja melalui observasi digital mendalam dan telaah sumber terbuka (OSINT), tanpa survei, wawancara, atau observasi lapangan. Sistem tertutup tidak diakses, dan data bocoran atau identitas orang lain tidak digunakan.

* **Statistik:** Badan Pusat Statistik (BPS) dan Satu Data Indonesia
* **Anggaran dan penyaluran:** Kementerian Sosial dan Kementerian Keuangan (DJPK untuk transfer daerah)
* **Regulasi:** JDIH BPK RI dan Kementerian Sosial
* **Audit dan kajian:** LHP BPK RI, Ombudsman, lembaga riset, dan publikasi akademik
* **Sumber terbuka:** arsip halaman publik dan pemberitaan, sebagai petunjuk awal yang perlu diverifikasi

Setiap sumber dicatat asal, tanggal perolehan, dan status verifikasinya. Data pribadi tidak dikumpulkan atau dipublikasikan.

## Stages of Work

### Phase 1 — Research Preparation
- [x] Inisialisasi repository dan struktur proyek.
- [x] Penyusunan draf awal rencana penelitian.
- [ ] Penyempurnaan metodologi penelitian dan klasifikasi bukti.
- [ ] Pengumpulan regulasi dan pemetaan alur bisnis Perlinsos Digital.

### Phase 2 — Data Acquisition
- [x] Pengumpulan dataset awal BPS tingkat provinsi: kemiskinan (2020–2026) dan akses internet (2020–2025), disimpan secara lokal.
- [ ] Pengumpulan data penyaluran, kuota, jumlah KPM, dan realisasi anggaran.
- [ ] Pengumpulan dokumen audit dan regulasi pendukung.
- [ ] Pengumpulan dan dokumentasi bukti sumber terbuka yang relevan.

- [ ] Observasi digital berkala atas laman, dokumen, dan arsip publik.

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
- [ ] Triangulasi data resmi, kajian independen, dan sumber terbuka.
- [ ] Verifikasi temuan dan pemeriksaan faktor alternatif.

### Phase 5 — Reporting
- [ ] Penyusunan laporan metodologi dan hasil penelitian.
- [ ] Dokumentasi temuan beserta bukti pendukung.
- [ ] Penyusunan kesimpulan, keterbatasan, dan rekomendasi.