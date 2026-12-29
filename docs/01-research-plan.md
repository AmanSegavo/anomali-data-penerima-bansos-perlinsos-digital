# Rencana Penelitian: Ketepatan Sasaran dan Akses Bantuan Sosial pada Perlinsos Digital

**Tanggal mulai:** 26 Desember 2026
**Status:** Berjalan — ETL BPS, EDA, uji H1, dan arsip awal halaman resmi selesai; telaah regulasi dan pencarian data per provinsi masih berlangsung

---

## 1. Latar Masalah dan Pertanyaan Penelitian

Perlinsos Digital memadankan data lintas instansi, terhubung dengan Data Tunggal Sosial dan Ekonomi Nasional (DTSEN), dan memakai verifikasi wajah. Penelitian ini menguji manfaat, kendala, dan risikonya tanpa mengandaikan hasil. DTKS dan Regsosek dibahas hanya sebagai latar.

### Pertanyaan utama
Bagaimana dokumen dan data publik menjelaskan ketepatan sasaran dan akses bantuan sosial pada Perlinsos Digital di Indonesia, dan informasi apa yang belum tersedia?

### Sub-pertanyaan
1. Bagaimana alur pendaftaran, verifikasi, pemutakhiran, dan sanggahan menurut aturan yang berlaku?
2. Apa yang ditunjukkan audit dan kajian terbit tentang *inclusion error* dan *exclusion error*?
3. Bagaimana kemiskinan dan akses internet berbeda antarprovinsi, dan apa kaitannya dengan cakupan pendaftaran jika datanya tersedia?
4. Data apa yang dipadankan, siapa yang dapat mengaksesnya, dan bagaimana penyalahgunaan ditangani?

---

## 2. Hipotesis

| Kode | Hipotesis | Ukuran | Tidak didukung jika |
|---|---|---|---|
| H1 | Provinsi dengan kemiskinan lebih tinggi cenderung memiliki akses internet lebih rendah | Korelasi Spearman per tahun, 2020–2025 | Syarat dukungan di bawah tidak terpenuhi |
| H2 | Provinsi dengan akses internet lebih rendah memiliki tingkat pendaftaran lebih rendah | Keluarga terdaftar ÷ total keluarga | Tidak ada hubungan positif antara akses dan pendaftaran |

**Syarat dukungan H1 (ditetapkan sebelum analisis):** ρ ≤ −0,40 dan seluruh interval kepercayaan 95% (bootstrap antarprovinsi) di bawah 0, pada minimal 5 dari 6 tahun. Sebagai pembanding, pada n = 34 batas signifikansi dua arah 5% kira-kira |ρ| = 0,34. Tahun 2020–2023 hanya memuat 34 provinsi, dan antartahun bukan pengujian yang saling bebas.

H2 belum dapat diuji sampai data pendaftaran per provinsi tersedia. Kesalahan sasaran hanya dilaporkan dari audit atau kajian terbit; jika tidak ada, statusnya "belum bisa diuji".

---

## 3. Definisi Operasional

Kelayakan mengikuti **kriteria resmi tiap program** pada periode yang diamati, bukan garis kemiskinan saja.

| Indikator | Definisi | Pengukuran |
|---|---|---|
| *Inclusion error* | Penerima tidak memenuhi kriteria program | Penerima tidak layak ÷ penerima yang diverifikasi |
| *Exclusion error* | Keluarga memenuhi kriteria tetapi tidak menerima | Keluarga layak tanpa bantuan ÷ keluarga layak menurut audit atau kajian terbit |
| Akses | Keluarga dapat mendaftar dan mengoreksi data | Tingkat pendaftaran, lama proses, kebutuhan bantuan agen |
| Anomali anggaran | Perubahan alokasi atau realisasi yang belum terjelaskan | Perbandingan antarperiode, dengan memperhitungkan perubahan aturan dan kuota |

Selisih data agregat diperlakukan sebagai **petunjuk awal**, bukan bukti salah sasaran. Jika kuota program lebih kecil daripada jumlah keluarga layak, catat terpisah dari kesalahan data.

