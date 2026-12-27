from __future__ import annotations

import json
import logging
import os
import re
import unicodedata
from pathlib import Path
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)

# In Docker, the repository is mounted at /opt/airflow. When run locally,
# this resolves to the repository root as well.
PROJECT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("PERLINSOS_DATA_DIR", PROJECT_DIR / "data"))
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
STAGING_DIR = PROCESSED_DIR / "_staging"

SOURCE_DIRS = {
    "kemiskinan": RAW_DIR / "Penduduk miskin",
    "internet": RAW_DIR / "Rumah tangga yang mengakses internet",
}

# Zero-based column positions from the current source spreadsheets.
# Confirm these positions against each downloaded BPS workbook before relying
# on the output for research conclusions.
VALUE_COLUMNS = {
    "kemiskinan": 7,  # Jumlah/persentase column selected by the user (Maret/Semester 1)
    "internet": 3,     # Perkotaan + Perdesaan column selected by the user
}

# Judul kolom yang wajib ada di atas VALUE_COLUMNS. Tiap grup berisi alternatif;
# semua grup harus terpenuhi.
EXPECTED_HEADERS = {
    "kemiskinan": [("jumlah",), ("maret", "semester 1")],
    "internet": [("perkotaan",), ("perdesaan",)],
}
# Tahun yang wajib punya file sumber. Tambahkan 2026 ke internet bila sudah ada.
EXPECTED_YEARS = {
    "kemiskinan": range(2020, 2027),
    "internet": range(2020, 2026),
}
MISSING_TOKENS = {"", "-", "–", "—", "...", "..", "NA", "N/A"}

SUPPORTED_EXTENSIONS = {".csv", ".xls", ".xlsx"}
KEY_COLUMNS = ["provinsi", "tahun"]
OUTPUT_COLUMNS = ["provinsi", "tahun", "miskin_persen", "internet_persen"]

PROVINCES_RAW = """ACEH|SUMATERA UTARA|SUMATERA BARAT|RIAU|JAMBI|SUMATERA SELATAN|BENGKULU|LAMPUNG
KEP. BANGKA BELITUNG|KEP. RIAU|DKI JAKARTA|JAWA BARAT|JAWA TENGAH|DI YOGYAKARTA|JAWA TIMUR|BANTEN
BALI|NUSA TENGGARA BARAT|NUSA TENGGARA TIMUR|KALIMANTAN BARAT|KALIMANTAN TENGAH|KALIMANTAN SELATAN
KALIMANTAN TIMUR|KALIMANTAN UTARA|SULAWESI UTARA|SULAWESI TENGAH|SULAWESI SELATAN|SULAWESI TENGGARA
GORONTALO|SULAWESI BARAT|MALUKU|MALUKU UTARA|PAPUA BARAT|PAPUA BARAT DAYA|PAPUA|PAPUA SELATAN
PAPUA TENGAH|PAPUA PEGUNUNGAN"""


def normalize_province(value: Any) -> str:
    """Normalize province labels to a stable uppercase key."""
    text = unicodedata.normalize("NFKD", str(value))
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = " ".join(text.upper().strip().split())
    text = re.sub(r"^PROVINSI\s+", "", text)
    text = re.sub(r"^DAERAH ISTIMEWA\s+", "DI ", text)
    text = re.sub(r"^D\.?\s*I\.?\s+", "DI ", text)
    text = re.sub(r"^KEPULAUAN\s+", "KEP ", text)
    text = re.sub(r"[^A-Z0-9 ]+", " ", text)
    text = " ".join(text.split())

    aliases = {
        "KEP BANGKA BELITUNG": "KEP BANGKA BELITUNG",
        "KEP RIAU": "KEP RIAU",
        "YOGYAKARTA": "DI YOGYAKARTA",
        "DI YOGYAKARTA": "DI YOGYAKARTA",
    }
    return aliases.get(text, text)


PROVINCES = {
    normalize_province(item)
    for item in PROVINCES_RAW.replace("\n", "|").split("|")
}


def parse_number(value: Any) -> float:
    """Parse numeric values; BPS decimal commas are converted to dots."""
    if pd.isna(value):
        return float("nan")
    if isinstance(value, str):
        text = value.strip().replace("%", "").replace(",", ".")
        if text.upper() in MISSING_TOKENS:
            return float("nan")
        value = text
    parsed = pd.to_numeric(value, errors="coerce")
    return float(parsed) if pd.notna(parsed) else float("nan")


