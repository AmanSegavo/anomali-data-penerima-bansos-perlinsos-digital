"""Catat asal file mentah ke docs/manifes_sumber.csv.

url dan tanggal_unduh diisi manual; isian lama dipertahankan selama hash sama.
"""
import csv
import hashlib
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

from perlinsos.pipeline import (  # noqa: E402
    RAW_DIR, SOURCE_DIRS, discover_source_files, extract_year,
)

OUTPUT = PROJECT_DIR / "docs" / "manifes_sumber.csv"
FIELDS = ["indikator", "file", "tahun", "ukuran_byte", "sha256",
          "url", "tanggal_unduh"]


def main() -> None:
    old = {}
    if OUTPUT.exists():
        with OUTPUT.open(newline="", encoding="utf-8") as handle:
            old = {row["file"]: row for row in csv.DictReader(handle)}

    rows = []
    for kind in SOURCE_DIRS:
        for path in discover_source_files(kind):
            name = path.relative_to(RAW_DIR).as_posix()
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            previous = old.get(name, {})
            if previous and previous["sha256"] != digest:
                print(f"PERINGATAN: isi berubah, isi ulang url/tanggal: {name}")
                previous = {}
            rows.append({
                "indikator": kind,
                "file": name,
                "tahun": extract_year(path),
                "ukuran_byte": path.stat().st_size,
                "sha256": digest,
                "url": previous.get("url", ""),
                "tanggal_unduh": previous.get("tanggal_unduh", ""),
            })

    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    empty = sum(not (r["url"] and r["tanggal_unduh"]) for r in rows)
    print(f"{OUTPUT}: {len(rows)} file, {empty} belum punya url/tanggal")


if __name__ == "__main__":
    main()
