"""Arsipkan halaman publik dan catat ke inventaris bukti (rencana penelitian bagian 9).

Hanya mengambil halaman yang terbuka tanpa login. Salinan disimpan lokal di
data/bukti/ (tidak di-commit); inventarisnya di docs/inventaris_bukti.csv.
"""
import argparse
import csv
import hashlib
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_DIR / "data" / "bukti"
INVENTORY = PROJECT_DIR / "docs" / "inventaris_bukti.csv"
URLS = [
    "https://perlinsos.kemensos.go.id/",
    "https://perlinsos.kemensos.go.id/faq",
    "https://cekbansos.kemensos.go.id/",
]
FIELDS = ["id_bukti", "kategori", "url", "tanggal_perolehan", "metode",
          "status_http", "ukuran_byte", "sha256", "file",
          "status_verifikasi", "keterbatasan"]
WIB = timezone(timedelta(hours=7))


def fetch(url: str) -> tuple[int, str, bytes]:
    request = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0 (arsip penelitian Perlinsos)"}
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.status, response.headers.get_content_type(), response.read()


def archive(url: str) -> dict:
    status, content_type, body = fetch(url)
    if not body:
        raise ValueError("isi halaman kosong")
    now = datetime.now(WIB)
    digest = hashlib.sha256(body).hexdigest()
    suffix = ".html" if content_type == "text/html" else ".bin"
    evidence_id = f"B-{now:%Y%m%dT%H%M%S}-{digest[:8]}"
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    path = RAW_DIR / f"{evidence_id}{suffix}"
    path.write_bytes(body)
    return {
        "id_bukti": evidence_id,
        "kategori": "Dokumen publik",
        "url": url,
        "tanggal_perolehan": now.isoformat(timespec="seconds"),
        "metode": "unduh HTTP tanpa login",
        "status_http": status,
        "ukuran_byte": len(body),
        "sha256": digest,
        "file": path.relative_to(PROJECT_DIR).as_posix(),
        "status_verifikasi": "Belum diverifikasi",
        "keterbatasan": "HTML dari server; gambar dan konten JavaScript tidak ikut",
    }


def append(row: dict) -> None:
    INVENTORY.parent.mkdir(parents=True, exist_ok=True)
    new = not INVENTORY.exists()
    with INVENTORY.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        if new:
            writer.writeheader()
        writer.writerow(row)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", nargs="*", default=URLS)
    failed = 0
    for url in parser.parse_args(argv).url:
        try:
            row = archive(url)
        except (OSError, ValueError) as error:
            print(f"[GAGAL] {url}: {error}")
            failed += 1
            continue
        append(row)
        print(f"[OK] {url} -> {row['file']} ({row['ukuran_byte']} byte)")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