---

## 4. Kebutuhan Data

| Data | Variabel | Sumber |
|---|---|---|
| Regulasi | Kriteria, alur, sanggahan, perlindungan data | JDIH Kemensos, JDIH BPK, UU PDP |
| Kemiskinan | Penduduk miskin, kemiskinan ekstrem | BPS, Satu Data Indonesia |
| Penyaluran dan anggaran | Jumlah KPM, kuota, pagu, realisasi | Kemensos, Kemenkeu; DJPK untuk transfer daerah |
| Audit | Temuan salah sasaran dan data ganda | LHP BPK |
| Pendaftaran | Keluarga terdaftar, jumlah dan keaktifan agen | Kemensos, Dinas Sosial |
| Sanggahan | Jumlah, lama proses, hasil | Kemensos, Dinas Sosial |
| Akses digital | Kepemilikan ponsel, akses internet | BPS |

Ketersediaan tiap data perlu dicek. Data yang tidak bisa diperoleh dicatat sebagai keterbatasan.

---

## 5. Cakupan dan Etika

### Wilayah
- **Cakupan:** seluruh Indonesia (38 provinsi).
- Pendalaman kabupaten/kota dipilih berdasarkan temuan antarprovinsi dan ketersediaan data.
- Temuan satu daerah tidak digeneralisasi ke daerah lain.

### Waktu
2020–2026 sesuai ketersediaan tiap data. Perbandingan sebelum dan sesudah hanya dibuat jika periode penerapan dapat dibuktikan.

### Etika
- Hanya memakai dokumen dan data yang diperoleh secara sah, dalam bentuk agregat.
- NIK, nama, alamat, dan foto wajah tidak dikumpulkan.
- Tidak mengakses sistem tanpa izin dan tidak memakai data bocoran.

---

## 6. Metode

1. **Telaah dokumen:** memetakan alur dan titik rawan kesalahan.
2. **Pembersihan data:** menyamakan wilayah dan periode dengan `pandas`.
3. **Analisis deskriptif dan korelasi:** perbandingan antarprovinsi dan tren.
4. **Deteksi pencilan:** IQR atau Z-score hanya untuk memilih wilayah yang perlu diperiksa.
5. **Penelusuran sumber terbuka:** uji konsistensi angka, pelacakan asal klaim, dan perubahan halaman publik.

6. **Observasi digital mendalam:** mengikuti protokol di bawah.

### Protokol observasi digital

| Objek | Yang diamati | Jadwal |
|---|---|---|
| Regulasi dan petunjuk teknis | Versi dan perubahan ketentuan | Mingguan |
| Laman resmi Perlinsos dan Cek Bansos | Alur, syarat, dan informasi yang tampil untuk umum | Mingguan |
| Angka yang diumumkan | Satuan, tanggal, sumber pertama, konsistensi | Setiap ada rilis |
| Arsip web | Perubahan halaman lama dan baru | Bulanan |
| Anggaran, LPSE, dan LHP BPK | Pagu, pengadaan, temuan audit | Bulanan |

Tiap observasi dicatat dalam inventaris bukti (bagian 9) dengan tanggal, URL, salinan, dan status verifikasi. Bukti yang membantah dugaan dicatat dengan cara yang sama. Observasi dilakukan sebagai pengguna biasa: tanpa membobol atau memindai sistem, tanpa memakai akun atau NIK orang lain, tanpa data bocoran, dan tanpa menghubungi responden.

Perbedaan antarwaktu tidak otomatis disebabkan oleh sistem. Catat faktor lain seperti perubahan kriteria, kuota, atau kondisi ekonomi.

## 7. Keterbatasan

Tanpa penelitian lapangan dan data individu, penelitian ini tidak dapat membuktikan salah sasaran pada keluarga tertentu maupun pengalaman warga secara langsung. Observasi digital hanya melihat yang terbuka untuk umum, sehingga proses internal sistem tidak dapat diamati. Jika bukti tidak cukup, temuan ditulis "tidak dapat dipastikan dari data publik".

