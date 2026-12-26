import re
import pathlib as path
import pandas as pd

RAW_DATA = path.Path(__file__).parent.parent / "data" / "raw"
OUTPUT_DATA = path.Path(__file__).parent.parent / "data" / "processed"

# Posisi kolom total dimulai dari 0, kolom 0 = provinsi
KOLOM = {
    "kemiskinan" : 7, # Jumlah, semester 1 (Maret)
    "internet" : 3 # Perkotaan + Perdesaan
}

PROVINSI = """ACEH|SUMATERA UTARA|SUMATERA BARAT|RIAU|JAMBI|SUMATERA SELATAN|BENGKULU|LAMPUNG
KEP. BANGKA BELITUNG|KEP. RIAU|DKI JAKARTA|JAWA BARAT|JAWA TENGAH|DI YOGYAKARTA|JAWA TIMUR|BANTEN
BALI|NUSA TENGGARA BARAT|NUSA TENGGARA TIMUR|KALIMANTAN BARAT|KALIMANTAN TENGAH|KALIMANTAN SELATAN
KALIMANTAN TIMUR|KALIMANTAN UTARA|SULAWESI UTARA|SULAWESI TENGAH|SULAWESI SELATAN|SULAWESI TENGGARA
GORONTALO|SULAWESI BARAT|MALUKU|MALUKU UTARA|PAPUA BARAT|PAPUA BARAT DAYA|PAPUA|PAPUA SELATAN
PAPUA TENGAH|PAPUA PEGUNUNGAN""".replace("\n", "|").split("|")

def nama(x):
    s =" ".join(str(x).upper().strip().split())
    s = re.sub(r"^KEPULAUAN ", "KEP", s)
    s = re.sub(r"^D\.? ?I\.? ", "DI ", s)
    return s


def angka(x):
    if isinstance(x, str):
        x = x.strip().replace(",", ".")
    return pd.to_numeric(x, errors="coerce")

def baca(jenis):
    hasil = []
    for f in sorted(RAW.glob(f"{jenis}_*")):
        tahun = int(re.search(r"(20\d\d)", f.stem).group(1))
        if f.suffix.lower() == ".csv":
            df = pd.read_csv(f, header=None, dtype=str, sep=None, engine="python",
                             names=range(20), encoding="utf-8-sig")
        else:
            df = pd.read_excel(f, header=None)
        d = pd.DataFrame({"provinsi": df[0].map(nama),
                          jenis: df[KOLOM[jenis]].map(angka)})
        d = d[d.provinsi.isin(PROVINSI)].assign(tahun=tahun)
        salah = d[(d[jenis] < 0) | (d[jenis] > 100)]
        if len(salah):
            raise ValueError(f"{f.name}: nilai di luar 0-100, cek KOLOM")
        print(f"{f.name}: {len(d)} provinsi, {d[jenis].isna().sum()} kosong")
        hasil.append(d)
    if not hasil:
        raise FileNotFoundError(f"Tidak ada file {jenis}_TAHUN di {RAW}")
    return pd.concat(hasil, ignore_index=True)

gabung = baca("kemiskinan").merge(baca("internet"), how="outer",
                                  on=["provinsi", "tahun"], validate="one_to_one")

gabung = gabung.rename(columns={"kemiskinan": "miskin_persen",
                                "internet": "internet_persen"})

gabung = gabung[["provinsi", "tahun", "miskin_persen", "internet_persen"]]
OUTPUT_DATA.mkdir(parents=True, exist_ok=True)
gabung.sort_values(["provinsi", "tahun"]).to_csv(
    OUTPUT_DATA / "provinsi_2020_2026.csv", index=False)
print(gabung.head(10).to_string(index=False))
    

