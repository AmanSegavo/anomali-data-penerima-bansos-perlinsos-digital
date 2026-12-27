# Instalasi

Butuh Git, Docker Engine, plugin Docker Compose, dan `openssl`.
Semua perintah dijalankan dari root repository.

## 1. Konfigurasi (sekali, pada clone baru)

Jika `.env` sudah ada, lewati langkah ini. Mengganti password akan membuat
database lama tidak bisa diakses.

```bash
if [ -e .env ]; then echo ".env sudah ada, lewati"; else
  cp .env.example .env
  sed -i "s/^AIRFLOW_UID=.*/AIRFLOW_UID=$(id -u)/" .env
  sed -i "s/^POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=$(openssl rand -hex 24)/" .env
  sed -i "s|^AIRFLOW_FERNET_KEY=.*|AIRFLOW_FERNET_KEY=$(openssl rand -base64 32 | tr '+/' '-_')|" .env
  sed -i "s/^AIRFLOW_JWT_SECRET=.*/AIRFLOW_JWT_SECRET=$(openssl rand -hex 32)/" .env
  sed -i "s/^AIRFLOW_API_SECRET_KEY=.*/AIRFLOW_API_SECRET_KEY=$(openssl rand -hex 32)/" .env
fi
mkdir -p logs config plugins data/processed
```

Folder dibuat lebih dulu agar tidak dibuat Docker sebagai milik root.

## 2. Data mentah

Data tidak ada di repository. Unduh dari BPS, lalu letakkan di:

- `data/raw/Penduduk miskin/` (2020-2026)
- `data/raw/Rumah tangga yang mengakses internet/` (2020-2025)

Format CSV, XLS, atau XLSX. Nama file memuat tepat satu tahun, sama dengan
tahun di judul tabel. Catat asalnya:

```bash
python -B scripts/buat_manifes.py
```

Lalu isi kolom `url` dan `tanggal_unduh` di `docs/manifes_sumber.csv`.

## 3. Jalankan Airflow

```bash
docker compose config --quiet
docker compose build
docker compose up -d
docker compose exec -T airflow-scheduler airflow dags list-import-errors
docker compose exec -T airflow-scheduler airflow dags unpause perlinsos_bps_pipeline
docker compose exec -T airflow-scheduler airflow dags trigger perlinsos_bps_pipeline --run-id uji_01
docker compose exec -T airflow-scheduler airflow tasks states-for-dag-run perlinsos_bps_pipeline uji_01
```

UI: http://localhost:8080. User `admin`; password dibuat otomatis:

```bash
docker compose logs airflow-apiserver | grep -i password
```

## 4. Hasil

```text
data/processed/
├── bps/provinsi_<awal>_<akhir>.csv dan .parquet
└── reports/bps_quality_report.json, bps_missing_value_audit.csv
```

## Tes (tanpa Docker)

```bash
pip install -r requirements-dev.txt
python -B -m pytest -p no:cacheprovider tests
```
