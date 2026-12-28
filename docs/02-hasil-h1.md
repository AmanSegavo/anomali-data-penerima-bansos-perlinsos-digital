# Hasil Awal: Kemiskinan dan Akses Internet Antarprovinsi

## Data

- Sumber: BPS, asal dan SHA-256 file mentah dicatat di `docs/manifes_sumber.csv`.
- Kemiskinan: persentase penduduk miskin, 2020–2026.
- Internet: persentase rumah tangga yang pernah mengakses internet dalam 3 bulan terakhir, 2020–2025.
- 2020–2023 memuat 34 provinsi; 2024 dan seterusnya 38 provinsi. Nilai kosong tidak diimputasi.

## H1: didukung

Syarat yang ditetapkan sebelum analisis: ρ Spearman ≤ −0,40 dan seluruh interval kepercayaan 95% (bootstrap) di bawah 0, pada minimal 5 dari 6 tahun. Terpenuhi pada **6 dari 6 tahun**.

| Tahun | n | ρ | Interval 95% |
|---|---|---|---|
| 2020 | 34 | −0,640 | −0,821 s.d. −0,364 |
| 2021 | 34 | −0,666 | −0,847 s.d. −0,387 |
| 2022 | 34 | −0,615 | −0,821 s.d. −0,315 |
| 2023 | 34 | −0,599 | −0,802 s.d. −0,307 |
| 2024 | 38 | −0,764 | −0,886 s.d. −0,561 |
| 2025 | 38 | −0,744 | −0,889 s.d. −0,498 |

### Analisis tambahan (eksploratif)

Tanpa seluruh provinsi di Papua (n = 32), ρ berada di antara −0,631 dan −0,529, dan syarat tetap terpenuhi pada 6 dari 6 tahun. Hubungan tersebut tidak hanya berasal dari provinsi di Papua, walaupun menjadi lebih lemah tanpa mereka.

## Deskriptif (32 provinsi di luar Papua)

| Median | 2020 | 2025 |
|---|---|---|
| Penduduk miskin (%) | 8,30 | 7,28 |
| Rumah tangga mengakses internet (%) | 76,78 | 92,84 |

## Keterbatasan

- Korelasi antarprovinsi tidak menunjukkan sebab-akibat dan tidak berlaku otomatis bagi rumah tangga.
- Hasil ini **bukan** bukti salah sasaran bantuan sosial.
- Antartahun bukan pengujian yang saling bebas.
- Data provinsi Papua sebelum dan sesudah 2024 tidak sebanding karena cakupan wilayahnya berubah akibat pemekaran.
- H2 belum dapat diuji karena data pendaftaran per provinsi belum tersedia.