def discover_source_files(kind: str) -> list[Path]:
    if kind not in SOURCE_DIRS:
        raise ValueError(f"Jenis dataset tidak dikenal: {kind}")

    folder = SOURCE_DIRS[kind]
    if not folder.exists():
        raise FileNotFoundError(f"Folder sumber tidak ditemukan: {folder}")

    files = sorted(
        path for path in folder.rglob("*")
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    )
    if not files:
        raise FileNotFoundError(
            f"Tidak ada file CSV/XLS/XLSX di folder sumber: {folder}"
        )
    return files


def extract_year(file_path: Path) -> int:
    # Hanya angka 4 digit yang berdiri sendiri; "20261226" diabaikan.
    years = set(re.findall(r"(?<!\d)(20\d{2})(?!\d)", file_path.stem))
    if len(years) != 1:
        raise ValueError(
            f"Nama file '{file_path.name}' harus memuat tepat satu tahun, "
            f"ditemukan: {sorted(years)}. Contoh: dataset_2023.xlsx."
        )
    return int(years.pop())


def read_raw_table(file_path: Path) -> pd.DataFrame:
    suffix = file_path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(
            file_path,
            header=None,
            dtype=str,
            sep=None,
            engine="python",
            encoding="utf-8-sig",
        )
    # Current project convention: data is on the first worksheet.
    return pd.read_excel(file_path, sheet_name=0, header=None, dtype=str)


def check_source_table(
    kind: str, raw: pd.DataFrame, file_name: str, year: int
) -> None:
    """Gagalkan file yang provinsi, judul kolom, tahun, atau nilainya meragukan."""
    value_column = VALUE_COLUMNS[kind]
    names = raw.iloc[:, 0].map(normalize_province)
    is_province = names.isin(PROVINCES)

    absent = sorted(PROVINCES - set(names[is_province]))
    if absent:
        raise ValueError(
            f"{file_name}: {len(absent)} provinsi tidak ditemukan: {absent}. "
            "Periksa penulisan nama (misalnya catatan kaki)."
        )

    # Baris di atas provinsi pertama adalah judul. ffill mengisi sel gabungan.
    first_row = int(is_province.to_numpy().argmax())
    header = raw.iloc[:first_row]

    column_title = " ".join(
        header.ffill(axis=1).iloc[:, value_column].dropna().astype(str)
    )
    lowered = column_title.lower()
    if not all(any(word in lowered for word in group)
               for group in EXPECTED_HEADERS[kind]):
        raise ValueError(
            f"{file_name}: judul kolom indeks {value_column} tidak sesuai. "
            f"Terbaca: '{column_title}'. Kolom mungkin bergeser."
        )

    header_text = " ".join(str(v) for v in header.stack())
    header_years = {
        int(y) for y in
        re.findall(r"(?<![\d.,])(20\d{2})(?!\d|[.,][1-9])", header_text)
    }
    if header_years != {year}:
        raise ValueError(
            f"{file_name}: tahun di nama file {year}, tahun di judul tabel "
            f"{sorted(header_years)}."
        )

    values = raw.loc[is_province].iloc[:, value_column]
    unreadable = [
        f"{name}={value!r}"
        for name, value in zip(names[is_province], values)
        if pd.notna(value)
        and pd.isna(parse_number(value))
        and str(value).strip().upper() not in MISSING_TOKENS
    ]
    if unreadable:
        raise ValueError(f"{file_name}: nilai tidak terbaca: {unreadable[:5]}")


def extract_dataset(kind: str) -> dict[str, Any]:
    """Read one raw source group and write a small Parquet staging file."""
    files = discover_source_files(kind)
    frames: list[pd.DataFrame] = []
    value_column = VALUE_COLUMNS[kind]

    absent_years = sorted(
        set(EXPECTED_YEARS[kind]) - {extract_year(path) for path in files}
    )
    if absent_years:
        raise ValueError(f"{kind}: file sumber tahun {absent_years} tidak ada")

    for file_path in files:
        year = extract_year(file_path)
        raw = read_raw_table(file_path)

        if raw.shape[1] <= max(0, value_column):
            raise ValueError(
                f"{file_path.name}: hanya memiliki {raw.shape[1]} kolom, "
                f"sedangkan kolom indeks {value_column} dibutuhkan. "
                "Periksa VALUE_COLUMNS."
            )

        check_source_table(kind, raw, file_path.name, year)

        current = pd.DataFrame({
            "provinsi": raw.iloc[:, 0].map(normalize_province),
            "nilai": raw.iloc[:, value_column].map(parse_number),
        })
        current = current[current["provinsi"].isin(PROVINCES)].copy()

        current["tahun"] = year
        current["sumber_file"] = file_path.name
        current = current.rename(columns={"nilai": kind})
        frames.append(current)

        logger.info(
            "%s: %s baris provinsi, %s nilai kosong",
            file_path.name,
            len(current),
            int(current[kind].isna().sum()),
        )

    combined = pd.concat(frames, ignore_index=True)
    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    staging_path = STAGING_DIR / f"{kind}.parquet"
    combined.to_parquet(staging_path, index=False)

    return {
        "kind": kind,
        "path": str(staging_path),
        "files": [path.name for path in files],
        "file_count": len(files),
        "rows": int(len(combined)),
    }