## 8. Klasifikasi Sumber dan Bukti Penelitian

Penelitian menggunakan beberapa kategori bukti yang dibedakan berdasarkan asal dan metode perolehannya.

| Kategori | Bentuk Bukti | Metode Perolehan |
|---|---|---|
| Data administratif resmi | Statistik BPS, data penyaluran, anggaran | Unduhan portal resmi atau permintaan informasi |
| Dokumen kebijakan | Regulasi, pedoman teknis, SOP | Telaah dokumen |
| Bukti investigatif | Dokumen publik, arsip, catatan ketidaksesuaian | Pemeriksaan dan verifikasi independen |
| Bukti digital forensik | File elektronik, metadata, dan artefak digital yang relevan | Pemeriksaan dengan prosedur yang sah dan terdokumentasi |

Bukti investigatif digunakan untuk menguji konsistensi antara ketentuan resmi, data administratif, dan laporan pelaksanaan.

Temuan investigatif tidak otomatis dianggap sebagai fakta terverifikasi. Setiap temuan harus melalui proses pemeriksaan sumber dan triangulasi.

## 9. Pengelolaan dan Verifikasi Bukti

Setiap bukti yang dikumpulkan dicatat dalam inventaris bukti dengan atribut:

- ID bukti.
- Kategori dan deskripsi bukti.
- Asal sumber dan pemilik informasi.
- Tanggal publikasi dan tanggal perolehan.
- Metode pengumpulan.
- Wilayah dan periode yang berkaitan.
- Referensi dokumen atau URL sumber.
- Hash SHA-256 untuk file digital yang perlu dijaga integritasnya.
- Status izin dan anonimisasi.
- Status verifikasi dan keterbatasan bukti.

Dokumen asli disimpan terpisah dengan akses terbatas. Analisis dilakukan menggunakan salinan kerja yang sesuai dengan kebutuhan perlindungan data.

Untuk bukti digital forensik, metode akuisisi, integritas, dan riwayat penguasaan bukti harus didokumentasikan. Pengumpulan informasi pribadi atau akses sistem tanpa kewenangan tidak diperbolehkan.

### Status temuan

Temuan penelitian dikelompokkan menjadi:

1. **Belum diverifikasi:** informasi atau indikasi awal.
2. **Terindikasi:** ditemukan ketidaksesuaian yang memerlukan pemeriksaan lebih lanjut.
3. **Tertriangulasi:** didukung oleh beberapa sumber independen yang relevan.
4. **Terverifikasi:** telah diperiksa berdasarkan bukti dan kriteria resmi yang dapat dipertanggungjawabkan.

Status tersebut tidak digunakan untuk menyimpulkan pelanggaran hukum tanpa dasar dan kewenangan yang sesuai.

## 10. Triangulasi dan Interpretasi

Proses triangulasi dilakukan dengan membandingkan:

1. Data statistik dan administratif.
2. Regulasi dan dokumen resmi.
3. Audit dan kajian independen.
4. Bukti investigatif yang diperoleh secara sah.

Perbedaan antar-sumber menjadi dasar pemeriksaan lebih lanjut, bukan langsung dianggap sebagai bukti penyimpangan.

Setiap kesimpulan harus menyebutkan sumber pendukung, metode pemeriksaan, tingkat kepastian, dan keterbatasannya.

## 11. Konsistensi Wilayah dan Periode Penelitian

Analisis utama memakai tingkat provinsi: kemiskinan 2020–2026 dan akses internet 2020–2025.

- Pendalaman kabupaten/kota (bila dipilih berdasarkan temuan antarprovinsi dan ketersediaan data) memerlukan data tingkat kabupaten/kota.
- Data sebelum dan sesudah implementasi harus mengikuti periode penerapan yang dapat dibuktikan.
- Perbedaan definisi, unit, dan metode antarperiode harus didokumentasikan.

Analisis tingkat provinsi tidak digunakan untuk menyimpulkan kondisi rumah tangga atau kabupaten tertentu.