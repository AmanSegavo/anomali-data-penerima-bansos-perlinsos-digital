# anomali-data-penerima-bansos-perlinsos-digital
Kajian ketepatan sasaran dan akses bantuan sosial pada Perlinsos Digital di Indonesia, berbasis observasi digital mendalam, dokumen, dan data publik.

## Background

Perlinsos Digital bertujuan membuat bantuan sosial lebih tepat sasaran. Proyek ini menguji sejauh mana tujuan itu tercapai berdasarkan dokumen dan data publik, siapa yang terbantu atau terkendala, dan apa keterbatasan informasi yang tersedia.

**Status saat ini:** pipeline ETL BPS, EDA (`notebooks/01_eda.ipynb`), arsip awal halaman resmi (sebelum 31 Desember 2026), dan pengujian H1 ([docs/02-hasil-h1.md](docs/02-hasil-h1.md)) sudah selesai. Hasil awal menunjukkan **H1 didukung pada 6 dari 6 tahun (2020–2025)**: provinsi dengan persentase penduduk miskin lebih tinggi cenderung memiliki persentase rumah tangga pengakses internet lebih rendah. Temuan ini adalah **korelasi antarprovinsi**, **bukan** bukti salah sasaran bantuan sosial dan tidak menunjukkan hubungan sebab-akibat. Telaah regulasi resmi, ringkasan pembanding internasional, dan pemeriksaan pasif atas skrip halaman publik sudah tercatat sebagai draf di [docs/03-regulasi-dan-alur.md](docs/03-regulasi-dan-alur.md). Sejumlah naskah belum ditemukan atau baru diketahui judulnya. Pengujian H2, data penyaluran, temuan audit, analisis anomali, laporan akhir, dan arsip sesudah 31 Desember 2026 belum dikerjakan. Ringkasan progres lengkap tercatat di [docs/04-catatan-pengerjaan.md](docs/04-catatan-pengerjaan.md).

## Research Purposes

1. Memetakan alur pendaftaran, verifikasi, pemutakhiran, dan sanggahan.
2. Merangkum temuan audit dan kajian terbit tentang salah sasaran (*inclusion* dan *exclusion error*) berdasarkan kriteria resmi program.
3. Mengidentifikasi hambatan akses dan perlindungan data warga.

## Repository Structure

