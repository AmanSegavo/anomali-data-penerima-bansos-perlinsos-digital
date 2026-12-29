"""Periksa keutuhan arsip halaman, lalu bandingkan isinya per URL.

Tanpa --batas: dua arsip terakhir. Dengan --batas 2027-01-01: arsip terakhir
sebelum tanggal itu lawan arsip terakhir pada atau sesudahnya (waktu WIB).

Yang dibandingkan hanya teks terlihat dan data Next.js (__NEXT_DATA__ props);
gambar dan file JavaScript luar tidak ikut.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
INVENTORY = PROJECT_DIR / "docs" / "inventaris_bukti.csv"


def isi(body: bytes) -> tuple[str, object]:
    """Kembalikan (teks terlihat, props Next.js atau None)."""
    html = body.decode("utf-8", errors="replace")
    found = re.search(
        r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S
    )
    text = re.sub(r"<(script|style)\b.*?</\1\s*>", " ", html,
                  flags=re.S | re.I)
    text = " ".join(re.sub(r"<[^>]+>", " ", text).split())
    props = json.loads(found.group(1)).get("props") if found else None
    return text, props


def baca_utuh(row: dict) -> bytes | None:
    """Isi file bila ada dan hash-nya cocok dengan inventaris."""
    path = PROJECT_DIR / row["file"]
    if not path.is_file():
        return None
    body = path.read_bytes()
    return body if hashlib.sha256(body).hexdigest() == row["sha256"] else None


def pilih(rows: list[dict], batas: str | None) -> tuple[dict, dict] | None:
    rows = sorted(rows, key=lambda r: r["tanggal_perolehan"])
    if batas is None:
        return (rows[-2], rows[-1]) if len(rows) > 1 else None
    before = [r for r in rows if r["tanggal_perolehan"] < batas]
    after = [r for r in rows if r["tanggal_perolehan"] >= batas]
    return (before[-1], after[-1]) if before and after else None


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batas", help="tanggal pemisah, YYYY-MM-DD")
    batas = parser.parse_args(argv).batas

    with INVENTORY.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    rusak = [r["id_bukti"] for r in rows if baca_utuh(r) is None]
    print(f"Keutuhan: {len(rows) - len(rusak)} dari {len(rows)} file cocok")
    for evidence_id in rusak:
        print(f"  HILANG atau BERUBAH: {evidence_id}")

    failed = bool(rusak)
    for url in dict.fromkeys(r["url"] for r in rows):
        pair = pilih([r for r in rows if r["url"] == url], batas)
        print(f"\n{url}")
        if pair is None:
            print("  belum ada pasangan arsip untuk dibandingkan")
            failed = True
            continue
        bodies = [baca_utuh(r) for r in pair]
        if None in bodies:
            print("  tidak dibandingkan: file arsip hilang atau berubah")
            continue
        (text_a, data_a), (text_b, data_b) = map(isi, bodies)
        print(f"  {pair[0]['tanggal_perolehan']} -> "
              f"{pair[1]['tanggal_perolehan']}")
        print(f"  teks terlihat: {'sama' if text_a == text_b else 'BERBEDA'}")
        if data_a is None and data_b is None:
            print("  data Next.js : tidak ada")
        else:
            print(f"  data Next.js : {'sama' if data_a == data_b else 'BERBEDA'}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
