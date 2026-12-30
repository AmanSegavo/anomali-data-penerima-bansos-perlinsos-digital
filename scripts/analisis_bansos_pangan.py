"""Analisis deskriptif & deteksi anomali BPS KPM dan Anggaran Bansos Pangan (2018-2024).

Metode dan kriteria ditetapkan SEBELUM melihat hasil lengkap:
- Tidak membandingkan jumlah absolut KPM antartahun (satuan/cakupan berubah).
- Indikator dihitung per provinsi dalam tahun yang sama:
    serapan_kpm = realisasi_kpm / rencana_kpm
    serapan_anggaran = realisasi_anggaran / rencana_anggaran
    selisih_rp_per_kpm = (realisasi_anggaran/realisasi_kpm) - (rencana_anggaran/rencana_kpm)
- Deteksi pencilan per tahun (pada serapan_kpm dan serapan_anggaran):
    * Utama: IQR Tukey fence (< Q1 - 1,5*IQR atau > Q3 + 1,5*IQR) bila IQR > 0.
    * Pembanding: Modified Z-score berbasis MAD (|Mz| > 3,5) bila MAD > 0.
- Bendera "perlu_diperiksa":
    * Melewati pagar IQR DAN |Mz| > 3,5 pada tahun yang sama, ATAU
    * Melewati pagar IQR pada >= 2 tahun (dihitung terpisah untuk 2019-2024 berlabel KPM;
      tahun 2018 berlabel "kepala keluarga" dilaporkan tersendiri).
- Bendera anomali adalah PETUNJUK AWAL, bukan bukti penyimpangan/salah sasaran.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR / "src"))

from perlinsos.pipeline import (  # noqa: E402
    PROCESSED_DIR,
    PROVINCES,
    RAW_DIR,
    normalize_province,
)

DEFAULT_RAW_DIR = RAW_DIR / "KPM dan anggaran bansos pangan"
DEFAULT_BPS_CSV = PROCESSED_DIR / "bps" / "provinsi_2020_2026.csv"
DEFAULT_OUT_DIR = PROCESSED_DIR / "bansos_pangan"
MISSING_TOKENS = {"", "-", "–", "—", "...", "..", "NA", "N/A"}
METRIC_COLS = ("serapan_kpm", "serapan_anggaran")
MAD_SCALE = 0.6745
MZ_THRESHOLD = 3.5
IQR_FACTOR = 1.5
MIN_IQR_YEARS = 2


def parse_value(raw: Any) -> float:
    """Ubah string numerik BPS ke float; token kosong menjadi NaN (tanpa imputasi)."""
    if raw is None or (isinstance(raw, float) and np.isnan(raw)):
        return float("nan")
    text = str(raw).strip().replace("%", "")
    if text.upper() in MISSING_TOKENS:
        return float("nan")
    # Tangani format integer murni (mis. "1959397") atau desimal titik/koma.
    if re.fullmatch(r"-?\d+", text):
        return float(int(text))
    if "," in text and "." in text:
        text = text.replace(".", "").replace(",", ".")
    elif "," in text:
        text = text.replace(",", ".")
    parsed = pd.to_numeric(text, errors="coerce")
    return float(parsed) if pd.notna(parsed) else float("nan")


def extract_year(file_path: Path) -> int:
    years = set(re.findall(r"(?<!\d)(20\d{2})(?!\d)", file_path.stem))
    if len(years) != 1:
        raise ValueError(
            f"Nama file '{file_path.name}' harus memuat tepat satu tahun, ditemukan: {sorted(years)}"
        )
    return int(years.pop())


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _safe_ratio(num: pd.Series, den: pd.Series) -> pd.Series:
    valid_den = den.where(den > 0)
    return num / valid_den


def load_year_csv(file_path: Path) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Baca satu CSV BPS KPM & anggaran bansos pangan, pisahkan baris non-provinsi."""
    year = extract_year(file_path)
    satuan_label = (
        "kepala_keluarga_2018"
        if "kepala keluarga" in file_path.name.lower() or year == 2018
        else "kpm"
    )
    rows: list[dict[str, Any]] = []
    ignored: list[str] = []

    with file_path.open(encoding="utf-8-sig", newline="") as handle:
        reader = list(csv.reader(handle))
    if not reader:
        raise ValueError(f"File kosong: {file_path.name}")

    header = reader[0]
    if len(header) < 5:
        raise ValueError(
            f"{file_path.name}: kolom kurang dari 5 (terbaca {len(header)}): {header}"
        )

    for raw_row in reader[1:]:
        if not raw_row or not any(cell.strip() for cell in raw_row):
            continue
        first = raw_row[0].strip()
        norm_name = normalize_province(first)
        if norm_name not in PROVINCES:
            ignored.append(first[:80])
            continue
        if len(raw_row) < 5:
            raise ValueError(f"{file_path.name}: baris {first!r} kurang dari 5 kolom")
        rows.append(
            {
                "tahun": year,
                "satuan_label": satuan_label,
                "provinsi": norm_name,
                "rencana_kpm": parse_value(raw_row[1]),
                "realisasi_kpm": parse_value(raw_row[2]),
                "rencana_anggaran_rp": parse_value(raw_row[3]),
                "realisasi_anggaran_rp": parse_value(raw_row[4]),
                "sumber_file": file_path.name,
            }
        )

    df = pd.DataFrame(rows)
    if df.empty:
        raise ValueError(f"{file_path.name}: tidak ada baris provinsi yang cocok")
    if df.duplicated(["tahun", "provinsi"]).any():
        dup = df.loc[df.duplicated(["tahun", "provinsi"], keep=False), "provinsi"].tolist()
        raise ValueError(f"{file_path.name}: provinsi duplikat ditemukan: {dup}")

    meta = {
        "file": file_path.name,
        "tahun": year,
        "satuan_label": satuan_label,
        "baris_provinsi": int(len(df)),
        "baris_diabaikan": ignored,
        "ukuran_byte": int(file_path.stat().st_size),
        "sha256": sha256_file(file_path),
    }
    return df, meta


