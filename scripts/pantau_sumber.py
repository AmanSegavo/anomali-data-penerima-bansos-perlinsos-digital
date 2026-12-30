"""Pemantau sopan multi-sumber halaman publik Perlinsos Digital.

Hanya mengambil halaman publik tanpa login, mematuhi robots.txt, memberi jeda
per domain, membatasi ukuran respons, dan TIDAK mengambil data pribadi.
Keluaran disimpan lokal di data/processed/pantau_publik/ (tidak di-commit).

Contoh pakai:
    python -B scripts/pantau_sumber.py
    python -B scripts/pantau_sumber.py --kelompok portal_kemensos regulasi_bpk
    python -B scripts/pantau_sumber.py --config data/processed/pantau_publik/sumber_tambahan.json
    python -B scripts/pantau_sumber.py --dry-run
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from io import StringIO
from pathlib import Path
from typing import Any

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.getenv("PERLINSOS_DATA_DIR", PROJECT_DIR / "data"))
DEFAULT_OUT_DIR = DATA_DIR / "processed" / "pantau_publik"
WIB = timezone(timedelta(hours=7))
USER_AGENT = "PerlinsosResearchMonitor/1.0 (+public-docs-only; non-commercial)"
DOC_EXTENSIONS = (".pdf", ".csv", ".xlsx", ".xls")

# Hanya memuat URL publik yang sudah tercatat di repo/hasil verifikasi.
# Tambah URL resmi lain lewat JSON (--config) setelah URL kanonis dicek di browser.
DEFAULT_SOURCES: list[dict[str, str]] = [
    # Portal Kemensos
    {
        "kelompok": "portal_kemensos",
        "nama": "Beranda Perlinsos Kemensos",
        "url": "https://perlinsos.kemensos.go.id/",
    },
    {
        "kelompok": "portal_kemensos",
        "nama": "FAQ Perlinsos Kemensos",
        "url": "https://perlinsos.kemensos.go.id/faq",
    },
    {
        "kelompok": "portal_kemensos",
        "nama": "Portal Cek Bansos Kemensos",
        "url": "https://cekbansos.kemensos.go.id/",
    },
    {
        "kelompok": "portal_kemensos",
        "nama": "Portal Agen Perlinsos Kemensos",
        "url": "https://agent-perlinsos.kemensos.go.id",
    },
    # Regulasi (JDIH BPK RI)
    {
        "kelompok": "regulasi_bpk",
        "nama": "Inpres 4/2025 (DTSEN)",
        "url": "https://peraturan.bpk.go.id/Details/314649/inpres-no-4-tahun-2025-data-tunggal-sosial-dan-ekonomi-nasional",
    },
    {
        "kelompok": "regulasi_bpk",
        "nama": "Permensos 3/2025",
        "url": "https://peraturan.bpk.go.id/Details/323075/permensos-no-3-tahun-2025",
    },
    {
        "kelompok": "regulasi_bpk",
        "nama": "Permen PPN/Kepala Bappenas 7/2025",
        "url": "https://peraturan.bpk.go.id/Details/324453/permen-ppnkepala-bappenas-no-7-tahun-2025",
    },
    {
        "kelompok": "regulasi_bpk",
        "nama": "Permensos 8/2026 (PKH)",
        "url": "https://peraturan.bpk.go.id/Details/354099/permensos-no-8-tahun-2026",
    },
    {
        "kelompok": "regulasi_bpk",
        "nama": "Permensos 4/2023 (Program Sembako)",
        "url": "https://peraturan.bpk.go.id/Details/280471/permensos-no-4-tahun-2023",
    },
    {
        "kelompok": "regulasi_bpk",
        "nama": "UU 27/2022 (UU PDP)",
        "url": "https://peraturan.bpk.go.id/Details/229798/uu-no-27-tahun-2022",
    },
    # Statistik BPS
    {
        "kelompok": "statistik_bps",
        "nama": "BPS Persentase Penduduk Miskin",
        "url": "https://www.bps.go.id/id/statistics-table/2/MTkyIzI=/persentase-penduduk-miskin-menurut-provinsi-dan-daerah.html",
    },
    {
        "kelompok": "statistik_bps",
        "nama": "BPS Rumah Tangga Akses Internet",
        "url": "https://www.bps.go.id/id/statistics-table/2/Mzk4IzI=/persentase-rumah-tangga-yangpernah-mengakses-internet-dalam-3-bulan-terakhir-menurut-provinsi-dan-klasifikasi-daerah.html",
    },
    # Audit & Anggaran
    {
        "kelompok": "audit_anggaran",
        "nama": "BPK Rilis IHPS II 2025",
        "url": "https://www.bpk.go.id/news/bpk-sampaikan-hasil-pemeriksaan-ketahanan-pangan-dan-pembangunan-manusia-dalam-ihps-ii-tahun-2025-kepada-dpr",
    },
    {
        "kelompok": "audit_anggaran",
        "nama": "Kemenkeu RAPBN 2026",
        "url": "https://www.kemenkeu.go.id/informasi-publik/publikasi/berita-utama/rapur-apbn26-motor-pertumbuhan",
    },
    # Kajian independen
    {
        "kelompok": "kajian_independen",
        "nama": "World Bank Remote Areas Social Protection (2024)",
        "url": "https://openknowledge.worldbank.org/entities/publication/69283ae6-0787-404a-802f-7d6d71db2008",
    },
    # Jejak arsip publik
    {
        "kelompok": "arsip_web",
        "nama": "Wayback Availability Beranda Perlinsos",
        "url": "https://archive.org/wayback/available?url=https://perlinsos.kemensos.go.id/",
    },
    {
        "kelompok": "arsip_web",
        "nama": "Wayback Availability FAQ Perlinsos",
        "url": "https://archive.org/wayback/available?url=https://perlinsos.kemensos.go.id/faq",
    },
]

INVENTORY_FIELDS = [
    "id_bukti",
    "kelompok",
    "nama",
    "url",
    "tanggal_perolehan",
    "metode",
    "status_http",
    "content_type",
    "ukuran_byte",
    "sha256",
    "sha256_isi",
    "status_perubahan",
    "jumlah_tautan_dokumen",
    "file",
    "status_verifikasi",
    "keterbatasan",
]

DOC_FIELDS = [
    "tanggal_terdeteksi",
    "kelompok",
    "sumber_nama",
    "sumber_url",
    "dokumen_url",
    "teks_tautan",
]


class _DocLinkParser(HTMLParser):
    """Ekstrak tautan dokumen publik (PDF/CSV/XLS/XLSX) dari HTML."""

    def __init__(self, base_url: str) -> None:
        super().__init__()
        self.base_url = base_url
        self._href: str | None = None
        self._text: list[str] = []
        self.links: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "a":
            attr_map = dict(attrs)
            href = attr_map.get("href")
            if href:
                self._href = urllib.parse.urljoin(self.base_url, href.strip())
                self._text = []

    def handle_data(self, data: str) -> None:
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "a" and self._href is not None:
            parsed = urllib.parse.urlparse(self._href)
            if parsed.scheme in {"http", "https"}:
                if parsed.path.lower().endswith(DOC_EXTENSIONS):
                    label = " ".join("".join(self._text).split())[:160]
                    self.links.append((self._href, label))
            self._href = None
            self._text = []


def load_sources(
    config_path: Path | None = None,
    kelompok: list[str] | None = None,
) -> list[dict[str, str]]:
    """Muat sumber bawaan + opsional JSON tambahan, lalu filter per kelompok."""
    sources = [dict(item) for item in DEFAULT_SOURCES]
    if config_path is not None and config_path.is_file():
        extra = json.loads(config_path.read_text(encoding="utf-8"))
        if not isinstance(extra, list):
            raise ValueError("File config sumber harus berupa list JSON objek.")
        seen = {item["url"] for item in sources}
        for item in extra:
            if not isinstance(item, dict) or not {"kelompok", "nama", "url"} <= set(item):
                raise ValueError(
                    "Setiap entri config harus memiliki field: kelompok, nama, url."
                )
            url = str(item["url"]).strip()
            parsed = urllib.parse.urlparse(url)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                raise ValueError(f"URL tidak valid: {url}")
            if url not in seen:
                sources.append(
                    {
                        "kelompok": str(item["kelompok"]).strip(),
                        "nama": str(item["nama"]).strip(),
                        "url": url,
                    }
                )
                seen.add(url)
    if kelompok:
        allowed = set(kelompok)
        sources = [s for s in sources if s["kelompok"] in allowed]
    return sources


def extract_content_signature(body: bytes, content_type: str) -> tuple[str, str]:
    """Kembalikan (sha256_raw, sha256_isi_dinormalisasi)."""
    raw_hash = hashlib.sha256(body).hexdigest()
    ctype = content_type.lower()

    if "json" in ctype:
        try:
            obj = json.loads(body.decode("utf-8", errors="replace"))
            norm = json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")
            return raw_hash, hashlib.sha256(norm).hexdigest()
        except (ValueError, TypeError):
            return raw_hash, raw_hash

    if "html" in ctype:
        html = body.decode("utf-8", errors="replace")
        found = re.search(
            r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S
        )
        text = re.sub(
            r"<(script|style)\b.*?</\1\s*>", " ", html, flags=re.S | re.I
        )
        text = " ".join(re.sub(r"<[^>]+>", " ", text).split())
        props_part = ""
        if found:
            try:
                props = json.loads(found.group(1)).get("props")
                props_part = json.dumps(props, sort_keys=True, ensure_ascii=False)
            except (ValueError, TypeError):
                props_part = found.group(1).strip()
        payload = f"{text}\n__NEXT_PROPS__\n{props_part}".encode("utf-8")
        return raw_hash, hashlib.sha256(payload).hexdigest()

    return raw_hash, raw_hash


def extract_document_links(
    body: bytes, base_url: str, content_type: str
) -> list[tuple[str, str]]:
    """Ekstrak tautan dokumen unik (PDF/CSV/XLS/XLSX) dari HTML."""
    if "html" not in content_type.lower():
        return []
    parser = _DocLinkParser(base_url)
    parser.feed(body.decode("utf-8", errors="replace"))
    unique: dict[str, str] = {}
    for url, label in parser.links:
        unique.setdefault(url, label)
    return list(unique.items())


def fetch_robots_text(origin: str, timeout: int = 15) -> tuple[int | None, str]:
    """Ambil /robots.txt sekali per host. Kembalikan (status_http, isi_atau_alasan)."""
    robots_url = f"{origin}/robots.txt"
    req = urllib.request.Request(robots_url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return int(resp.status), resp.read(200_000).decode("utf-8", errors="replace")
    except urllib.error.HTTPError as err:
        return err.code, f"HTTP {err.code}"
    except OSError as err:
        return None, str(err)


def check_robots_rule(
    url: str,
    robots_cache: dict[str, tuple[urllib.robotparser.RobotFileParser | None, bool, str]],
    timeout: int = 15,
) -> tuple[bool, str]:
    """Evaluasi robots.txt per path dengan cache unduhan satu kali per origin."""
    parsed = urllib.parse.urlparse(url)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    if origin not in robots_cache:
        code, payload = fetch_robots_text(origin, timeout=timeout)
        if code == 404:
            robots_cache[origin] = (None, True, "robots.txt tidak ada (404)")
        elif code == 200:
            rp = urllib.robotparser.RobotFileParser()
            rp.parse(payload.splitlines())
            robots_cache[origin] = (rp, False, "robots.txt")
        else:
            robots_cache[origin] = (None, False, f"gagal baca robots.txt ({payload})")
    rp, allow_all, note = robots_cache[origin]
    if allow_all:
        return True, note
    if rp is None:
        return False, note
    allowed = rp.can_fetch(USER_AGENT, url)
    return allowed, ("diizinkan robots.txt" if allowed else "dilarang robots.txt")


def fetch_url(
    url: str,
    timeout: int = 45,
    max_bytes: int = 5 * 1024 * 1024,
) -> tuple[int, str, bytes]:
    """Unduh satu URL publik tanpa login dengan batas ukuran respons."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        ctype = resp.headers.get_content_type()
        data = resp.read(max_bytes + 1)
        if len(data) > max_bytes:
            raise ValueError(f"ukuran respons melebihi batas {max_bytes} byte")
        return int(resp.status), ctype, data


