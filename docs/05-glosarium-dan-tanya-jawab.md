# Glosarium dan Tanya Jawab Proyek

Dokumen ini menjelaskan istilah teknis dalam bahasa sederhana dengan contoh langsung dari proyek ini, ditambah 10 pertanyaan yang mungkin ditanyakan pewawancara beserta cara menjawabnya dengan jujur.

---

## A. Glosarium

### 1. ETL (*Extract, Transform, Load*)
**Artinya:** proses mengambil data dari sumber mentah (*Extract*), membersihkan dan menyeragamkannya (*Transform*), lalu menyimpannya ke tempat yang siap dipakai (*Load*).

**Contoh di proyek ini:** [src/perlinsos/pipeline.py](../src/perlinsos/pipeline.py) membaca file CSV BPS kemiskinan dan akses internet (*Extract*), menyeragamkan nama provinsi seperti `DI YOGYAKARTA` serta mengubah koma desimal menjadi titik lalu menggabungkannya per `(provinsi, tahun)` (*Transform*), kemudian menyimpan hasilnya ke CSV, Parquet, dan (melalui skrip terpisah [scripts/muat_postgres.py](../scripts/muat_postgres.py)) PostgreSQL (*Load*).

### 2. DAG (*Directed Acyclic Graph*)
**Artinya:** peta alur kerja otomatis yang berisi urutan tugas (*task*) berarah dan tidak boleh berputar kembali ke tugas sebelumnya.

**Contoh di proyek ini:** [dags/perlinsos_bps_pipeline.py](../dags/perlinsos_bps_pipeline.py) mendefinisikan DAG Airflow `perlinsos_bps_pipeline`. Urutannya: ekstrak kemiskinan & internet berjalan paralel → validasi masing-masing → integrasi (`integrate_data`) dan audit nilai kosong (`missing_value_audit`) → laporan kualitas (`data_quality_report`) → simpan CSV & Parquet.

### 3. Korelasi Spearman (ρ / *rho*)
**Artinya:** ukuran seberapa kuat dan searah hubungan antara dua angka dengan cara **mengurutkan peringkatnya** (*rank*), bukan memakai nilai mentahnya langsung. Nilainya antara −1 (berlawanan sempurna) sampai +1 (searah sempurna); 0 berarti tidak ada hubungan searah/berlawanan yang jelas.

**Kapan dipakai:** cocok untuk data yang sedikit, tidak berbentuk garis lurus sempurna, atau punya nilai ekstrem (*outlier*) seperti provinsi dengan kemiskinan sangat tinggi.

**Contoh di proyek ini:** di [scripts/uji_h1.py](../scripts/uji_h1.py), Spearman dipakai untuk mengukur apakah provinsi yang peringkat kemiskinannya lebih tinggi cenderung memiliki peringkat akses internet yang lebih rendah pada setiap tahun 2020–2025. Pada 2025 (n = 38 provinsi), ρ = −0,744.

### 4. *Bootstrap*
**Artinya:** cara menguji seberapa stabil sebuah hasil statistik dengan **mengambil sampel ulang secara acak dari data yang sama** berkali-kali (boleh memilih baris yang sama lebih dari sekali / *with replacement*).

**Contoh di proyek ini:** [scripts/uji_h1.py](../scripts/uji_h1.py) mengambil sampel ulang 34 atau 38 provinsi sebanyak **10.000 kali** (dengan `seed = 20261228` agar hasilnya bisa diulang persis sama) untuk melihat seberapa banyak nilai ρ Spearman berubah-ubah kalau daftar provinsinya sedikit bergeser.

### 5. Interval Kepercayaan 95% (*Confidence Interval*)
**Artinya:** rentang nilai yang menunjukkan seberapa pasti atau goyang sebuah perkiraan statistik berdasarkan metode penghitungan yang dipakai (dalam proyek ini: persentil 2,5% sampai 97,5% dari 10.000 hasil bootstrap).

**Contoh di proyek ini:** pada tahun 2025, ρ = −0,744 dengan interval 95% antara **−0,889 sampai −0,498**. Karena seluruh rentang itu berada di bawah 0, kita lebih yakin arah hubungannya memang negatif dan bukan kebetulan sampel semata.

### 6. *Inclusion Error* dan *Exclusion Error*
**Artinya:** dua jenis kesalahan ketepatan sasaran bantuan sosial, **diukur terhadap kriteria resmi program yang sedang diamati** (bukan garis kemiskinan BPS saja).
- ***Inclusion error* (salah masuk):** orang/keluarga yang **tidak memenuhi kriteria**, tetapi tetap **menerima** bantuan.
  - Rumus: penerima tidak layak ÷ penerima yang diverifikasi.