def compute_ratios_and_flags(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Hitung rasio per baris serta deteksi pencilan IQR dan MAD per tahun."""
    out = df.copy()
    out["serapan_kpm"] = _safe_ratio(out["realisasi_kpm"], out["rencana_kpm"])
    out["serapan_anggaran"] = _safe_ratio(
        out["realisasi_anggaran_rp"], out["rencana_anggaran_rp"]
    )
    out["rencana_rp_per_kpm"] = _safe_ratio(
        out["rencana_anggaran_rp"], out["rencana_kpm"]
    )
    out["realisasi_rp_per_kpm"] = _safe_ratio(
        out["realisasi_anggaran_rp"], out["realisasi_kpm"]
    )
    out["selisih_rp_per_kpm"] = (
        out["realisasi_rp_per_kpm"] - out["rencana_rp_per_kpm"]
    )

    for metric in METRIC_COLS:
        out[f"{metric}_mz"] = np.nan
        out[f"{metric}_flag_iqr"] = False
        out[f"{metric}_flag_mad"] = False

    summary_rows: list[dict[str, Any]] = []
    for year, grp in out.groupby("tahun", sort=True):
        s_row: dict[str, Any] = {
            "tahun": int(year),
            "satuan_label": grp["satuan_label"].iloc[0],
            "n_provinsi": int(len(grp)),
            "median_rencana_rp_per_kpm": float(grp["rencana_rp_per_kpm"].median()),
            "median_realisasi_rp_per_kpm": float(grp["realisasi_rp_per_kpm"].median()),
            "total_rencana_anggaran_rp": float(grp["rencana_anggaran_rp"].sum(min_count=1)),
            "total_realisasi_anggaran_rp": float(grp["realisasi_anggaran_rp"].sum(min_count=1)),
        }
        for metric in METRIC_COLS:
            vals = grp[metric].dropna()
            if vals.empty:
                s_row[f"{metric}_q1"] = float("nan")
                s_row[f"{metric}_q3"] = float("nan")
                s_row[f"{metric}_iqr"] = float("nan")
                s_row[f"{metric}_mad"] = float("nan")
                s_row[f"{metric}_n_iqr"] = 0
                s_row[f"{metric}_n_mad"] = 0
                continue

            q1, med, q3 = np.nanpercentile(vals.to_numpy(float), [25, 50, 75])
            iqr = float(q3 - q1)
            mad = float(np.median(np.abs(vals.to_numpy(float) - med)))

            idx = vals.index
            series = vals
            if iqr > 0:
                low = q1 - IQR_FACTOR * iqr
                high = q3 + IQR_FACTOR * iqr
                iqr_flags = (series < low) | (series > high)
            else:
                low = float("nan")
                high = float("nan")
                iqr_flags = pd.Series(False, index=series.index)

            if mad > 0:
                mz = MAD_SCALE * (series - med) / mad
                mad_flags = mz.abs() > MZ_THRESHOLD
            else:
                mz = pd.Series(np.nan, index=series.index)
                mad_flags = pd.Series(False, index=series.index)

            out.loc[idx, f"{metric}_mz"] = mz
            out.loc[idx, f"{metric}_flag_iqr"] = iqr_flags.astype(bool)
            out.loc[idx, f"{metric}_flag_mad"] = mad_flags.astype(bool)

            s_row[f"{metric}_q1"] = float(q1)
            s_row[f"{metric}_median"] = float(med)
            s_row[f"{metric}_q3"] = float(q3)
            s_row[f"{metric}_iqr"] = iqr
            s_row[f"{metric}_batas_bawah"] = float(low)
            s_row[f"{metric}_batas_atas"] = float(high)
            s_row[f"{metric}_mad"] = mad
            s_row[f"{metric}_n_iqr"] = int(iqr_flags.sum())
            s_row[f"{metric}_n_mad"] = int(mad_flags.sum())

        summary_rows.append(s_row)

    # Hitung kemunculan bendera IQR per provinsi khusus 2019-2024 (label KPM).
    kpm_only = out[out["satuan_label"] == "kpm"]
    for metric in METRIC_COLS:
        counts = (
            kpm_only.groupby("provinsi")[f"{metric}_flag_iqr"].sum().astype(int)
        )
        out[f"{metric}_tahun_iqr_kpm_2019_2024"] = (
            out["provinsi"].map(counts).fillna(0).astype(int)
        )
        same_year_both = out[f"{metric}_flag_iqr"] & out[f"{metric}_flag_mad"]
        multi_year_iqr = (out["satuan_label"] == "kpm") & (
            out[f"{metric}_tahun_iqr_kpm_2019_2024"] >= MIN_IQR_YEARS
        ) & out[f"{metric}_flag_iqr"]
        out[f"{metric}_perlu_diperiksa"] = same_year_both | multi_year_iqr

    out["perlu_diperiksa"] = (
        out["serapan_kpm_perlu_diperiksa"] | out["serapan_anggaran_perlu_diperiksa"]
    )
    out = out.sort_values(["tahun", "provinsi"]).reset_index(drop=True)
    summary_df = pd.DataFrame(summary_rows).sort_values("tahun").reset_index(drop=True)
    return out, summary_df


def exploratory_spearman(
    df: pd.DataFrame, bps_csv: Path
) -> list[dict[str, Any]]:
    """Korelasi Spearman eksploratif per tahun (2020-2024) terhadap data BPS."""
    if not bps_csv.is_file():
        return []
    bps = pd.read_csv(bps_csv)
    merged = df.merge(
        bps[["provinsi", "tahun", "miskin_persen", "internet_persen"]],
        on=["provinsi", "tahun"],
        how="inner",
    )
    pairs = [
        ("serapan_kpm", "miskin_persen"),
        ("serapan_kpm", "internet_persen"),
        ("serapan_anggaran", "miskin_persen"),
        ("serapan_anggaran", "internet_persen"),
        ("realisasi_rp_per_kpm", "miskin_persen"),
    ]
    results: list[dict[str, Any]] = []
    for year, grp in merged.groupby("tahun", sort=True):
        if int(year) < 2019:
            continue
        for x_col, y_col in pairs:
            sub = grp[[x_col, y_col]].dropna()
            if len(sub) < 5 or sub[x_col].nunique() < 2 or sub[y_col].nunique() < 2:
                continue
            rho = sub[x_col].corr(sub[y_col], method="spearman")
            results.append(
                {
                    "tahun": int(year),
                    "x": x_col,
                    "y": y_col,
                    "n": int(len(sub)),
                    "rho_spearman": round(float(rho), 3),
                }
            )
    return results


def run_analysis(
    raw_dir: Path = DEFAULT_RAW_DIR,
    bps_csv: Path = DEFAULT_BPS_CSV,
    out_dir: Path = DEFAULT_OUT_DIR,
) -> dict[str, Any]:
    csv_files = sorted(raw_dir.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"Tidak ada CSV di: {raw_dir}")

    frames: list[pd.DataFrame] = []
    sources_meta: list[dict[str, Any]] = []
    for path in csv_files:
        frame, meta = load_year_csv(path)
        frames.append(frame)
        sources_meta.append(meta)

    combined = pd.concat(frames, ignore_index=True)
    result_df, summary_df = compute_ratios_and_flags(combined)
    spearman = exploratory_spearman(result_df, bps_csv)

    out_dir.mkdir(parents=True, exist_ok=True)
    data_out = out_dir / "bansos_pangan_2018_2024.csv"
    sum_out = out_dir / "ringkasan_tahunan.csv"
    rep_out = out_dir / "laporan_anomali.json"

    _atomic_write_text(data_out, result_df.to_csv(index=False))
    _atomic_write_text(sum_out, summary_df.to_csv(index=False))

    flagged = result_df[result_df["perlu_diperiksa"]].copy()
    flagged_records = [
        {
            "tahun": int(r.tahun),
            "satuan_label": str(r.satuan_label),
            "provinsi": str(r.provinsi),
            "serapan_kpm": None if pd.isna(r.serapan_kpm) else round(float(r.serapan_kpm), 4),
            "serapan_anggaran": (
                None if pd.isna(r.serapan_anggaran) else round(float(r.serapan_anggaran), 4)
            ),
            "selisih_rp_per_kpm": (
                None if pd.isna(r.selisih_rp_per_kpm) else round(float(r.selisih_rp_per_kpm), 0)
            ),
            "kpm_iqr": bool(r.serapan_kpm_flag_iqr),
            "kpm_mad": bool(r.serapan_kpm_flag_mad),
            "kpm_tahun_iqr_2019_2024": int(r.serapan_kpm_tahun_iqr_kpm_2019_2024),
            "anggaran_iqr": bool(r.serapan_anggaran_flag_iqr),
            "anggaran_mad": bool(r.serapan_anggaran_flag_mad),
            "anggaran_tahun_iqr_2019_2024": int(r.serapan_anggaran_tahun_iqr_kpm_2019_2024),
        }
        for r in flagged.itertuples()
    ]

    report = {
        "catatan_metode": (
            "Kriteria ditetapkan sebelum melihat hasil: IQR (1,5x) dan Modified Z-score "
            "(MAD, |Mz|>3,5) per tahun. Flag 'perlu_diperiksa' = petunjuk awal, bukan "
            "bukti penyimpangan atau salah sasaran."
        ),
        "total_baris": int(len(result_df)),
        "sumber_csv": sources_meta,
        "ringkasan_tahunan": json.loads(summary_df.to_json(orient="records")),
        "perlu_diperiksa": flagged_records,
        "spearman_eksploratif": spearman,
        "output_files": {
            "data_bersih": str(data_out),
            "ringkasan_tahunan": str(sum_out),
            "laporan_json": str(rep_out),
        },
    }
    _atomic_write_text(rep_out, json.dumps(report, indent=2, ensure_ascii=False))
    return report


def main() -> int:
    report = run_analysis()
    print(f"Total baris provinsi-tahun: {report['total_baris']}")
    print("\n=== RINGKASAN TAHUNAN (CEK SATUAN & JUMLAH PENCILAN) ===")
    for row in report["ringkasan_tahunan"]:
        print(
            f"{row['tahun']} ({row['satuan_label']:20s}) | n={row['n_provinsi']:2d} "
            f"| ren_rp/kpm={row['median_rencana_rp_per_kpm']:,.0f} "
            f"| real_rp/kpm={row['median_realisasi_rp_per_kpm']:,.0f} "
            f"| kpm(iqr={row['serapan_kpm_n_iqr']}, mad={row['serapan_kpm_n_mad']}) "
            f"| ang(iqr={row['serapan_anggaran_n_iqr']}, mad={row['serapan_anggaran_n_mad']})"
        )
    print(f"\n=== BENDERA PERLU DIPERIKSA ({len(report['perlu_diperiksa'])} baris) ===")
    for item in report["perlu_diperiksa"]:
        print(
            f"{item['tahun']} | {item['provinsi']:22s} "
            f"| serapan_kpm={item['serapan_kpm']} (iqr={item['kpm_iqr']}, mad={item['kpm_mad']}, thn={item['kpm_tahun_iqr_2019_2024']}) "
            f"| serapan_ang={item['serapan_anggaran']} (iqr={item['anggaran_iqr']}, mad={item['anggaran_mad']})"
        )
    if report["spearman_eksploratif"]:
        print("\n=== SPEARMAN EKSPLORATIF (2020-2024, bukan bukti sebab-akibat) ===")
        for sp in report["spearman_eksploratif"]:
            print(f"{sp['tahun']} | {sp['x']:20s} vs {sp['y']:16s} | n={sp['n']:2d} | rho={sp['rho_spearman']:+.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())