# Rencana Penelitian: Ketepatan Sasaran dan Akses Bantuan Sosial pada Perlinsos Digital

**Tanggal mulai:** 26 Desember 2026
**Status:** Perencanaan dan pemetaan data

---

## 1. Latar Masalah dan Pertanyaan Penelitian

Perlinsos Digital memadankan data lintas instansi, terhubung dengan Data Tunggal Sosial dan Ekonomi Nasional (DTSEN), dan memakai verifikasi wajah. Penelitian ini menguji manfaat, kendala, dan risikonya tanpa mengandaikan hasil. DTKS dan Regsosek dibahas hanya sebagai latar.

### Pertanyaan utama
Sejauh mana Perlinsos Digital mengubah ketepatan sasaran dan akses warga terhadap bantuan sosial, pada kelompok mana, dan apa kendalanya?

### Sub-pertanyaan
1. Bagaimana alur pendaftaran, verifikasi, pemutakhiran, dan sanggahan menurut aturan yang berlaku?
2. Bagaimana perubahan *inclusion error* dan *exclusion error* dibanding sebelum Perlinsos Digital?
3. Kelompok mana yang menghadapi hambatan akses, dan seberapa efektif bantuan agen?
4. Data apa yang dipadankan, siapa yang dapat mengaksesnya, dan bagaimana penyalahgunaan ditangani?

---

## 2. Hipotesis

| Kode | Hipotesis | Ukuran | Tidak didukung jika |
|---|---|---|---|
| H1 | Proporsi penerima yang tidak memenuhi kriteria turun setelah verifikasi | Persentase pada sampel terverifikasi, sebelum dan sesudah | Proporsi tetap atau naik |
| H2 | Proporsi keluarga layak yang terlewat turun | Persentase keluarga layak yang tidak menerima | Proporsi tetap atau naik |
| H3 | Keluarga tanpa gawai atau internet lebih sedikit yang terdaftar | Tingkat pendaftaran per kelompok akses | Tidak ada perbedaan berarti, atau tingkatnya lebih tinggi |
| H4 | Sanggahan menghasilkan koreksi data dalam batas waktu layanan | Persentase selesai tepat waktu | Sebagian besar terlambat atau tidak diproses |

Ambang "perbedaan berarti" dan "sebagian besar" ditetapkan sebelum data dilihat.

---

## 3. Definisi Operasional

Kelayakan mengikuti **kriteria resmi tiap program** pada periode yang diamati, bukan garis kemiskinan saja.

| Indikator | Definisi | Pengukuran |
|---|---|---|
| *Inclusion error* | Penerima tidak memenuhi kriteria program | Penerima tidak layak ÷ penerima yang diverifikasi |
| *Exclusion error* | Keluarga memenuhi kriteria tetapi tidak menerima | Keluarga layak tanpa bantuan ÷ keluarga layak yang disurvei |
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
| Pengalaman warga | Hambatan, koreksi data | Survei dan wawancara |

Ketersediaan tiap data perlu dicek. Data yang tidak bisa diperoleh dicatat sebagai keterbatasan.

---

## 5. Cakupan dan Etika

### Wilayah
- **Studi awal:** Kabupaten Banyuwangi, sebagai daerah uji coba.
- **Pembanding:** 1–2 daerah dengan karakter berbeda (perkotaan, terpencil), dipilih setelah ketersediaan data dicek.
- Temuan daerah uji coba tidak digeneralisasi ke seluruh Indonesia.

### Waktu
Satu periode sebelum dan satu periode sesudah penerapan di tiap daerah. Jika data "sesudah" belum cukup, penelitian hanya menyajikan kondisi awal.

### Etika
- Data publik dipakai dalam bentuk agregat.
- Survei, wawancara, dan verifikasi lapangan memerlukan persetujuan responden dan izin yang relevan.
- NIK, nama, alamat, dan foto wajah tidak disimpan di repositori.
- Data responden dianonimkan, aksesnya dibatasi, dan dihapus setelah tidak diperlukan.

---

## 6. Metode

1. **Telaah dokumen:** memetakan alur dan titik rawan kesalahan.
2. **Pembersihan data:** menyamakan kode wilayah dan periode dengan `pandas`.
3. **Analisis kesenjangan:** membandingkan cakupan dengan populasi sasaran.
4. **Deteksi pencilan:** IQR atau Z-score hanya untuk memilih wilayah yang perlu diperiksa.
5. **Verifikasi:** temuan audit dan sampel lapangan, dengan cara pengambilan sampel yang dijelaskan.
6. **Wawancara:** penerima, warga ditolak atau belum terdaftar, agen, pendamping, Dinas Sosial.

Perubahan sebelum dan sesudah tidak otomatis disebabkan oleh sistem. Catat faktor lain seperti perubahan kriteria, kuota, atau kondisi ekonomi.

## 7. Keterbatasan

Akses ke data individu kemungkinan terbatas. Tanpa verifikasi lapangan, H1 dan H2 tidak dapat disimpulkan.

## 8. Klasifikasi Sumber dan Bukti Penelitian

Penelitian menggunakan beberapa kategori bukti yang dibedakan berdasarkan asal dan metode perolehannya.

| Kategori | Bentuk Bukti | Metode Perolehan |
|---|---|---|
| Data administratif resmi | Statistik BPS, data penyaluran, anggaran | Unduhan portal resmi atau permintaan informasi |
| Dokumen kebijakan | Regulasi, pedoman teknis, SOP | Telaah dokumen |
| Data primer | Wawancara, survei, observasi | Penelitian lapangan dengan izin dan persetujuan |
| Bukti investigatif | Dokumen publik, arsip, catatan ketidaksesuaian, dokumentasi lapangan | Pemeriksaan dan verifikasi independen |
| Bukti digital forensik | File elektronik, metadata, dan artefak digital yang relevan | Pemeriksaan dengan prosedur yang sah dan terdokumentasi |

Bukti investigatif digunakan untuk menguji konsistensi antara ketentuan resmi, data administratif, dan pelaksanaan di lapangan.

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
- Status izin, persetujuan, dan anonimisasi.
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
3. Hasil wawancara dan observasi.
4. Bukti investigatif yang diperoleh secara sah.

Perbedaan antar-sumber menjadi dasar pemeriksaan lebih lanjut, bukan langsung dianggap sebagai bukti penyimpangan.

Setiap kesimpulan harus menyebutkan sumber pendukung, metode pemeriksaan, tingkat kepastian, dan keterbatasannya.

## 11. Konsistensi Wilayah dan Periode Penelitian

Data BPS yang tersedia pada tahap awal menggunakan tingkat provinsi dengan cakupan 2020–2026.

Sementara itu, studi kasus awal direncanakan di Kabupaten Banyuwangi.

Oleh karena itu:

- Data provinsi digunakan sebagai gambaran konteks regional.
- Analisis khusus Banyuwangi memerlukan data dengan tingkat wilayah kabupaten.
- Data sebelum dan sesudah implementasi harus mengikuti periode penerapan yang dapat dibuktikan.
- Perbedaan definisi, unit pengukuran, dan metode pengumpulan antarperiode harus didokumentasikan.

Analisis pada tingkat provinsi tidak digunakan untuk menarik kesimpulan langsung mengenai kondisi setiap rumah tangga atau kabupaten.