def _read_previous_content_hashes(inventory_path: Path) -> dict[str, str]:
    """Ambil sha256_isi terakhir per URL yang berhasil diarsipkan."""
    latest: dict[str, tuple[str, str]] = {}
    if not inventory_path.is_file():
        return {}
    with inventory_path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row.get("sha256_isi") and row.get("url"):
                ts = row.get("tanggal_perolehan", "")
                url = row["url"]
                if url not in latest or ts >= latest[url][0]:
                    latest[url] = (ts, row["sha256_isi"])
    return {url: val[1] for url, val in latest.items()}


def _suffix_for(content_type: str) -> str:
    ctype = content_type.lower()
    if "html" in ctype:
        return ".html"
    if "json" in ctype:
        return ".json"
    if "pdf" in ctype:
        return ".pdf"
    if "csv" in ctype:
        return ".csv"
    return ".bin"


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def monitor_sources(
    sources: list[dict[str, str]],
    out_dir: Path = DEFAULT_OUT_DIR,
    delay_seconds: float = 3.0,
    timeout: int = 45,
    max_bytes: int = 5 * 1024 * 1024,
    respect_robots: bool = True,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Jalankan satu batch pemantauan sopan (aman untuk paralel beda kelompok)."""
    archive_dir = out_dir / "arsip"
    inventory_path = out_dir / "inventaris_pantau.csv"
    prev_hashes = _read_previous_content_hashes(inventory_path)

    robots_cache: dict[str, tuple[urllib.robotparser.RobotFileParser | None, bool, str]] = {}
    last_hit: dict[str, float] = {}
    rows: list[dict[str, Any]] = []
    docs: list[dict[str, str]] = []

    for src in sources:
        url = src["url"]
        host = urllib.parse.urlparse(url).netloc.lower()
        now_str = datetime.now(WIB).isoformat(timespec="seconds")

        if dry_run:
            rows.append(
                {
                    "id_bukti": "",
                    "kelompok": src["kelompok"],
                    "nama": src["nama"],
                    "url": url,
                    "tanggal_perolehan": now_str,
                    "metode": "dry-run (tanpa permintaan HTTP)",
                    "status_http": "",
                    "content_type": "",
                    "ukuran_byte": "",
                    "sha256": "",
                    "sha256_isi": "",
                    "status_perubahan": "DRY_RUN",
                    "jumlah_tautan_dokumen": 0,
                    "file": "",
                    "status_verifikasi": "Belum diverifikasi",
                    "keterbatasan": "simulasi saja",
                }
            )
            continue

        if respect_robots:
            allowed, note = check_robots_rule(url, robots_cache, timeout=min(timeout, 15))
            if not allowed:
                rows.append(
                    {
                        "id_bukti": "",
                        "kelompok": src["kelompok"],
                        "nama": src["nama"],
                        "url": url,
                        "tanggal_perolehan": now_str,
                        "metode": "pemeriksaan robots.txt",
                        "status_http": "",
                        "content_type": "",
                        "ukuran_byte": "",
                        "sha256": "",
                        "sha256_isi": "",
                        "status_perubahan": "DIBATASI_ROBOTS",
                        "jumlah_tautan_dokumen": 0,
                        "file": "",
                        "status_verifikasi": "Belum diverifikasi",
                        "keterbatasan": f"dilewati: {note}",
                    }
                )
                continue

        elapsed = time.monotonic() - last_hit.get(host, 0.0)
        if host in last_hit and elapsed < delay_seconds:
            time.sleep(delay_seconds - elapsed)
        last_hit[host] = time.monotonic()

        try:
            status, ctype, body = fetch_url(url, timeout=timeout, max_bytes=max_bytes)
            if not body:
                raise ValueError("isi respons kosong")
        except urllib.error.HTTPError as err:
            rows.append(
                {
                    "id_bukti": "",
                    "kelompok": src["kelompok"],
                    "nama": src["nama"],
                    "url": url,
                    "tanggal_perolehan": now_str,
                    "metode": "unduh HTTP tanpa login",
                    "status_http": err.code,
                    "content_type": "",
                    "ukuran_byte": "",
                    "sha256": "",
                    "sha256_isi": "",
                    "status_perubahan": "GAGAL",
                    "jumlah_tautan_dokumen": 0,
                    "file": "",
                    "status_verifikasi": "Belum diverifikasi",
                    "keterbatasan": f"HTTP {err.code} ({err.reason}); tidak di-retry agresif",
                }
            )
            continue
        except (OSError, ValueError) as err:
            rows.append(
                {
                    "id_bukti": "",
                    "kelompok": src["kelompok"],
                    "nama": src["nama"],
                    "url": url,
                    "tanggal_perolehan": now_str,
                    "metode": "unduh HTTP tanpa login",
                    "status_http": "",
                    "content_type": "",
                    "ukuran_byte": "",
                    "sha256": "",
                    "sha256_isi": "",
                    "status_perubahan": "GAGAL",
                    "jumlah_tautan_dokumen": 0,
                    "file": "",
                    "status_verifikasi": "Belum diverifikasi",
                    "keterbatasan": f"gagal unduh: {err}",
                }
            )
            continue

        now = datetime.now(WIB)
        raw_hash, content_hash = extract_content_signature(body, ctype)
        prev_hash = prev_hashes.get(url)
        if prev_hash is None:
            change_status = "BARU"
        elif prev_hash == content_hash:
            change_status = "SAMA_ISI"
        else:
            change_status = "BERUBAH_ISI"

        evidence_id = f"P-{now:%Y%m%dT%H%M%S}-{raw_hash[:8]}"
        archive_dir.mkdir(parents=True, exist_ok=True)
        artifact_path = archive_dir / f"{evidence_id}{_suffix_for(ctype)}"
        artifact_path.write_bytes(body)

        try:
            rel_file = artifact_path.relative_to(PROJECT_DIR).as_posix()
        except ValueError:
            rel_file = str(artifact_path)

        found_links = extract_document_links(body, url, ctype)
        for doc_url, label in found_links:
            docs.append(
                {
                    "tanggal_terdeteksi": now.isoformat(timespec="seconds"),
                    "kelompok": src["kelompok"],
                    "sumber_nama": src["nama"],
                    "sumber_url": url,
                    "dokumen_url": doc_url,
                    "teks_tautan": label,
                }
            )

        note = (
            "konten dinamis JavaScript/gambar tidak dirender"
            if "html" in ctype.lower()
            else "snapshot respons publik"
        )
        rows.append(
            {
                "id_bukti": evidence_id,
                "kelompok": src["kelompok"],
                "nama": src["nama"],
                "url": url,
                "tanggal_perolehan": now.isoformat(timespec="seconds"),
                "metode": "unduh HTTP tanpa login",
                "status_http": status,
                "content_type": ctype,
                "ukuran_byte": len(body),
                "sha256": raw_hash,
                "sha256_isi": content_hash,
                "status_perubahan": change_status,
                "jumlah_tautan_dokumen": len(found_links),
                "file": rel_file,
                "status_verifikasi": "Belum diverifikasi",
                "keterbatasan": note,
            }
        )

    return {"rows": rows, "docs": docs}


def write_consolidated_outputs(
    rows: list[dict[str, Any]],
    docs: list[dict[str, str]],
    out_dir: Path = DEFAULT_OUT_DIR,
) -> dict[str, Any]:
    """Tulis inventaris kumulatif, daftar dokumen unik, dan laporan JSON atomik."""
    out_dir.mkdir(parents=True, exist_ok=True)
    inventory_path = out_dir / "inventaris_pantau.csv"
    docs_path = out_dir / "kandidat_dokumen.csv"
    now = datetime.now(WIB)

    live_rows = [r for r in rows if r.get("status_perubahan") != "DRY_RUN"]
    if live_rows:
        existing_text = (
            inventory_path.read_text(encoding="utf-8") if inventory_path.is_file() else ""
        )
        if existing_text and not existing_text.endswith("\n"):
            existing_text += "\n"
        buf = StringIO()
        writer = csv.DictWriter(buf, fieldnames=INVENTORY_FIELDS, lineterminator="\n")
        if not existing_text:
            writer.writeheader()
        writer.writerows(live_rows)
        _atomic_write_text(inventory_path, existing_text + buf.getvalue())

    existing_docs: dict[str, dict[str, str]] = {}
    if docs_path.is_file():
        with docs_path.open(newline="", encoding="utf-8") as handle:
            for item in csv.DictReader(handle):
                existing_docs[item["dokumen_url"]] = item
    new_doc_urls: list[str] = []
    for doc in docs:
        if doc["dokumen_url"] not in existing_docs:
            existing_docs[doc["dokumen_url"]] = doc
            new_doc_urls.append(doc["dokumen_url"])
    if docs or docs_path.is_file():
        buf = StringIO()
        writer = csv.DictWriter(buf, fieldnames=DOC_FIELDS, lineterminator="\n")
        writer.writeheader()
        for key in sorted(existing_docs):
            writer.writerow(existing_docs[key])
        _atomic_write_text(docs_path, buf.getvalue())

    counts: dict[str, int] = {}
    for r in rows:
        key = str(r.get("status_perubahan", ""))
        counts[key] = counts.get(key, 0) + 1

    summary = {
        "waktu_wib": now.isoformat(timespec="seconds"),
        "total_sumber": len(rows),
        "ringkasan_status": counts,
        "url_berubah": [r["url"] for r in rows if r.get("status_perubahan") == "BERUBAH_ISI"],
        "url_gagal_atau_dibatasi": [
            {"url": r["url"], "status": r["status_perubahan"], "detail": r["keterbatasan"]}
            for r in rows
            if r.get("status_perubahan") in {"GAGAL", "DIBATASI_ROBOTS"}
        ],
        "tautan_dokumen_baru": new_doc_urls,
        "file_inventaris": str(inventory_path),
        "file_kandidat_dokumen": str(docs_path),
    }
    report_text = json.dumps(summary, indent=2, ensure_ascii=False)
    _atomic_write_text(out_dir / f"laporan_{now:%Y%m%dT%H%M%S}.json", report_text)
    _atomic_write_text(out_dir / "laporan_terakhir.json", report_text)
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="JSON daftar sumber tambahan")
    parser.add_argument("--kelompok", nargs="*", help="Filter kelompok sumber")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--delay", type=float, default=3.0)
    parser.add_argument("--timeout", type=int, default=45)
    parser.add_argument("--max-bytes", type=int, default=5 * 1024 * 1024)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--abaikan-robots",
        action="store_true",
        help="Lewati cek robots.txt hanya bila izin sudah diverifikasi manual",
    )
    args = parser.parse_args(argv)

    sources = load_sources(config_path=args.config, kelompok=args.kelompok)
    result = monitor_sources(
        sources=sources,
        out_dir=args.out_dir,
        delay_seconds=args.delay,
        timeout=args.timeout,
        max_bytes=args.max_bytes,
        respect_robots=not args.abaikan_robots,
        dry_run=args.dry_run,
    )
    summary = write_consolidated_outputs(
        result["rows"], result["docs"], out_dir=args.out_dir
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())