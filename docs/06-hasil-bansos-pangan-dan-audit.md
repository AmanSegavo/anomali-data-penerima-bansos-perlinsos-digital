# Hasil Verifikasi Audit Primer, Realisasi Anggaran, dan Analisis Bansos Pangan (2018–2024)

**Tanggal pembaruan:** 30 Desember 2026
**Status:** Terverifikasi langsung dari PDF primer BPK & Kemenkeu serta CSV resmi BPS. Seluruh bendera anomali diperlakukan sebagai **petunjuk awal**, **bukan** bukti penyimpangan atau salah sasaran.

---

## 1. Temuan Audit Resmi BPK RI (Verbatim dari PDF Primer)

### A. `data/raw/BPK/IHPS-I-2026.pdf` (317 hlm)
- Ukuran: `72.733.217 byte` · SHA-256: `6d9b3ca15d3ce001f628e78b40be3f4ae52e68ce19b5af5523b043e0d441c4be`
- **[hlm. 30 & 45] Lintas K/L (DTSEN):** *"Data Tunggal Sosial dan Ekonomi Nasional (DTSEN) belum sepenuhnya digunakan sebagai sumber data utama dalam pelaksanaan belanja pemerintah tahun 2025."*
- **[hlm. 57] 6 jenis Bansos Kemensos 2025 (PKH, Sembako, BLTS Kesra, dll.):**
  - Ketidaksesuaian kriteria: KPM berstatus **ASN, keluarga ASN, Pendamping Sosial, keluarga Pendamping Sosial, pemain judi online, meninggal, tidak ditemukan**, ketidaksesuaian data kependudukan, serta **di luar desil yang ditetapkan**.
  - Dampak resmi BPK: **ketidakhematan keuangan negara `Rp2,20 triliun`** dan **kelebihan pembayaran `Rp28,84 miliar`**.
  - Rekomendasi BPK: mekanisme pengendalian penetapan penerima (validasi/verifikasi bersama instansi terkait) serta memproses kelebihan pembayaran `Rp28,84 miliar` dan menyetorkannya ke kas negara.
- **[hlm. 58] Belanja Bansos PIP Dikdasmen:**
  - Kelebihan penyaluran: **`19.331` penerima (`Rp12,37 miliar`)** — ganda PIP Kemenag / *tagging* "dilarang pemda".
  - Potensi kelebihan penyaluran: NIK tidak padan/nonaktif/duplikat **`86.337` penerima (`Rp80,75 miliar`)**; penerima terdata di DTSEN **desil 6 s.d. 10 atau tanpa data desil** **`5.301.672` penerima (`Rp3.835,23 miliar`)**.
  - Dana tidak diaktivasi: **`627.314` penerima (`Rp535,46 miliar`)**.
- **[hlm. 141] Subsidi energi (konteks DTSEN):** potensi penghematan subsidi listrik bila memakai DTSEN sebesar **`Rp28,54 triliun`**.

### B. `data/raw/BPK/ihps_ii_2025_1776926329.pdf` (397 hlm)
- Ukuran: `49.854.766 byte` · SHA-256: `6dc92867759bafdcf13bf459c71ad1192e8f120407b4e6bc2ac643e18f0b5ee0`
- **[hlm. 197]:** temuan terkait ODTBC yang belum menerima PKH (`76,80%`), belum menerima CBP (`30,80%`), dan belum menerima bantuan sosial sama sekali (`21,90%`).
- **[hlm. 203]:** Kemenko Bidang PM belum menyusun NSPK terkait koordinasi lintas K/L dan integrasi data lintas sektor, khususnya DTSEN.
- **[hlm. 214] PBI JK (BPJS Kesehatan):** peserta tidak terdapat di SK DTKS, bayi baru lahir >3 bulan tanpa NIK, meninggal, data ganda/pindah segmen, tidak padan Dukcapil, dan terindikasi memiliki kendaraan roda empat → **kelebihan penerimaan iuran `Rp624,24 miliar`** dan **potensi kelebihan penerimaan iuran `Rp1,87 triliun`**.
- **[hlm. PDF 237] DTT Belanja Barang & Belanja Bansos Kemensos (TA 2024 s.d. TW III TA 2025):**
  - Penetapan & penyaluran **4 jenis bansos tahun 2025 (s.d. TW III)** tidak sesuai kriteria (ASN, keluarga ASN, meninggal, di luar desil 1–5, tidak bertransaksi/tidak terdistribusi 2024–2025) → **terindikasi tidak tepat sasaran `Rp2,03 triliun`**.
  - Rekomendasi BPK: mekanisme pengendalian kualitas data & penyampaian *ground check*, sanggahan, serta temuan lapangan sebagai umpan balik periodik kepada BPS.
  - **Penting (larangan penjumlahan ganda):** **jangan** menjumlahkan `Rp2,03 T` (`IHPS-II-2025`) dengan `Rp2,20 T` (`IHPS-I-2026`), karena periode dan cakupan programnya tumpang tindih (s.d. TW III 2025 / 4 jenis vs penuh 2025 / 6 jenis).