```text
anomali-data-penerima-bansos-perlinsos-digital/
│
├── dags/
│   └── perlinsos_bps_pipeline.py        # Airflow DAG untuk orkestrasi ETL BPS
│
├── data/
│   ├── bukti/                           # Arsip halaman publik lokal (tidak di-commit)
│   ├── raw/                             # Dataset mentah BPS (tidak di-commit)
│   └── processed/                       # Hasil pengolahan & laporan kualitas (tidak di-commit)
│
├── docs/
│   ├── 01-research-plan.md              # Rencana, hipotesis, etika, dan metodologi
│   ├── 02-hasil-h1.md                   # Hasil pengujian H1 (korelasi antarprovinsi)
│   ├── 03-regulasi-dan-alur.md          # Regulasi, alur, pembanding, dan pemeriksaan pasif (draf)
│   ├── 04-catatan-pengerjaan.md         # Log pengerjaan per tahap dan bukti verifikasi
│   ├── 05-glosarium-dan-tanya-jawab.md  # Glosarium istilah dan tanya jawab wawancara
│   ├── inventaris_bukti.csv             # Daftar URL, waktu akses, dan SHA-256 arsip halaman
│   └── manifes_sumber.csv               # Asal, ukuran, dan SHA-256 data mentah BPS
│
├── notebooks/
│   └── 01_eda.ipynb                     # Exploratory Data Analysis data BPS
│
├── scripts/
│   ├── arsip_halaman.py                 # Pengarsip halaman publik tanpa login
│   ├── banding_arsip.py                 # Pemeriksa keutuhan dan pembanding arsip halaman
│   ├── buat_manifes.py                  # Pencatat asal dan SHA-256 data mentah
│   ├── cek_kualitas.py                  # Pemeriksa kualitas hasil pipeline dan manifes
│   ├── muat_postgres.py                 # Generator SQL pemuatan data ke PostgreSQL
│   ├── normalisasi.py                   # Entry point lokal ETL BPS (tanpa Docker)
│   └── uji_h1.py                        # Uji H1 (Spearman + bootstrap persentil)
│
├── sql/
│   └── 001_schema.sql                   # Skema tabel & view audit database perlinsos
│
├── src/
│   └── perlinsos/
│       ├── __init__.py
│       └── pipeline.py                  # Logika ETL, validasi, dan audit nilai kosong
│
├── tests/
│   ├── test_arsip.py                    # Tes otomatis skrip arsip (tanpa jaringan)
│   ├── test_banding.py                  # Tes pembanding arsip (halaman tiruan)
│   └── test_pipeline.py                 # Tes otomatis pipeline ETL (data tiruan)
│
├── .dockerignore                        # Docker build exclusions
├── .env.example                         # Contoh konfigurasi lokal
├── .gitignore                           # Git exclusions
├── Dockerfile                           # Custom Airflow image
├── docker-compose.yaml                  # Konfigurasi layanan Docker & Airflow
├── requirements.txt                     # Dependensi Python untuk Airflow/ETL
├── requirements-dev.txt                 # Dependensi Python lokal (tes & EDA)
├── INSTALL.md                           # Panduan instalasi pipeline
├── apply_airflow_upgrade.sh             # Skrip penyesuaian mount & dependensi Airflow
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
- [x] Penyempurnaan metodologi penelitian dan klasifikasi bukti ([docs/01-research-plan.md](docs/01-research-plan.md) bagian 2, 6, 8–10).
- [ ] Pengumpulan regulasi dan pemetaan alur bisnis Perlinsos Digital (draf di [docs/03-regulasi-dan-alur.md](docs/03-regulasi-dan-alur.md); aturan turunan Pasal 12 Permensos 3/2025 dan dasar penerapan nasional belum ditemukan).

### Phase 2 — Data Acquisition
- [x] Pengumpulan dataset awal BPS tingkat provinsi: kemiskinan (2020–2026) dan akses internet (2020–2025), disimpan secara lokal dan tercatat di [docs/manifes_sumber.csv](docs/manifes_sumber.csv).
- [ ] Pengumpulan data penyaluran, kuota, jumlah KPM, dan realisasi anggaran.
- [ ] Pengumpulan dokumen audit dan regulasi pendukung (regulasi: Inpres 4/2025, Permensos 3/2025, Permensos 8/2026, Permensos 4/2023, dan UU 27/2022 tercatat sudah dibaca, sebagian hanya pasal inti; dokumen audit belum dikumpulkan).
- [ ] Pengumpulan dan dokumentasi bukti sumber terbuka yang relevan.
- [ ] Observasi digital berkala atas laman, dokumen, dan arsip publik (arsip awal sebelum 31 Desember 2026 sudah tercatat di [docs/inventaris_bukti.csv](docs/inventaris_bukti.csv); perbandingan sesudahnya belum dilakukan).

### Phase 3 — Data Engineering
- [x] Menyiapkan lingkungan Apache Airflow menggunakan Docker.
- [x] Membuat DAG awal dan memastikan DAG terdeteksi Airflow.
- [x] Menyelesaikan dan menguji pipeline ETL BPS (`pytest`: 13 passed).
- [x] Menerapkan validasi kualitas dan konsistensi data ([scripts/cek_kualitas.py](scripts/cek_kualitas.py)).
- [ ] Mengintegrasikan dataset dari berbagai sumber (saat ini baru mengintegrasikan 2 indikator BPS).
- [ ] Menyimpan hasil pengolahan dalam CSV, Parquet, dan PostgreSQL (CSV dan Parquet sudah; skema dan generator SQL ada di [sql/001_schema.sql](sql/001_schema.sql) dan [scripts/muat_postgres.py](scripts/muat_postgres.py), isi database belum diperiksa ulang).

### Phase 4 — Analysis and Verification
- [x] Exploratory Data Analysis (EDA) ([notebooks/01_eda.ipynb](notebooks/01_eda.ipynb)).
- [x] Pengujian H1: korelasi kemiskinan dan akses internet antarprovinsi ([docs/02-hasil-h1.md](docs/02-hasil-h1.md); bukan bukti salah sasaran).
- [ ] Analisis kesenjangan dan ketepatan sasaran (H2 dan indikator *inclusion*/*exclusion error* belum bisa diuji).
- [ ] Deteksi anomali statistik.
- [ ] Triangulasi data resmi, kajian independen, dan sumber terbuka.
- [ ] Verifikasi temuan dan pemeriksaan faktor alternatif.

### Phase 5 — Reporting
- [ ] Penyusunan laporan metodologi dan hasil penelitian.
- [ ] Dokumentasi temuan beserta bukti pendukung (catatan proses berjalan di [docs/04-catatan-pengerjaan.md](docs/04-catatan-pengerjaan.md)).
- [ ] Penyusunan kesimpulan, keterbatasan, dan rekomendasi.
