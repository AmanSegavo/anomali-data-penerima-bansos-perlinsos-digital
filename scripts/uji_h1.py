"""Uji H1: provinsi lebih miskin cenderung berakses internet lebih rendah.

Aturan keputusan mengikuti docs/01-research-plan.md (ditetapkan sebelum analisis):
Spearman per tahun 2020-2025; satu tahun memenuhi syarat bila rho <= -0,40 dan
seluruh interval 95% bootstrap antarprovinsi di bawah 0; H1 didukung bila
minimal 5 dari 6 tahun memenuhi syarat.

Pilihan pelaksanaan: interval persentil, 10.000 ulangan, seed tetap.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from perlinsos.pipeline import PROCESSED_DIR  # noqa: E402

YEARS = range(2020, 2026)
THRESHOLD = -0.40
MIN_YEARS = 5
REPS = 10_000
SEED = 20261228
COLUMNS = ["miskin_persen", "internet_persen"]


def spearman_rows(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Korelasi Spearman per baris (korelasi Pearson atas peringkat)."""
    rx = pd.DataFrame(x).rank(axis=1).to_numpy()
    ry = pd.DataFrame(y).rank(axis=1).to_numpy()
    rx = rx - rx.mean(axis=1, keepdims=True)
    ry = ry - ry.mean(axis=1, keepdims=True)
    return (rx * ry).sum(axis=1) / np.sqrt(
        (rx**2).sum(axis=1) * (ry**2).sum(axis=1)
    )


def analyse(data: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for year in YEARS:
        part = data[data["tahun"] == year].dropna(subset=COLUMNS)
        part = part.sort_values("provinsi")
        x, y = (part[column].to_numpy(float) for column in COLUMNS)
        n = len(part)
        rho = spearman_rows(x[None, :], y[None, :])[0]
        index = np.random.default_rng([SEED, year]).integers(0, n, (REPS, n))
        low, high = np.nanpercentile(
            spearman_rows(x[index], y[index]), [2.5, 97.5]
        )
        rows.append({
            "tahun": year, "n": n, "rho": rho,
            "ci_bawah": low, "ci_atas": high,
            "memenuhi": bool(rho <= THRESHOLD and high < 0),
        })
    return pd.DataFrame(rows)


def show(title: str, result: pd.DataFrame) -> None:
    print(f"\n{title}")
    print(result.to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    print(f"Tahun yang memenuhi syarat: {int(result['memenuhi'].sum())} dari "
          f"{len(result)}")


def main() -> None:
    data = pd.read_csv(PROCESSED_DIR / "bps" / "provinsi_2020_2026.csv")

    main_result = analyse(data)
    show("UJI UTAMA: semua provinsi berdata", main_result)
    supported = main_result["memenuhi"].sum() >= MIN_YEARS
    print(f"KEPUTUSAN H1: {'DIDUKUNG' if supported else 'TIDAK DIDUKUNG'}")

    # Ditambahkan setelah EDA, jadi eksploratif dan tidak mengubah keputusan.
    show(
        "TAMBAHAN (eksploratif): tanpa provinsi di Papua",
        analyse(data[~data["provinsi"].str.startswith("PAPUA")]),
    )


if __name__ == "__main__":
    main()