---

## 2. Realisasi Anggaran Perlinsos (Kemenkeu Primer)

- Sumber: `data/raw/APBN KiTa/Publikasi-Web-Konpers-APBN-Kita-(Desember-2026).pdf` (36 hlm, data s.d. 30 November 2026)
- Ukuran: `4.513.027 byte` · SHA-256: `bd07ca8e9856c66493e883d1d33df142f7227c0978027c68e188a028f07aa52e`
- **[hlm. 5]:** Belanja K/L **`Rp1.442,9 T`** (`95,5%` terhadap APBN).
- **[hlm. 6] Realisasi s.d. 30 November 2026:**
  - **PKH:** **`Rp28,6 T`** (**`10 juta KPM`**)
  - **Kartu Sembako:** **`Rp37,9 T`** (**`17,6 juta KPM`**)
  - **PBI JKN:** **`Rp42,4 T`** (**`96,8 juta peserta`**)
- *Catatan:* 12 PDF APBN KiTa 2026 tersimpan lokal (Maret 2026 belum ada; Februari 2026 memiliki 2 versi file berbeda hash).

---

## 3. Analisis BPS KPM & Anggaran Bansos Pangan (2018–2024)

Skrip: `scripts/analisis_bansos_pangan.py` · Tes: `tests/test_bansos_pangan.py` · Output lokal: `data/processed/bansos_pangan/` (`246` baris provinsi-tahun: `5×34 + 2×38`).

### SHA-256 CSV Sumber (`data/raw/KPM dan anggaran bansos pangan/`)
| Tahun | Ukuran (byte) | SHA-256 | Label satuan |
|---|---:|---|---|
| 2018 | 2128 | `2c069e167e34789d3d2b6a7317f2c73f0bcd7aeed4d863096d8627ab706fb14f` | `kepala_keluarga_2018` |
| 2019 | 2157 | `97b4e13317f86e9cc0389eaf7697bd5d4ef88d3199ef52a99417b30ac57bf323` | `kpm` |
| 2020 | 2114 | `b12cf4814f2d2637495937e52b864e81c3deb25ea0f80616d9180afd1ce5de08` | `kpm` |
| 2021 | 2186 | `22e693fd27ddad201c7db65a1a40fc907b50e0e10f2507f5af4ada30637316fd` | `kpm` |
| 2022 | 2270 | `022190fdf4c83164910ec1d81a0241a24b51670eada213be6d6bab5cf0b80369` | `kpm` |
| 2023 | 2483 | `158fee091d8d1622ea79ec7b41cc3d57f9417623246f3da127a5dfb8b38fc1e4` | `kpm` |
| 2024 | 2546 | `e371e36269adfd2e280bc37b5abf2b7a6eb2f3773e42851e76ee0339feebe2a8` | `kpm` |

*(Hasil cek `.xlsx` 2018, 2021, 2022, dan 2024: metadata keempat file identik — merujuk Permensos 20/2019 dengan salah ketik `BNPT` — dan tidak mendokumentasikan perubahan satuan akumulasi. Pada **2018**, `realisasi_kpm` mencapai ~7–8× `rencana_kpm` — contoh Aceh `2.725.670` vs `381.450` (`7,15×`), Sumut `8,29×`, Sumbar `8,06×` — yang menjelaskan mengapa `2018` menghasilkan `iqr=0, mad=0`.)*

### A. Ringkasan Tahunan & Temuan Perubahan Satuan
Jumlah absolut KPM **tidak boleh** dibandingkan langsung antartahun karena nilai `Rp/KPM` berubah drastis (indikasi perbedaan periode/akumulasi penyaluran, bukan perubahan jumlah penerima unik semata).

| Tahun | Label | n | Median `ren_rp/kpm` | Median `real_rp/kpm` | KPM (IQR / MAD) | Anggaran (IQR / MAD) |
|---|---|---:|---:|---:|---:|---:|
| 2018 | `kepala_keluarga_2018` | 34 | `110.000` | `110.000` | `0 / 0` | `0 / 0` |
| 2019 | `kpm` | 34 | `1.320.000` | `1.320.000` | `4 / 5` | `4 / 5` |
| 2020 | `kpm` | 34 | `200.000` | `200.000` | `2 / 1` | `2 / 1` |
| 2021 | `kpm` | 34 | `2.912.663` | `2.649.761` | `3 / 1` | `0 / 0` |
| 2022 | `kpm` | 34 | `345.112` | `358.998` | `1 / 0` | `1 / 1` |
| 2023 | `kpm` | 38 | `417.392` | `417.206` | `4 / 4` | `4 / 5` |
| 2024 | `kpm` | 38 | `600.000` | `600.000` | `3 / 3` | `3 / 3` |

