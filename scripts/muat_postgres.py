"""Cetak SQL untuk mengisi database "perlinsos" dari hasil pipeline.

Skrip ini tidak tersambung ke database. Alirkan hasilnya ke psql:
    python -B scripts/muat_postgres.py | docker compose exec -T postgres \
        psql -U airflow -d perlinsos -v ON_ERROR_STOP=1

Isi tabel dibangun ulang seluruhnya dalam satu transaksi: kalau ada satu baris
yang gagal, isi lama tidak berubah.
"""
import csv
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from perlinsos.pipeline import (  # noqa: E402
    EXPECTED_YEARS, PROCESSED_DIR, PROJECT_DIR,
)

TABLES = {
    "kemiskinan": ("fact_kemiskinan", "miskin_persen"),
    "internet": ("fact_akses_internet", "internet_persen"),
}


def quote(text: str) -> str:
    return "'" + str(text).replace("'", "''") + "'"


def read_text_csv(path: Path) -> pd.DataFrame:
    # Semua sebagai teks, supaya angka masuk database persis seperti di CSV.
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def build_sql() -> str:
    years = sorted(set().union(*EXPECTED_YEARS.values()))
    data = read_text_csv(
        PROCESSED_DIR / "bps" / f"provinsi_{years[0]}_{years[-1]}.csv"
    )
    audit = read_text_csv(
        PROCESSED_DIR / "reports" / "bps_missing_value_audit.csv"
    )
    status = {
        (row.tahun, row.provinsi, row.indikator): row.status_missing
        for row in audit.itertuples()
    }
    manifest = PROJECT_DIR / "docs" / "manifes_sumber.csv"
    with manifest.open(newline="", encoding="utf-8") as handle:
        sources = list(csv.DictReader(handle))

    sql = [
        "BEGIN;",
        "TRUNCATE fact_kemiskinan, fact_akses_internet, sumber_data, "
        "dim_provinsi RESTART IDENTITY;",
    ]
    for name in sorted(data["provinsi"].unique()):
        sql.append(f"INSERT INTO dim_provinsi (nama) VALUES ({quote(name)});")

    for row in sources:
        columns = ["indikator", "tahun", "file", "sha256", "url", "tanggal_unduh"]
        values = ", ".join(quote(row[column]) for column in columns)
        sql.append(
            f"INSERT INTO sumber_data ({', '.join(columns)}) VALUES ({values});"
        )

    used = set()
    for indicator, (table, column) in TABLES.items():
        for row in data.to_dict("records"):
            key = (row["tahun"], row["provinsi"], indicator)
            value = row[column]
            if (value == "") != (key in status):
                raise ValueError(f"Dataset dan audit tidak cocok pada {key}")
            state = status.get(key, "tersedia")
            used.add(key)
            source = "NULL"
            if state != "source_file_not_found_locally":
                source = (
                    "(SELECT sumber_id FROM sumber_data WHERE "
                    f"indikator = {quote(indicator)} AND tahun = {int(key[0])})"
                )
            sql.append(
                f"INSERT INTO {table} (provinsi_id, tahun, nilai, status, sumber_id) "
                f"SELECT provinsi_id, {int(key[0])}, "
                f"{quote(value) + '::numeric' if value else 'NULL'}, "
                f"{quote(state)}, {source} "
                f"FROM dim_provinsi WHERE nama = {quote(key[1])};"
            )

    if set(status) - used:
        raise ValueError("Audit memuat baris yang tidak ada di dataset")

    # Batalkan seluruh transaksi bila jumlah baris di database tidak sesuai.
    sql.append(f"""DO $$
BEGIN
    IF (SELECT count(*) FROM fact_kemiskinan) <> {len(data)}
       OR (SELECT count(*) FROM fact_akses_internet) <> {len(data)}
       OR (SELECT count(*) FROM data_quality_audit) <> {len(audit)} THEN
        RAISE EXCEPTION 'Jumlah baris tidak sesuai dengan file sumber';
    END IF;
END $$;""")
    sql.append("COMMIT;")
    sql.append("""SELECT 'dim_provinsi' AS tabel, count(*) AS baris FROM dim_provinsi
UNION ALL SELECT 'sumber_data', count(*) FROM sumber_data
UNION ALL SELECT 'fact_kemiskinan', count(*) FROM fact_kemiskinan
UNION ALL SELECT 'fact_akses_internet', count(*) FROM fact_akses_internet
UNION ALL SELECT 'data_quality_audit', count(*) FROM data_quality_audit;""")
    return "\n".join(sql)


if __name__ == "__main__":
    # QUIET menyembunyikan ratusan baris "INSERT 0 1" di psql.
    print("\\set QUIET on\n" + build_sql())