def validate_dataset(extraction: dict[str, Any]) -> dict[str, Any]:
    """Validate keys, completeness, duplicates, and percentage bounds."""
    kind = extraction["kind"]
    df = pd.read_parquet(extraction["path"])

    required = {"provinsi", "tahun", kind}
    missing_columns = required - set(df.columns)
    if missing_columns:
        raise ValueError(f"{kind}: kolom wajib hilang: {sorted(missing_columns)}")
    if df.empty:
        raise ValueError(f"{kind}: dataset hasil ekstraksi kosong")
    if df[KEY_COLUMNS].isna().any().any():
        raise ValueError(f"{kind}: terdapat provinsi/tahun kosong")

    duplicates = df[df.duplicated(KEY_COLUMNS, keep=False)]
    if not duplicates.empty:
        sample = duplicates[KEY_COLUMNS].head(10).to_dict("records")
        raise ValueError(
            f"{kind}: ditemukan duplikasi kombinasi provinsi-tahun. Contoh: {sample}. "
            "Periksa apakah ada lebih dari satu file untuk tahun yang sama."
        )

    # Setiap tahun yang punya file sumber wajib memuat seluruh provinsi.
    for year, group in df.groupby("tahun"):
        absent = sorted(PROVINCES - set(group["provinsi"]))
        if absent:
            raise ValueError(
                f"{kind} {year}: {len(absent)} provinsi tidak ditemukan di file "
                f"sumber: {absent}. Periksa penulisan nama provinsi."
            )

    numeric = pd.to_numeric(df[kind], errors="coerce")
    invalid = numeric.notna() & ~numeric.between(0, 100)
    if invalid.any():
        sample = df.loc[invalid, KEY_COLUMNS + [kind]].head(10).to_dict("records")
        raise ValueError(f"{kind}: nilai di luar rentang 0-100. Contoh: {sample}")

    null_values = int(numeric.isna().sum())
    if null_values == len(df):
        raise ValueError(f"{kind}: semua nilai indikator kosong; periksa indeks kolom")

    return {
        **extraction,
        "validated": True,
        "null_values": null_values,
        "unique_provinces": int(df["provinsi"].nunique()),
        "years": sorted(int(year) for year in df["tahun"].unique()),
    }


def integrate_datasets(
    poverty: dict[str, Any], internet: dict[str, Any]
) -> dict[str, Any]:
    """Outer-join the two validated datasets on province and year."""
    if not poverty.get("validated") or not internet.get("validated"):
        raise ValueError("Kedua dataset harus lolos validasi sebelum integrasi")

    poverty_df = pd.read_parquet(poverty["path"])[KEY_COLUMNS + ["kemiskinan"]]
    internet_df = pd.read_parquet(internet["path"])[KEY_COLUMNS + ["internet"]]

    merged = poverty_df.merge(
        internet_df,
        how="outer",
        on=KEY_COLUMNS,
        validate="one_to_one",
        indicator=True,
    )
    merge_counts = {
        "both": int((merged["_merge"] == "both").sum()),
        "poverty_only": int((merged["_merge"] == "left_only").sum()),
        "internet_only": int((merged["_merge"] == "right_only").sum()),
    }
    merged = merged.drop(columns="_merge").rename(columns={
        "kemiskinan": "miskin_persen",
        "internet": "internet_persen",
    })
    merged = merged[OUTPUT_COLUMNS].sort_values(KEY_COLUMNS).reset_index(drop=True)

    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    output_path = STAGING_DIR / "integrated.parquet"
    merged.to_parquet(output_path, index=False)

    years = sorted(int(year) for year in merged["tahun"].dropna().unique())
    return {
        "path": str(output_path),
        "rows": int(len(merged)),
        "year_min": years[0] if years else None,
        "year_max": years[-1] if years else None,
        "merge_counts": merge_counts,
        "poverty_files": poverty["files"],
        "internet_files": internet["files"],
    }