### B. Kriteria Deteksi Anomali (Ditetapkan Sebelum Melihat Hasil)
- Rasio per tahun antarprovinsi: `serapan_kpm = realisasi_kpm / rencana_kpm`, `serapan_anggaran = realisasi_anggaran / rencana_anggaran`.
- Metode utama: **IQR** Tukey (`< Q1 − 1,5×IQR` atau `> Q3 + 1,5×IQR`, bila `IQR > 0`).
- Metode pembanding: **Modified Z-score (MAD)** (`|Mz| > 3,5`, bila `MAD > 0`).
- Bendera **`perlu_diperiksa`**: melewati pagar IQR **dan** `|Mz| > 3,5` pada tahun yang sama, **atau** melewati pagar IQR di `≥ 2` tahun pada 2019–2024 (label `kpm`).

### C. Hasil Bendera `perlu_diperiksa`: **16 baris dari 246** (**7 provinsi unik**)
| Provinsi | Tahun | `serapan_kpm` | `serapan_ang` | `kpm_iqr/mad` | `ang_iqr/mad` |
|---|---:|---:|---:|---|---|
| MALUKU | 2019 | `0,8581` | `0,8581` | `True / True` | `True / True` |
| MALUKU UTARA | 2019 | `0,8251` | `0,8251` | `True / True` | `True / True` |
| PAPUA | 2019 | `0,1787` | `0,1787` | `True / True` | `True / True` |
| PAPUA BARAT | 2019 | `0,6185` | `0,6185` | `True / True` | `True / True` |
| DKI JAKARTA | 2020 | `0,7930` | `0,7930` | `True / False` *(2 thn)* | `True / False` |
| PAPUA | 2020 | `1,7586` | `1,7586` | `True / True` | `True / True` |
| DKI JAKARTA | 2021 | `1,1923` | `0,9814` | `True / True` | `False / False` |
| PAPUA | 2021 | `1,1155` | `0,9794` | `True / False` *(6 thn)* | `False / False` |
| PAPUA | 2022 | `0,8035` | `0,8035` | `True / False` *(6 thn)* | `True / True` |
| KALIMANTAN TIMUR | 2023 | `0,9136` | `0,9135` | `True / True` | `True / True` |
| PAPUA | 2023 | `0,8885` | `0,8886` | `True / True` | `True / True` |
| PAPUA BARAT | 2023 | `0,8648` | `0,8649` | `True / True` | `True / True` |
| PAPUA BARAT DAYA | 2023 | `0,8969` | `0,8970` | `True / True` | `True / True` |
| PAPUA | 2024 | `0,8979` | `0,8979` | `True / True` | `True / True` |
| PAPUA BARAT | 2024 | `0,9148` | `0,9148` | `True / True` | `True / True` |
| PAPUA BARAT DAYA | 2024 | `0,8776` | `0,8776` | `True / True` | `True / True` |

**Catatan pola:** 11 dari 16 baris berasal dari Tanah Papua (`PAPUA` 6, `PAPUA BARAT` 3, `PAPUA BARAT DAYA` 2). Pada **2021**, `serapan_kpm` DKI Jakarta (`1,1923`) dan Papua (`1,1155`) berada di atas 1 sementara `serapan_anggaran` keduanya ~`0,98` — konsisten dengan selisih `median_rencana_rp/kpm` vs `median_realisasi_rp/kpm` di tahun 2021. Lonjakan Papua 2019 (`0,1787`) → 2020 (`1,7586`) menjadi petunjuk untuk memeriksa faktor logistik, pemutakhiran data, atau pergeseran penyaluran lintas tahun.

### D. Spearman Eksploratif (2020–2024, bukan sebab-akibat)
| Tahun | n | `serapan_kpm` vs `miskin` | `serapan_kpm` vs `internet` | `serapan_ang` vs `miskin` | `serapan_ang` vs `internet` | `real_rp/kpm` vs `miskin` |
|---|---:|---:|---:|---:|---:|---:|
| 2020 | 34 | `−0,063` | `−0,323` | `−0,063` | `−0,323` | *(konstan)* |
| 2021 | 34 | `−0,143` | `+0,022` | `−0,033` | `+0,052` | `+0,217` |
| 2022 | 34 | `−0,008` | `+0,145` | `+0,007` | `+0,103` | `−0,048` |
| 2023 | 34 | `+0,102` | `+0,034` | `+0,067` | `+0,064` | `−0,131` |
| 2024 | 38 | `+0,095` | `−0,123` | `+0,095` | `−0,123` | *(konstan)* |

*(Pada 2023, `n=34` karena data kemiskinan/internet BPS 2023 hanya memuat 34 provinsi. Nilai `realisasi ÷ kuota/rencana` **bukan** cakupan terhadap seluruh keluarga miskin/layak, sehingga tidak membantah H1 dan tidak menguji H2.)*

---

## 4. Keterbatasan
- Temuan audit BPK di atas adalah **temuan Tahun 2024–2025 (pra-implementasi penuh Perlinsos Digital)**.
- Bendera anomali BPS Bansos Pangan **tidak** membuktikan salah sasaran atau penyimpangan hukum.
- **H2** tetap **belum bisa diuji** karena data pendaftaran Perlinsos Digital seragam 38 provinsi belum tersedia.
- Data BPS KPM & Anggaran Bansos Pangan **2025–2026** belum tersedia.