- ***Exclusion error* (salah keluar / terlewat):** orang/keluarga yang **memenuhi kriteria**, tetapi **tidak menerima** bantuan.
  - Rumus: keluarga layak tanpa bantuan ÷ keluarga layak (menurut audit atau kajian terbit).

**Penting di proyek ini:** kedua angka ini **belum bisa dihitung dari data BPS saja**. Selisih antara persentase kemiskinan dan akses internet bukan bukti *inclusion* maupun *exclusion error*. Selain itu, jika kuota program lebih kecil dari jumlah keluarga layak, selisihnya harus dipisahkan dari kesalahan data.

### 7. Hipotesis (dan Pra-Penetapan Ambang)
**Artinya:** dugaan sementara yang bisa diuji dengan data dan punya aturan jelas kapan dianggap **didukung** atau **tidak didukung**. Menetapkan aturan *sebelum* melihat hasil penting supaya kita tidak mengubah aturan demi membuat hasil terlihat bagus (*p-hacking*).

**Contoh di proyek ini:** di [docs/01-research-plan.md](../docs/01-research-plan.md), **H1** berbunyi: provinsi dengan kemiskinan lebih tinggi cenderung memiliki akses internet lebih rendah. Syarat dukungan yang ditetapkan *sebelum* analisis: ρ ≤ −0,40 dan seluruh interval kepercayaan 95% di bawah 0, pada minimal 5 dari 6 tahun (2020–2025).

### 8. Istilah Pendukung Lain
- **SHA-256:** "sidik jari digital" unik sepanjang 64 karakter untuk sebuah file. Kalau 1 huruf saja berubah di dalam file, hash-nya berubah total. Dipakai di `docs/manifes_sumber.csv` dan `docs/inventaris_bukti.csv` untuk memastikan file tidak berubah.
- **Imputasi:** mengisi data yang kosong dengan angka tebakan (misalnya rata-rata). Proyek ini **tidak melakukan imputasi**; nilai kosong tetap dibiarkan kosong dan dicatat alasannya di audit.
- **Analisis eksploratif:** analisis tambahan yang dilakukan **setelah** melihat data/hasil awal. Contoh: menguji H1 tanpa provinsi di Papua di [scripts/uji_h1.py](../scripts/uji_h1.py). Hasil eksploratif berguna sebagai pengecekan tambahan, tetapi tidak mengubah keputusan hipotesis utama.
- **Triangulasi:** membandingkan beberapa jenis sumber independen (statistik resmi, regulasi, audit/kajian, arsip publik) untuk melihat apakah ceritanya konsisten atau bertentangan.

---

## B. 10 Pertanyaan Wawancara & Jawaban Singkat

### 1. Apa masalah utama yang ingin dijawab proyek ini?
Proyek ini mengkaji apa yang bisa — dan apa yang **belum bisa** — dijelaskan oleh dokumen dan data publik tentang ketepatan sasaran dan akses bantuan sosial pada Perlinsos Digital. Fokusnya ada empat: alur aturan (pendaftaran, verifikasi, pemutakhiran, sanggahan), temuan audit/kajian tentang *inclusion* dan *exclusion error*, ketimpangan kemiskinan serta akses internet antarprovinsi, dan perlindungan data warga.

### 2. Apakah proyek ini membuktikan bansos salah sasaran?
**Tidak.** Data yang sudah selesai dianalisis baru data agregat BPS tingkat provinsi (kemiskinan dan akses internet). Hasil H1 hanya menunjukkan korelasi negatif antarprovinsi, bukan bukti salah sasaran pada keluarga tertentu dan bukan bukti hubungan sebab-akibat. Untuk menyatakan salah sasaran, dibutuhkan audit resmi (seperti LHP BPK) atau kajian terbit yang memverifikasi penerima terhadap kriteria resmi program.

### 3. Bagaimana alur pipeline data yang kamu bangun?
Data mentah CSV BPS dimasukkan ke pipeline Python modular ([src/perlinsos/pipeline.py](../src/perlinsos/pipeline.py)) yang diorkestrasi Apache Airflow ([dags/perlinsos_bps_pipeline.py](../dags/perlinsos_bps_pipeline.py)): ekstrak kemiskinan & internet → validasi skema, tahun, provinsi, rentang 0–100 → *outer join* 1-ke-1 → audit nilai kosong tanpa imputasi → laporan kualitas JSON → simpan CSV & Parquet. Selain itu ada skrip [cek_kualitas.py](../scripts/cek_kualitas.py) untuk verifikasi akhir dan [muat_postgres.py](../scripts/muat_postgres.py) untuk memuat data dalam satu transaksi ke PostgreSQL.

