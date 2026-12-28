"""Cek kualitas hasil pipeline BPS. Hanya membaca, tidak mengubah file apa pun.

Letakkan di scripts/, lalu jalankan dari root repository:
    python -B scripts/cek_kualitas.py
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from perlinsos.pipeline import (  # noqa: E402
    EXPECTED_YEARS, KEY_COLUMNS, OUTPUT_COLUMNS, PROCESSED_DIR, PROJECT_DIR,
    PROVINCES, RAW_DIR, SOURCE_DIRS, discover_source_files,
)

INDICATORS = {"kemiskinan": "miskin_persen", "internet": "internet_persen"}
failures: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"[{'LULUS' if ok else 'GAGAL'}] {name}{f' - {detail}' if detail else ''}")
    if not ok:
        failures.append(name)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_provenance() -> None:
    manifest = PROJECT_DIR / "docs" / "manifes_sumber.csv"
    if not manifest.exists():
        check("manifes sumber ada", False, "jalankan scripts/buat_manifes.py")
        return
    with manifest.open(newline="", encoding="utf-8") as handle:
        rows = {row["file"]: row for row in csv.DictReader(handle)}

    raw = {
        path.relative_to(RAW_DIR).as_posix(): path
        for kind in SOURCE_DIRS
        for path in discover_source_files(kind)
    }
    unlisted = sorted(set(raw) - set(rows))
    gone = sorted(set(rows) - set(raw))
    changed = sorted(
        name for name in set(raw) & set(rows)
        if sha256(raw[name]) != rows[name]["sha256"]
    )
    incomplete = sorted(
        name for name, row in rows.items()
        if not (row["url"].strip() and row["tanggal_unduh"].strip())
    )
    check("semua file mentah tercatat di manifes", not unlisted, str(unlisted[:3]))
    check("tidak ada file di manifes yang hilang", not gone, str(gone[:3]))
    check("isi file mentah sama dengan hash manifes", not changed, str(changed[:3]))
    check("url dan tanggal_unduh terisi", not incomplete,
          f"{len(incomplete)} file belum lengkap" if incomplete else "")


def main() -> int:
    years = sorted(set().union(*EXPECTED_YEARS.values()))
    stem = f"provinsi_{years[0]}_{years[-1]}"
    csv_path = PROCESSED_DIR / "bps" / f"{stem}.csv"
    parquet_path = PROCESSED_DIR / "bps" / f"{stem}.parquet"
    audit_path = PROCESSED_DIR / "reports" / "bps_missing_value_audit.csv"
    report_path = PROCESSED_DIR / "reports" / "bps_quality_report.json"

    for path in (csv_path, parquet_path, audit_path, report_path):
        if not path.exists():
            print(f"File hasil tidak ditemukan: {path}")
            return 1

    df = pd.read_csv(csv_path)
    parquet = pd.read_parquet(parquet_path)
    audit = pd.read_csv(audit_path)
    report = json.loads(report_path.read_text(encoding="utf-8"))

    check("kolom sesuai", list(df.columns) == OUTPUT_COLUMNS, str(list(df.columns)))
    check("tidak ada duplikasi provinsi-tahun", not df.duplicated(KEY_COLUMNS).any())

    expected = {(province, year) for province in PROVINCES for year in years}
    actual = set(zip(df["provinsi"], df["tahun"]))
    check("setiap provinsi ada di setiap tahun",
          actual == expected and len(df) == len(expected),
          f"{len(df)} baris, seharusnya {len(expected)}")

    for column in INDICATORS.values():
        values = pd.to_numeric(df[column], errors="coerce")
        non_numeric = values.isna() & df[column].notna()
        outside = values.notna() & ~values.between(0, 100)
        check(f"{column} numerik dan dalam 0-100",
              not (non_numeric.any() or outside.any()))

    # Setiap sel kosong di dataset harus punya alasan di audit, dan sebaliknya.
    empty_cells = {
        (row.tahun, row.provinsi, kind)
        for kind, column in INDICATORS.items()
        for row in df[df[column].isna()].itertuples()
    }
    audited = set(zip(audit["tahun"], audit["provinsi"], audit["indikator"]))
    check("sel kosong cocok satu per satu dengan audit",
          empty_cells == audited and len(audit) == len(audited),
          f"kosong={len(empty_cells)}, audit={len(audit)}, "
          f"tanpa alasan={len(empty_cells - audited)}, "
          f"audit berlebih={len(audited - empty_cells)}")

    try:
        pd.testing.assert_frame_equal(df, parquet, check_dtype=False)
        check("CSV dan Parquet isinya sama", True)
    except AssertionError as error:
        check("CSV dan Parquet isinya sama", False, str(error).splitlines()[0])

    check("quality report cocok dengan dataset",
          report["row_count"] == len(df)
          and report["missing_miskin_persen"] == df["miskin_persen"].isna().sum()
          and report["missing_internet_persen"] == df["internet_persen"].isna().sum()
          and report["missing_value_audit"]["row_count"] == len(audit))

    check_provenance()

    print("\nRingkasan missing value per status:")
    print(audit.groupby(["indikator", "status_missing"]).size().to_string())
    print(f"\nSHA-256 CSV: {sha256(csv_path)}")
    print(f"\n{len(failures)} pemeriksaan gagal.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())