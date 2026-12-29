"""Tes memakai halaman TIRUAN."""
import csv
import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import banding_arsip as b  # noqa: E402


def page(token, answer):
    return (
        f'<p>Halo</p><script src="{token}.js"></script>'
        '<script id="__NEXT_DATA__" type="application/json">'
        f'{{"props": {{"jawab": "{answer}"}}}}</script>'
    ).encode()


@pytest.fixture
def archive(tmp_path, monkeypatch):
    rows = []
    for name, date, answer in [("a", "2026-12-30", "lama"),
                               ("b", "2027-01-02", "baru"),
                               ("c", "2027-01-03", "baru")]:
        body = page(name, answer)
        (tmp_path / f"{name}.html").write_bytes(body)
        rows.append({"id_bukti": name, "url": "u",
                     "tanggal_perolehan": f"{date}T10:00:00+07:00",
                     "sha256": hashlib.sha256(body).hexdigest(),
                     "file": f"{name}.html"})
    inventory = tmp_path / "inventaris.csv"
    with inventory.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    monkeypatch.setattr(b, "PROJECT_DIR", tmp_path)
    monkeypatch.setattr(b, "INVENTORY", inventory)
    return tmp_path


def test_dua_terakhir_sama(archive, capsys):
    assert b.main([]) == 0
    out = capsys.readouterr().out
    assert "3 dari 3" in out and "BERBEDA" not in out


def test_batas_menemukan_jawaban_berubah(archive, capsys):
    assert b.main(["--batas", "2027-01-01"]) == 0
    out = capsys.readouterr().out
    assert "teks terlihat: sama" in out
    assert "data Next.js : BERBEDA" in out


def test_file_diubah_tidak_dibandingkan(archive, capsys):
    (archive / "c.html").write_bytes(b"diubah")
    assert b.main([]) == 1
    out = capsys.readouterr().out
    assert "HILANG atau BERUBAH: c" in out and "tidak dibandingkan" in out


def test_batas_tanpa_arsip_sesudahnya(archive):
    assert b.main(["--batas", "2027-02-01"]) == 1
