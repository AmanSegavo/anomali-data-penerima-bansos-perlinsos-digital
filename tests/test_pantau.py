"""Tes offline untuk scripts/pantau_sumber.py (tanpa jaringan)."""
from __future__ import annotations

import csv
import json
import sys
import urllib.error
from email.message import Message
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import pantau_sumber as ps  # noqa: E402


def test_load_sources_dan_filter_kelompok(tmp_path):
    cfg = tmp_path / "extra.json"
    cfg.write_text(
        json.dumps([
            {
                "kelompok": "uji_ekstra",
                "nama": "Dokumen Uji",
                "url": "https://contoh.go.id/rilis",
            }
        ]),
        encoding="utf-8",
    )
    items = ps.load_sources(config_path=cfg, kelompok=["uji_ekstra"])
    assert len(items) == 1
    assert items[0]["url"] == "https://contoh.go.id/rilis"


def test_signature_html_abaikan_script_dinamis():
    a = b'<p>Isi tetap</p><script src="tok1.js"></script>'
    b = b'<p>Isi tetap</p><script src="tok2.js"></script>'
    raw_a, isi_a = ps.extract_content_signature(a, "text/html")
    raw_b, isi_b = ps.extract_content_signature(b, "text/html")
    assert raw_a != raw_b
    assert isi_a == isi_b


def test_signature_next_data_deteksi_perubahan():
    a = b'<p>FAQ</p><script id="__NEXT_DATA__" type="application/json">{"props":{"v":1}}</script>'
    b = b'<p>FAQ</p><script id="__NEXT_DATA__" type="application/json">{"props":{"v":2}}</script>'
    _, isi_a = ps.extract_content_signature(a, "text/html")
    _, isi_b = ps.extract_content_signature(b, "text/html")
    assert isi_a != isi_b


def test_extract_document_links_deteksi_pdf_dan_csv():
    html = (
        b'<a href="/files/ihps_2026.pdf">Unduh IHPS</a>'
        b'<a href="https://contoh.go.id/data.csv">Data CSV</a>'
        b'<a href="/tentang">Tentang</a>'
    )
    links = ps.extract_document_links(html, "https://www.bpk.go.id/news/", "text/html")
    urls = [u for u, _ in links]
    assert "https://www.bpk.go.id/files/ihps_2026.pdf" in urls
    assert "https://contoh.go.id/data.csv" in urls
    assert all("/tentang" not in u for u in urls)


def test_monitor_baru_sama_berubah_dan_robots(tmp_path, monkeypatch):
    pages = {
        "https://contoh.go.id/a": (200, "text/html", b'<p>Versi 1</p><a href="x.pdf">PDF</a>'),
        "https://contoh.go.id/b": (200, "text/html", b"<p>Dilarang</p>"),
    }

    monkeypatch.setattr(
        ps,
        "fetch_robots_text",
        lambda origin, timeout=15: (200, "User-agent: *\nDisallow: /b\n"),
    )
    monkeypatch.setattr(ps, "fetch_url", lambda url, timeout=45, max_bytes=5 * 1024 * 1024: pages[url])

    sources = [
        {"kelompok": "uji", "nama": "A", "url": "https://contoh.go.id/a"},
        {"kelompok": "uji", "nama": "B", "url": "https://contoh.go.id/b"},
    ]

    r1 = ps.monitor_sources(sources, out_dir=tmp_path, delay_seconds=0.0)
    s1 = ps.write_consolidated_outputs(r1["rows"], r1["docs"], out_dir=tmp_path)
    assert s1["ringkasan_status"]["BARU"] == 1
    assert s1["ringkasan_status"]["DIBATASI_ROBOTS"] == 1
    assert s1["tautan_dokumen_baru"] == ["https://contoh.go.id/x.pdf"]

    pages["https://contoh.go.id/a"] = (
        200, "text/html", b'<p>Versi 1</p><script>1</script><a href="x.pdf">PDF</a>'
    )
    r2 = ps.monitor_sources(sources, out_dir=tmp_path, delay_seconds=0.0)
    s2 = ps.write_consolidated_outputs(r2["rows"], r2["docs"], out_dir=tmp_path)
    assert s2["ringkasan_status"]["SAMA_ISI"] == 1
    assert s2["tautan_dokumen_baru"] == []

    pages["https://contoh.go.id/a"] = (200, "text/html", b"<p>Versi 2</p>")
    r3 = ps.monitor_sources(sources, out_dir=tmp_path, delay_seconds=0.0)
    s3 = ps.write_consolidated_outputs(r3["rows"], r3["docs"], out_dir=tmp_path)
    assert s3["ringkasan_status"]["BERUBAH_ISI"] == 1
    assert s3["url_berubah"] == ["https://contoh.go.id/a"]

    with (tmp_path / "inventaris_pantau.csv").open(encoding="utf-8") as handle:
        assert len(list(csv.DictReader(handle))) == 6


def test_dry_run_dan_http_403(tmp_path, monkeypatch):
    sources = [{"kelompok": "uji", "nama": "X", "url": "https://contoh.go.id/x"}]
    r_dry = ps.monitor_sources(sources, out_dir=tmp_path, dry_run=True)
    s_dry = ps.write_consolidated_outputs(r_dry["rows"], r_dry["docs"], out_dir=tmp_path)
    assert s_dry["ringkasan_status"]["DRY_RUN"] == 1
    assert not (tmp_path / "inventaris_pantau.csv").exists()

    monkeypatch.setattr(
        ps, "fetch_robots_text", lambda origin, timeout=15: (404, "HTTP 404")
    )

    def raise_403(url, timeout=45, max_bytes=5 * 1024 * 1024):
        raise urllib.error.HTTPError(url, 403, "Forbidden", Message(), None)

    monkeypatch.setattr(ps, "fetch_url", raise_403)
    r_err = ps.monitor_sources(sources, out_dir=tmp_path, delay_seconds=0.0)
    s_err = ps.write_consolidated_outputs(r_err["rows"], r_err["docs"], out_dir=tmp_path)
    assert s_err["ringkasan_status"]["GAGAL"] == 1
    assert s_err["url_gagal_atau_dibatasi"][0]["detail"].startswith("HTTP 403")