### 4. Kenapa tidak mengisi saja nilai kosong di 2020–2023 dan 2026?
Karena proyek ini mengutamakan kejujuran data. Untuk 2020–2023, 4 provinsi pemekaran di Papua belum ada sehingga memang tidak memiliki nilai pada file BPS (`source_marker_missing`). Untuk 2026, data akses internet memang belum tersedia secara lokal (`source_file_not_found_locally`). Mengisinya dengan tebakan (imputasi) bisa menciptakan pola palsu. Jadi semua nilai kosong tetap disimpan sebagai `NULL` dan dicatat alasannya.

### 5. Bagaimana kamu memastikan pipeline tidak salah membaca kolom atau tahun?
Saya menambahkan pemeriksaan otomatis di `check_source_table` dan `extract_year`, serta mengujinya dengan data tiruan di [tests/test_pipeline.py](../tests/test_pipeline.py). Pipeline akan langsung **gagal** (*fail fast*) bila: kolom bergeser sehingga judul kolom tidak cocok kata kunci, tahun di nama file berbeda dengan judul tabel, ada provinsi yang hilang (misalnya karena catatan kaki seperti `PAPUA BARAT 1)`), ada nilai bertanda bintang yang tidak terbaca (`12,34*`), atau ada tahun wajib yang hilang.

### 6. Apa hasil H1 dan kenapa memakai Spearman + bootstrap?
H1 **didukung pada 6 dari 6 tahun** (2020–2025): ρ berkisar antara −0,764 (2024) hingga −0,599 (2023), dan seluruh batas atas interval kepercayaan 95% berada di bawah 0. Spearman dipakai karena ukuran sampelnya kecil (34–38 provinsi) dan hubungan tidak harus linear; ia bekerja pada peringkat sehingga lebih tahan terhadap nilai ekstrem. Bootstrap (10.000 ulangan, seed tetap) dipakai untuk memperkirakan rentang ketidakpastian tanpa mengasumsikan data berdistribusi normal.

### 7. Bukankah provinsi Papua yang membuat korelasinya terlihat kuat?
Saya sudah mengeceknya sebagai analisis **eksploratif** di [scripts/uji_h1.py](../scripts/uji_h1.py) dengan mengeluarkan semua provinsi yang diawali `PAPUA` (6 provinsi, termasuk Papua Barat, menyisakan 32 provinsi). Hasilnya korelasinya menjadi lebih lemah (ρ antara −0,631 dan −0,529), **tetapi syarat H1 tetap terpenuhi pada 6 dari 6 tahun**. Artinya hubungan negatif tersebut tidak semata-mata disebabkan oleh Papua, walaupun Papua memperkuat nilainya.

### 8. Kenapa H2 belum bisa diuji? Apa faktor alternatif yang harus diperhatikan?
H2 membutuhkan data jumlah keluarga terdaftar dibagi total keluarga **per provinsi**, sedangkan angka yang baru ditemukan di pemberitaan masih berskala nasional. Kalaupun data per provinsi nanti tersedia, kita tidak boleh langsung menyalahkan akses internet rendah sebagai satu-satunya penyebab pendaftaran rendah: ada **jalur Agen** yang bisa membantu warga mendaftar tanpa internet rumah tangga sendiri. Itu adalah faktor alternatif yang wajib dicatat.

### 9. Kenapa halaman resmi `perlinsos.kemensos.go.id` perlu diarsipkan sebelum dan sesudah 31 Desember 2026?
Karena FAQ resmi menyatakan pendaftaran untuk penyaluran Triwulan I 2027 ditutup pada akhir tahun 2026, sementara pemberitaan lain menyebut tanggal itu sebagai batas analisis. Mengarsipkan halaman publik secara sah (tanpa login) memungkinkan kita memeriksa secara faktual apakah isi halaman benar-benar berubah sesudah tanggal tersebut. Perbedaan nantinya dicatat sebagai fakta perubahan, **bukan** otomatis sebagai pelanggaran.

### 10. Kenapa tidak langsung mengunduh data penerima bansos untuk mengecek satu per satu siapa yang salah sasaran?
Karena alasan **etika dan hukum** yang tertulis di [docs/01-research-plan.md](../docs/01-research-plan.md). Proyek ini melarang pengumpulan NIK, nama, alamat, foto wajah, data bocoran, login memakai identitas orang lain, maupun memindai sistem. Semua analisis hanya memakai data agregat dan dokumen publik yang diperoleh secara sah.
