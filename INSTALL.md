# Upgrade ETL Airflow Perlinsos

Paket ini berisi:
- `src/perlinsos/pipeline.py`: fungsi ekstraksi, validasi, integrasi, quality report, dan penyimpanan.
- `dags/perlinsos_bps_pipeline.py`: DAG TaskFlow dengan dua cabang sumber yang berjalan paralel.
- `scripts/normalisasi.py`: entry point agar pipeline yang sama juga bisa dijalankan manual.

## Cara memasang

Dari root repository lokal:

```bash
unzip -o /path/ke/perlinsos_airflow_upgrade.zip -d .
bash apply_airflow_upgrade.sh
```

Skrip patch menambahkan bind mount `src` ke `x-airflow-common` dan dependensi `pyarrow` ke `requirements.txt` tanpa menimpa dependensi lain. Pastikan `pandas`, `openpyxl`, dan `xlrd` juga tetap ada di requirements.

## Build dan restart

```bash
docker compose config --quiet
docker compose build
docker compose up -d
```

Pastikan DAG diproses:

```bash
docker compose exec airflow-scheduler airflow dags list
```

Periksa import DAG:

```bash
docker compose logs --tail=100 airflow-dag-processor
```

## Jalankan

Aktifkan `perlinsos_bps_pipeline` di Airflow UI, lalu Trigger DAG.

Hasil akhir:

```text
data/processed/
├── _staging/                # file kerja internal pipeline
├── bps/
│   ├── provinsi_<awal>_<akhir>.csv
│   └── provinsi_<awal>_<akhir>.parquet
└── reports/
    └── bps_quality_report.json
```

File input dibaca dari:
- `data/raw/Penduduk miskin/`
- `data/raw/Rumah tangga yang mengakses internet/`

Asumsi kolom saat ini mengikuti script awal: indeks kolom 7 untuk kemiskinan dan indeks kolom 3 untuk akses internet, keduanya zero-based. Pastikan kembali terhadap setiap file sumber sebelum menggunakan hasilnya untuk analisis.