def create_missing_value_audit(
    poverty: dict[str, Any],
    internet: dict[str, Any],
) -> dict[str, Any]:
    """
    Membuat inventaris missing value berdasarkan file sumber BPS.

    Tidak melakukan imputasi atau mengubah nilai dataset.
    """

    if not poverty.get("validated") or not internet.get("validated"):
        raise ValueError(
            "Dataset harus lolos validasi terlebih dahulu"
        )

    # Memetakan file sumber berdasarkan jenis indikator dan tahun.
    source_files = {
        kind: {
            extract_year(file_path): file_path
            for file_path in discover_source_files(kind)
        }
        for kind in ["kemiskinan", "internet"]
    }

    years = sorted(
        set(poverty["years"]) | set(internet["years"])
    )

    records: list[dict[str, Any]] = []

    for kind in ["kemiskinan", "internet"]:

        for year in years:

            file_path = source_files[kind].get(year)

            # File sumber tidak tersedia secara lokal.
            if file_path is None:

                for province in sorted(PROVINCES):

                    records.append({
                        "tahun": year,
                        "provinsi": province,
                        "indikator": kind,
                        "nilai_asli": None,
                        "status_missing": (
                            "source_file_not_found_locally"
                        ),
                        "sumber_file": None,
                    })

                continue

            raw = read_raw_table(file_path)
            value_column = VALUE_COLUMNS[kind]

            if raw.shape[1] <= value_column:
                raise ValueError(
                    f"{file_path.name}: kolom indikator tidak ditemukan"
                )

            source_data = pd.DataFrame({
                "provinsi": raw.iloc[:, 0].map(normalize_province),
                "nilai_asli": raw.iloc[:, value_column],
            })

            source_data["nilai_numerik"] = (
                source_data["nilai_asli"].map(parse_number)
            )

            source_data = source_data[
                source_data["provinsi"].isin(PROVINCES)
            ].copy()

            # Hindari pencatatan yang ambigu akibat baris duplikat.
            if source_data["provinsi"].duplicated().any():
                raise ValueError(
                    f"{file_path.name}: ditemukan provinsi duplikat"
                )

            available_provinces = set(source_data["provinsi"])

            missing_provinces = (
                set(PROVINCES) - available_provinces
            )

            # Nama provinsi tidak ditemukan dalam file sumber.
            for province in sorted(missing_provinces):

                records.append({
                    "tahun": year,
                    "provinsi": province,
                    "indikator": kind,
                    "nilai_asli": None,
                    "status_missing": (
                        "province_row_not_found_in_source"
                    ),
                    "sumber_file": file_path.name,
                })

            # Identifikasi nilai kosong dalam file sumber.
            missing_rows = source_data[
                source_data["nilai_numerik"].isna()
            ]

            for _, row in missing_rows.iterrows():

                original = row["nilai_asli"]

                raw_text = (
                    str(original).strip()
                    if pd.notna(original)
                    else ""
                )

                if raw_text in {"-", "–", "—"}:
                    status = "source_marker_missing"

                elif raw_text == "":
                    status = "blank_in_source"

                elif raw_text.upper() in {"NA", "N/A", "...", ".."}:
                    status = "source_missing_token"

                else:
                    status = "unparseable_source_value"

                records.append({
                    "tahun": year,
                    "provinsi": row["provinsi"],
                    "indikator": kind,
                    "nilai_asli": raw_text,
                    "status_missing": status,
                    "sumber_file": file_path.name,
                })

    # Membentuk DataFrame audit.
    columns = [
        "tahun",
        "provinsi",
        "indikator",
        "nilai_asli",
        "status_missing",
        "sumber_file",
    ]

    audit = pd.DataFrame(records, columns=columns)

    if not audit.empty:

        audit = audit.sort_values(
            ["tahun", "provinsi", "indikator"]
        ).reset_index(drop=True)

        if audit.duplicated(
            ["tahun", "provinsi", "indikator"]
        ).any():
            raise ValueError(
                "Audit memiliki kombinasi tahun, provinsi, "
                "dan indikator yang duplikat"
            )

    # Menyimpan hasil audit.
    output_dir = PROCESSED_DIR / "reports"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "bps_missing_value_audit.csv"
    temp_path = output_path.with_suffix(".csv.tmp")

    audit.to_csv(
        temp_path,
        index=False,
        encoding="utf-8",
    )

    os.replace(temp_path, output_path)

    # Menghitung klasifikasi missing value.
    classification = {
        str(key): int(value)
        for key, value in
        audit["status_missing"].value_counts().items()
    }

    return {
        "path": str(output_path),
        "row_count": int(len(audit)),
        "classification": classification,
    }

