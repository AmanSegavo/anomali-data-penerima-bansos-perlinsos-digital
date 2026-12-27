"""Tes memakai data TIRUAN; angka di sini bukan data BPS."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from perlinsos import pipeline as p  # noqa: E402

PROVINCES = [x for x in p.PROVINCES_RAW.replace("\n", "|").split("|")]
NEW = {"PAPUA BARAT DAYA", "PAPUA SELATAN", "PAPUA TENGAH", "PAPUA PEGUNUNGAN"}


def table(kind, year):
    if kind == "kemiskinan":
        groups = ["Perkotaan", "", "", "Perdesaan", "", "", "Jumlah", "", ""]
        periods = ["Semester 1 (Maret)", "Semester 2 (September)", "Tahunan"] * 3
    else:
        groups = ["Perkotaan", "Perdesaan", "Perkotaan+Perdesaan"]
        periods = [""] * 3
    width = len(groups)
    rows = [["Provinsi", *groups], ["", *periods], ["", *[str(year)] * width]]
    for name in PROVINCES:
        cells = ["1.00"] * width
        missing = name in NEW and year <= 2023
        cells[p.VALUE_COLUMNS[kind] - 1] = "-" if missing else "7.00"
        rows.append([name, *cells])
    return rows


def path_of(kind, year):
    return p.SOURCE_DIRS[kind] / f"{kind}_{year}.csv"


def write(path, rows):
    path.write_text("\n".join(",".join(r) for r in rows) + "\n", encoding="utf-8")


def edit(kind, year, old, new):
    path = path_of(kind, year)
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


@pytest.fixture(autouse=True)
def fake_data(tmp_path, monkeypatch):
    dirs = {kind: tmp_path / "raw" / kind for kind in p.VALUE_COLUMNS}
    monkeypatch.setattr(p, "SOURCE_DIRS", dirs)
    monkeypatch.setattr(p, "PROCESSED_DIR", tmp_path / "processed")
    monkeypatch.setattr(p, "STAGING_DIR", tmp_path / "processed" / "_staging")
    for kind, folder in dirs.items():
        folder.mkdir(parents=True)
        for year in p.EXPECTED_YEARS[kind]:
            write(path_of(kind, year), table(kind, year))


def test_data_normal_sesuai_target_audit():
    out = p.run_pipeline_locally()
    df = p.pd.read_csv(out["csv"])
    assert len(df) == 266
    assert df.miskin_persen.isna().sum() == 16
    assert df.internet_persen.isna().sum() == 54
    assert len(p.pd.read_csv(out["missing_value_audit"])) == 70


def test_kolom_bergeser():
    rows = table("kemiskinan", 2024)
    write(path_of("kemiskinan", 2024), [[r[0], "99", *r[1:]] for r in rows])
    with pytest.raises(ValueError, match="judul kolom"):
        p.extract_dataset("kemiskinan")


def test_tanggal_unduh_di_nama_file_diabaikan():
    assert p.extract_year(Path("internet_unduh20261226_2023.csv")) == 2023


def test_tahun_judul_berbeda():
    edit("internet", 2023, "2023,2023,2023", "2022,2022,2022")
    with pytest.raises(ValueError, match="judul tabel"):
        p.extract_dataset("internet")


def test_nama_provinsi_bercatatan_kaki():
    edit("kemiskinan", 2024, "\nPAPUA BARAT,", "\nPAPUA BARAT 1),")
    with pytest.raises(ValueError, match="PAPUA BARAT"):
        p.extract_dataset("kemiskinan")


def test_nilai_bertanda_bintang():
    edit("kemiskinan", 2024, "7.00", "12.34*")
    with pytest.raises(ValueError, match="tidak terbaca"):
        p.extract_dataset("kemiskinan")


@pytest.mark.parametrize("kind", ["kemiskinan", "internet"])
def test_tahun_hilang(kind):
    path_of(kind, 2022).unlink()
    with pytest.raises(ValueError, match="2022"):
        p.extract_dataset(kind)
