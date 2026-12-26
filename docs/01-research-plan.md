# Research Plan: Social Assistance Recipient Data Anomalies in Digital Social Protection (Perlinsos Digital)

**Start Date:** December 26, 2026  
**Status:** Planning & Data Mapping Phase  

---

## 1. Problem Statement & Research Questions
### Core Research Question
Di titik mana mekanisme validasi dan integrasi data pada sistem Perlinsos Digital gagal menyaring anomali penerima bantuan sosial, serta seberapa besar selisih antara cakupan penerima bantuan dengan angka kemiskinan riil di daerah?

### Sub-Research Questions
1. Bagaimana standar alur verifikasi dan validasi data penerima bansos (DTKS / Regsosek / integrasi NIK) menurut regulasi terbaru?
2. Bentuk anomali apa yang paling dominan ditemukan: *inclusion error* (penerima tidak memenuhi syarat) atau *exclusion error* (penduduk miskin ekstrem tidak tercakup)?
3. Apakah terdapat korelasi antara kesiapan infrastruktur pendataan daerah dengan tingginya rasio anomali penerima bantuan?

---

## 2. Initial Hypotheses
1. **Data Latency (Jeda Pemutakhiran Data):** Perubahan status sosial-ekonomi warga (meninggal dunia, pindah domisili, atau naik kelas ekonomi/menjadi ASN) terlambat diperbarui dari tingkat desa/kelurahan ke sistem pusat.
2. **Cross-Checking Gap (Celah Validasi Silang):** Sistem belum sepenuhnya melakukan pemadanan otomatis secara *real-time* antara data kependudukan (Dukcapil), data perpajakan/kepemilikan aset, dan data ketenagakerjaan (BPJS Ketenagakerjaan).

---

## 3. Operational Definition of Anomalies
Untuk mengukur anomali secara kuantitatif menggunakan data publik, indikator dibagi menjadi:

| Anomaly Category | Operational Definition | Measurement Indicators |
| :--- | :--- | :--- |
| **Inclusion Error** | Individu/keluarga yang tidak memenuhi kriteria miskin/rentan tetapi tercatat sebagai penerima. | Rasio penerima bantuan yang melebihi total penduduk miskin & rentan di suatu wilayah, atau temuan audit NIK ganda/tidak padan. |
| **Exclusion Error** | Penduduk kategori miskin ekstrem yang berhak menerima bantuan tetapi tidak masuk dalam daftar penyaluran. | Selisih negatif antara jumlah Keluarga Penerima Manfaat (KPM) dengan jumlah rumah tangga miskin ekstrem BPS. |
| **Budget Anomaly** | Ketidaksesuaian antara pagu alokasi transfer daerah/bansos dengan realisasi jumlah penerima. | Lonjakan atau penurunan tajam jumlah penerima antar-periode tanpa perubahan indikator kemiskinan yang sepadan. |

---

## 4. Data Requirements & Source Mapping

| Data Requirement | Specific Variables | Target Format | Data Source |
| :--- | :--- | :--- | :--- |
| **1. Regulatory Framework** | Syarat penerima, mekanisme pemutakhiran data, tata kelola Perlinsos Digital | PDF / Legal Text | [JDIH BPK RI](https://bpk.go.id), Kemensos |
| **2. Poverty Baseline** | Jumlah penduduk miskin, persentase kemiskinan ekstrem, garis kemiskinan per kab/kota | CSV / XLSX | [BPS](https://bps.go.id), [Satu Data Indonesia](https://data.go.id) |
| **3. Distribution & Budget Data** | Jumlah KPM per program (PKH, BPNT/Sembako), pagu & realisasi dana perlindungan sosial | CSV / XLSX | [DJPK Kemenkeu](https://kemenkeu.go.id), Portal Data Kemensos |
| **4. Audit Findings Track Record** | Riwayat temuan anomali NIK, penerima ganda, atau salah sasaran dari audit resmi | PDF (LHP) | [BPK RI](https://bpk.go.id) |

---

## 5. Project Scoping & Ethical Boundaries
### Geographic Scope
*(Isi sesuai target, misal: Perbandingan 3–5 Kabupaten/Kota di Provinsi Sumatera Selatan yang mewakili karakteristik perkotaan dan perdesaan).*

### Time Horizon
Data deret waktu (*time-series*) 3 tahun terakhir untuk melihat perubahan tren sebelum dan sesudah penerapan skema digitalisasi terbaru.

### Data Ethics & Privacy
Penelitian ini hanya menggunakan data agregat publik dan dokumen resmi negara. Tidak menggunakan, menyimpan, atau mempublikasikan data pribadi individu (NIK, nama, alamat lengkap).

---

## 6. Analytical Methodology
### Desk Study & Business Process Mapping
Memetakan alur proses bisnis (*business process*) pendataan untuk menemukan titik rawan kesalahan manusia (*human error*) atau celah sistem berdasarkan regulasi yang berlaku.

### Data Cleaning & Standardization
Menyamakan kode wilayah (kode BPS vs kode Kemendagri) antar-dataset menggunakan Python (`pandas`).

### Gap Analysis
Menghitung selisih dan rasio cakupan penerima bantuan terhadap populasi miskin per wilayah.

### Statistical Outlier Detection
Menggunakan metode statistik (seperti IQR atau Z-Score) untuk mengidentifikasi wilayah dengan lonjakan anomali data yang tidak wajar.