def create_quality_report(
    integrated: dict[str, Any],
    missing_audit: dict[str, Any] | None = None,
) -> dict[str, Any]:

    df = pd.read_parquet(integrated["path"])

    if df.empty:
        raise ValueError("Hasil integrasi kosong")

    if df.duplicated(KEY_COLUMNS).any():
        raise ValueError(
            "Hasil integrasi memiliki duplikasi provinsi-tahun"
        )

    audit_df = pd.DataFrame()
    audit_path = None

    if missing_audit and missing_audit.get("path"):

        audit_path = missing_audit["path"]

        audit_df = pd.read_csv(
            audit_path,
            dtype=str,
            keep_default_na=False,
        )

    # Ringkasan berdasarkan kategori missing value.
    missing_by_status = {}
    missing_by_indicator = {}

    if not audit_df.empty:

        missing_by_status = {
            str(key): int(value)
            for key, value in
            audit_df["status_missing"].value_counts().items()
        }
        
        for indicator, rows in audit_df.groupby("indikator"):
            counts = rows["status_missing"].value_counts().sort_index()
            
            missing_by_indicator[str(indicator)] = {
                str(status): int(count)
                for status, count in counts.items()
            }

    report = {
        "dataset": "Perlinsos Digital - BPS provincial indicators",

        "row_count": int(len(df)),
        "province_count": int(df["provinsi"].nunique()),

        "year_min": integrated["year_min"],
        "year_max": integrated["year_max"],

        "missing_miskin_persen": int(
            df["miskin_persen"].isna().sum()
        ),

        "missing_internet_persen": int(
            df["internet_persen"].isna().sum()
        ),

        "matched_province_year": integrated["merge_counts"]["both"],
        "poverty_only": integrated["merge_counts"]["poverty_only"],
        "internet_only": integrated["merge_counts"]["internet_only"],

        "missing_value_audit": {
            "file": audit_path,
            "row_count": int(len(audit_df)),
            "by_status": missing_by_status,
            "by_indicator": missing_by_indicator,
        },

        "source_files": {
            "kemiskinan": integrated["poverty_files"],
            "internet": integrated["internet_files"],
        },

        "interpretation_note": (
            "Perbandingan agregat antarindikator merupakan petunjuk "
            "analitis, bukan bukti inclusion error atau exclusion "
            "error pada individu. Missing value tidak diimputasi."
        ),
    }

    report_dir = PROCESSED_DIR / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)

    report_path = report_dir / "bps_quality_report.json"
    temp_path = report_path.with_suffix(".json.tmp")

    temp_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    os.replace(temp_path, report_path)

    return {
        "path": str(report_path),
        "report": report,
    }


def _output_stem(integrated: dict[str, Any]) -> str:
    start, end = integrated["year_min"], integrated["year_max"]
    if start is None or end is None:
        raise ValueError("Rentang tahun tidak tersedia")
    return f"provinsi_{start}_{end}"


def save_csv(integrated: dict[str, Any], quality: dict[str, Any]) -> str:
    # quality is passed in to make the quality-check task an upstream dependency.
    if not quality.get("path"):
        raise ValueError("Quality report belum dibuat")
    df = pd.read_parquet(integrated["path"])[OUTPUT_COLUMNS]
    output_dir = PROCESSED_DIR / "bps"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{_output_stem(integrated)}.csv"
    temp_path = output_path.with_suffix(".csv.tmp")
    df.to_csv(temp_path, index=False, encoding="utf-8")
    os.replace(temp_path, output_path)
    return str(output_path)


def save_parquet(integrated: dict[str, Any], quality: dict[str, Any]) -> str:
    if not quality.get("path"):
        raise ValueError("Quality report belum dibuat")
    df = pd.read_parquet(integrated["path"])[OUTPUT_COLUMNS]
    output_dir = PROCESSED_DIR / "bps"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{_output_stem(integrated)}.parquet"
    temp_path = output_path.with_suffix(".parquet.tmp")
    df.to_parquet(temp_path, index=False)
    os.replace(temp_path, output_path)
    return str(output_path)


def run_pipeline_locally() -> dict[str, str]:

    poverty = validate_dataset(
        extract_dataset("kemiskinan")
    )

    internet = validate_dataset(
        extract_dataset("internet")
    )

    integrated = integrate_datasets(
        poverty,
        internet,
    )

    audit = create_missing_value_audit(
        poverty,
        internet,
    )

    quality = create_quality_report(
        integrated,
        audit,
    )

    return {
        "csv": save_csv(integrated, quality),
        "parquet": save_parquet(integrated, quality),
        "quality_report": quality["path"],
        "missing_value_audit": audit["path"],
    }
