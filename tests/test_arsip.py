"""Tes tanpa jaringan."""
import csv
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import arsip_halaman as a  # noqa: E402


def test_arsip_dicatat_dan_gagal_tidak_dicatat(tmp_path, monkeypatch):
    def fake(url):
        if "gagal" in url:
            raise OSError("403")
        return 200, "text/html", b"<p>isi</p>"

    monkeypatch.setattr(a, "fetch", fake)
    monkeypatch.setattr(a, "PROJECT_DIR", tmp_path)
    monkeypatch.setattr(a, "RAW_DIR", tmp_path / "data" / "bukti")
    monkeypatch.setattr(a, "INVENTORY", tmp_path / "docs" / "inventaris.csv")

    assert a.main(["https://contoh/faq", "https://contoh/gagal"]) == 1
    with a.INVENTORY.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 1
    assert rows[0]["sha256"] == hashlib.sha256(b"<p>isi</p>").hexdigest()
    assert (tmp_path / rows[0]["file"]).read_bytes() == b"<p>isi</p>"
