"""Tes offline untuk scripts/analisis_bansos_pangan.py (data tiruan)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import analisis_bansos_pangan as abp  # noqa: E402

HEADER = (
    "Provinsi,Rencana KPM,Realisasi KPM,Rencana Anggaran (Rp),Realisasi Anggaran (Rp)\n"
)


def test_parse_dan_buang_non_provinsi(tmp_path):
    csv_path = tmp_path / "Bansos Pangan Menurut Provinsi, 2024.csv"
    csv_path.write_text(
        HEADER
        + "Aceh,100,90,60000000,54000000\n"
        + "Kepulauan Bangka Belitung,50,-,30000000,-\n"
        + "Indonesia,150,90,90000000,54000000\n"
        + "Keterangan,,,,\n",
        encoding="utf-8-sig",
    )
    df, meta = abp.load_year_csv(csv_path)
    assert len(df) == 2
    assert set(df["provinsi"]) == {"ACEH", "KEP BANGKA BELITUNG"}
    assert df.loc[df["provinsi"] == "KEP BANGKA BELITUNG", "realisasi_kpm"].isna().all()
    assert meta["satuan_label"] == "kpm"
    assert meta["baris_diabaikan"] == ["Indonesia", "Keterangan"]


def test_deteksi_iqr_mad_dan_bendera():
    provs = [f"PROV_{i}" for i in range(10)]
    ratios = [0.95, 0.96, 0.97, 0.98, 0.98, 0.99, 1.00, 1.01, 1.02, 0.50]
    rows = []
    for year in (2022, 2023):
        for p, r in zip(provs, ratios):
            ren = 1000.0
            real = ren * r
            rows.append(
                {
                    "tahun": year,
                    "satuan_label": "kpm",
                    "provinsi": p,
                    "rencana_kpm": ren,
                    "realisasi_kpm": real,
                    "rencana_anggaran_rp": ren * 100.0,
                    "realisasi_anggaran_rp": real * 100.0,
                    "sumber_file": f"t_{year}.csv",
                }
            )
    out, summary = abp.compute_ratios_and_flags(pd.DataFrame(rows))
    assert len(summary) == 2
    flagged = out[out["perlu_diperiksa"]]
    assert set(flagged["provinsi"]) == {"PROV_9"}
    assert (flagged["serapan_kpm_flag_iqr"]).all()
    assert (flagged["serapan_kpm_flag_mad"]).all()
    assert (flagged["serapan_kpm_tahun_iqr_kpm_2019_2024"] == 2).all()


def test_label_2018_dipisah_dari_hitungan_kpm():
    provs = [f"PROV_{i}" for i in range(10)]
    ratios = [0.95, 0.96, 0.97, 0.98, 0.98, 0.99, 1.00, 1.01, 1.02, 0.50]
    rows = [
        {
            "tahun": 2018,
            "satuan_label": "kepala_keluarga_2018",
            "provinsi": p,
            "rencana_kpm": 1000.0,
            "realisasi_kpm": 1000.0 * r,
            "rencana_anggaran_rp": 100000.0,
            "realisasi_anggaran_rp": 100000.0 * r,
            "sumber_file": "t_2018.csv",
        }
        for p, r in zip(provs, ratios)
    ]
    out, _ = abp.compute_ratios_and_flags(pd.DataFrame(rows))
    assert (out["serapan_kpm_tahun_iqr_kpm_2019_2024"] == 0).all()
    # Tetap ditandai bila melewati IQR DAN MAD pada tahun 2018 itu sendiri.
    assert set(out.loc[out["perlu_diperiksa"], "provinsi"]) == {"PROV_9"}


def test_iqr_nol_dan_mad_nol_tidak_crash():
    rows = [
        {
            "tahun": 2024,
            "satuan_label": "kpm",
            "provinsi": f"PROV_{i}",
            "rencana_kpm": 100.0,
            "realisasi_kpm": 100.0,
            "rencana_anggaran_rp": 1000.0,
            "realisasi_anggaran_rp": 1000.0,
            "sumber_file": "t_2024.csv",
        }
        for i in range(5)
    ]
    out, _ = abp.compute_ratios_and_flags(pd.DataFrame(rows))
    assert not out["serapan_kpm_flag_iqr"].any()
    assert not out["serapan_kpm_flag_mad"].any()
    assert not out["perlu_diperiksa"].any()


def test_run_analysis_menulis_output_dan_spearman(tmp_path):
    raw_dir = tmp_path / "raw"
    raw_dir.mkdir()
    names = ["Aceh", "Bali", "Banten", "Bengkulu", "Gorontalo", "Jambi"]
    lines = [HEADER]
    for i, nm in enumerate(names):
        ren = 1000
        real = 900 + i * 20
        lines.append(f"{nm},{ren},{real},{ren*600},{real*600}\n")
    (raw_dir / "Bansos Pangan Menurut Provinsi, 2024.csv").write_text(
        "".join(lines), encoding="utf-8-sig"
    )
    bps_csv = tmp_path / "bps.csv"
    pd.DataFrame(
        {
            "provinsi": [n.upper() for n in names],
            "tahun": [2024] * len(names),
            "miskin_persen": [14.0, 4.0, 6.0, 13.0, 15.0, 7.0],
            "internet_persen": [85.0, 95.0, 93.0, 86.0, 82.0, 91.0],
        }
    ).to_csv(bps_csv, index=False)

    out_dir = tmp_path / "out"
    report = abp.run_analysis(raw_dir=raw_dir, bps_csv=bps_csv, out_dir=out_dir)
    assert report["total_baris"] == 6
    assert (out_dir / "bansos_pangan_2018_2024.csv").is_file()
    assert (out_dir / "ringkasan_tahunan.csv").is_file()
    saved = json.loads((out_dir / "laporan_anomali.json").read_text(encoding="utf-8"))
    assert len(saved["sumber_csv"][0]["sha256"]) == 64
    assert len(saved["spearman_eksploratif"]) == 4