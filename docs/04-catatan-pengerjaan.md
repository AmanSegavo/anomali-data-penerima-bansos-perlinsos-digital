# Catatan Pengerjaan Proyek

Dokumen ini mencatat apa yang dikerjakan di setiap tahap, bukti nyata yang sudah diperiksa, artinya dalam bahasa awam, keterbatasannya, serta cara memeriksanya sendiri.

## Ringkasan Pencapaian

| Tahap | Status | Bukti |
|---|---|---|
| Tahap 0 — Orientasi & verifikasi awal | selesai | Baca seluruh struktur & kode; `pytest` **9 passed** (Python 3.12.16 env `perlinsos`); 13/13 hash `docs/manifes_sumber.csv` cocok |
| Tahap 1 — Arsip halaman resmi (sebelum & sesudah 31 Des 2026) | sebagian | Arsip **sebelum 31 Des 2026** selesai (28 & 29 Des 2026, 6/6 hash `docs/inventaris_bukti.csv` cocok, teks terlihat identik). Inventaris kini 12 baris; 12/12 hash cocok menurut `scripts/banding_arsip.py` (29 Des 2026). Arsip **sesudah 31 Des 2026** menunggu tanggal lewat |
| Tahap 2 — Konsistensi dokumen | selesai | `README.md` dan `docs/01-research-plan.md` diperbarui & dicocokkan dengan `git ls-files`; 12/12 tautan lokal di `README.md` valid (commit `c19d745`) |
| Tahap 3 — Regulasi resmi | sebagian | [03-regulasi-dan-alur.md](03-regulasi-dan-alur.md) diperbarui 29 Des; sejumlah naskah belum ditemukan atau belum dibaca |
| Tahap 4 — Audit, penyaluran, dan pendaftaran | belum mulai | Belum ada data per provinsi untuk H2 |
| Tahap 5 — Analisis lanjutan dan laporan | belum mulai | — |

---

## TAHAP 0 — Orientasi (tanpa mengubah kode)

### 1. Tujuan
Memahami kondisi repo yang sebenarnya, memastikan alur data dari file mentah BPS hingga hasil H1 tidak berdasarkan asumsi, dan menemukan ketidakcocokan dokumen atau keterbatasan teknis sebelum mengubah apa pun.

### 2. Yang dilakukan
- Membaca `README.md`, `INSTALL.md`, seluruh isi `docs/`, `scripts/`, `src/`, `dags/`, `sql/`, `tests/`, serta `notebooks/01_eda.ipynb`, `docker-compose.yaml`, `Dockerfile`, `.env.example`, `.gitignore`, `requirements.txt`, `requirements-dev.txt`, `pyrightconfig.json`, `logs/temuan_masalah.txt`.
- Menjalankan perintah pemeriksaan:
  - `git status` dan `git log --oneline -20`
  - `python3 -B -m py_compile scripts/*.py src/perlinsos/*.py dags/perlinsos_bps_pipeline.py tests/*.py`
  - Pengecekan SHA-256 seluruh file `data/raw/` terhadap `docs/manifes_sumber.csv` dan `data/bukti/` terhadap `docs/inventaris_bukti.csv`
  - `/home/abdurrahman-assegaf/anaconda3/envs/perlinsos/bin/python -B -m pytest -p no:cacheprovider tests`
- Tidak ada kode atau dokumen yang diubah pada tahap ini.

### 3. Hasil
- `git log`: commit terakhir sebelum lanjut adalah `609addb` (`docs: telaah Permensos 3/2025 dan centang EDA`).
- `git status`: ada folder tak terlacak `notebooks/.virtual_documents/` (artefak sementara JupyterLab).
- `py_compile`: lolos (`exit=0`).
- `pytest` (dijalankan di conda env `perlinsos`, Python 3.12.16, saat verifikasi lanjutan di Tahap 1): **`9 passed in 1.02s`** (`tests/test_arsip.py`: 1 tes, `tests/test_pipeline.py`: 8 tes).
- `docs/manifes_sumber.csv`: **13 dari 13** file mentah BPS cocok SHA-256, 0 beda, 0 hilang.
- `docs/inventaris_bukti.csv` (sebelum arsip 29 Des): **3 dari 3** file cocok SHA-256 dan ukuran byte.
- **Ketidakcocokan yang ditemukan:**
  1. `README.md` masih menulis `"Status: tahap perencanaan, belum ada temuan."` dan struktur foldernya tertinggal dari file yang sudah ada.
  2. `docs/01-research-plan.md` bagian 5 menulis cakupan nasional (38 provinsi), sedangkan bagian 11 masih menyebut `Analisis Banyuwangi memerlukan data tingkat kabupaten.`
  3. File ekstra `data/raw/jumlah-penerima-bantuan-sosial-di-kelurahan-purwotengah-per-oktober-2022.xlsx` ada di luar dua folder sumber sehingga tidak masuk manifes dan tidak diproses pipeline.
  4. `data/processed/reports/bps_quality_report.json` memuat path internal Docker (`/opt/airflow/...`).
  5. Pemuatan PostgreSQL (`scripts/muat_postgres.py`) terpisah dari DAG Airflow; Docker daemon tidak aktif/terjangkau dari sesi ini sehingga isi database belum diperiksa ulang langsung.
  6. Filter `startswith("PAPUA")` di `notebooks/01_eda.ipynb` dan `scripts/uji_h1.py` mengeluarkan **6 provinsi** (termasuk Papua Barat), menyisakan 32 provinsi — konsisten dengan label "32 provinsi di luar Papua", namun perlu diperjelas.
  7. `notebooks/.virtual_documents/` belum masuk `.gitignore`.

### 4. Artinya dalam bahasa awam, dan apa yang TIDAK bisa disimpulkan
Kode pipeline dan tes otomatis untuk data BPS sudah berjalan baik dan cocok dengan manifes sumber. Namun dokumen depan (`README.md` dan sebagian `docs/01-research-plan.md`) belum diperbarui agar sesuai dengan hasil yang sudah ada. **Yang belum bisa disimpulkan:** isi database PostgreSQL saat ini belum dicek langsung, dan kelengkapan data H1/H2 tidak otomatis sama dengan ketepatan sasaran bansos.

### 5. Cara memeriksa sendiri
```bash
git status
git log --oneline -20
conda activate perlinsos
python -B -m pytest -p no:cacheprovider tests
```
Keluaran yang diharapkan: `13 passed` dari `pytest` (saat Tahap 0 dikerjakan masih 9).

### 6. Belum selesai atau terhambat
- Pemeriksaan isi database PostgreSQL `perlinsos` belum dilakukan (Docker daemon tidak berjalan/tidak terhubung di sesi ini).
- Perapian `README.md` dan keputusan soal teks Banyuwangi di `docs/01-research-plan.md` menunggu Tahap 2.

### 7. Hash commit lokal
Tidak ada commit di Tahap 0 (orientasi tanpa mengubah kode). Commit dasar sebelumnya: `609addb`.

---

## TAHAP 1 — Arsip halaman resmi (sebelum 31 Desember 2026)

### 1. Tujuan
Menyimpan salinan sah (tanpa login) dari halaman publik resmi Perlinsos Digital dan Cek Bansos **sebelum** batas waktu 31 Desember 2026 yang disebut di FAQ resmi, untuk dibandingkan secara faktual dengan kondisi **sesudah** 31 Desember 2026.

### 2. Yang dilakukan
- Memeriksa tanggal dan waktu sistem (`date -Iseconds`): `2026-12-29T15:38:42+07:00`.
- Menjalankan skrip pengarsipan menggunakan conda env `perlinsos`:
  ```bash
  /home/abdurrahman-assegaf/anaconda3/envs/perlinsos/bin/python -B scripts/arsip_halaman.py
  ```
- Memverifikasi seluruh baris di `docs/inventaris_bukti.csv` (ukuran byte, SHA-256, dan keberadaan file di `data/bukti/`).
- Membandingkan arsip tanggal **28 Desember 2026** dan **29 Desember 2026** baik dari sisi byte/HTML mentah maupun dari sisi teks terlihat (setelah tag `<script>` dan `<style>` dibuang).
- Memeriksa struktur teknis halaman FAQ (`__NEXT_DATA__`, jumlah kategori, kata kunci batas waktu) untuk menilai keterbatasan pengarsipan HTML mentah.
- File berubah yang di-commit: `docs/inventaris_bukti.csv` (3 baris baru ditambahkan). File HTML di `data/bukti/` tetap lokal (diabaikan `.gitignore`).
- Membuat `docs/04-catatan-pengerjaan.md` dan `docs/05-glosarium-dan-tanya-jawab.md`.

### 3. Hasil
- Semua 3 URL berhasil diunduh (`HTTP 200`):
  - `https://perlinsos.kemensos.go.id/` → `data/bukti/B-20261229T153842-b9653b8f.html` (`31776 byte`, SHA-256 `b9653b8f5f57...`)
  - `https://perlinsos.kemensos.go.id/faq` → `data/bukti/B-20261229T153842-18a3ab49.html` (`222669 byte`, SHA-256 `18a3ab498216...`)
  - `https://cekbansos.kemensos.go.id/` → `data/bukti/B-20261229T153843-0f2e9356.html` (`55606 byte`, SHA-256 `0f2e935696a6...`)
- **Verifikasi inventaris:** **6 dari 6 baris** (3 arsip 28 Des + 3 arsip 29 Des) ada di `data/bukti/`, ukuran byte dan SHA-256 **100% cocok** (`Total gagal: 0`), tidak ada file tak tercatat, tidak ada file hilang.
- **Perbandingan 28 Des vs 29 Des 2026:**
  - Hash SHA-256 HTML mentah berbeda untuk ketiga URL meskipun ukuran byte identik (`31776`, `222669`, `55606`).
  - Penyebab perbedaan byte: token acak Cloudflare Rocket Loader (`<hash>-text/javascript`), urutan skrip analitik/beacon Cloudflare di akhir halaman, dan token CSRF (`_token` / `meta name="csrf-token"`) pada `cekbansos.kemensos.go.id/`.
  - Setelah tag `<script>` dan `<style>` dibuang, **teks terlihat identik 100%** pada ketiga URL:
    - Beranda Perlinsos: `2.185` karakter (`identik=True`).
    - FAQ Perlinsos: `31.080` karakter (`identik=True`).
    - Cek Bansos: `1.617` karakter (`identik=True`).
- **Pemeriksaan isi & keterbatasan JavaScript:**
  - `perlinsos.kemensos.go.id/faq` menggunakan **Next.js** dan menyertakan `__NEXT_DATA__` langsung dari server; label total pertanyaan terbaca `Semua 98`, dan kalimat batas waktu terbaca persis: *"Pendaftaran untuk penyaluran bantuan mulai Triwulan I 2027 ditutup pada akhir tahun 2026."* (perhatikan: frasa tepatnya adalah *"akhir tahun 2026"*, bukan tanggal tertulis `"31 Desember 2026"`).
  - Kata `IKD` (37 kali), `piloting` (10 kali), `sanggah` (72 kali), `desil` (4 kali), dan `Agen` (77 kali) muncul di teks terlihat; istilah `105/HUK/2026` dan `Permensos` muncul **0 kali** di teks terlihat FAQ.
  - **Keterbatasan:** `scripts/arsip_halaman.py` hanya menyimpan HTML dari server (`urllib.request`). Gambar, CSS, file JavaScript eksternal, dan tampilan interaktif/konten yang baru dirender oleh browser setelah JavaScript berjalan **tidak ikut terarsip**. Selain itu, karena token Cloudflare/CSRF berubah di setiap kunjungan, perbandingan hash file mentah saja tidak bisa dipakai untuk menyimpulkan bahwa isi informasi berubah.

**Tambahan setelah catatan di atas (29 Desember 2026):** dua putaran arsip lagi (15:41 dan 19:57) membuat inventaris berisi 12 baris. Antara kedua putaran itu, teks terlihat ketiga halaman sama, dan data Next.js kedua halaman Perlinsos juga sama. Keutuhan hash seluruh file dapat diperiksa dengan `python -B scripts/banding_arsip.py`.

### 4. Artinya dalam bahasa awam, dan apa yang TIDAK bisa disimpulkan
Kita berhasil mengamankan "potret resmi" ketiga halaman sebelum pergantian tahun 2026 ke 2027, dan semua file utuh (sidik jari SHA-256 cocok). Antara 28 dan 29 Desember 2026 **tidak ada perubahan isi teks** yang terlihat bagi pengunjung umum — perbedaan hash mentah hanya karena kode teknis otomatis server (keamanan/CSRF dan Cloudflare).

**Yang TIDAK bisa disimpulkan:**
- Kita belum bisa membandingkan kondisi **sesudah 31 Desember 2026** karena hari ini masih 29 Desember 2026.
- Jika nanti setelah 31 Desember 2026 ada perbedaan teks, itu dicatat sebagai **fakta perubahan informasi**, bukan bukti pelanggaran.
- Kita tidak bisa mengamati bagian halaman yang berada di balik login atau yang tidak ditampilkan ke publik.

**Usulan cara arsip tambahan yang sah untuk konten JavaScript/visual:**
1. Buka ketiga URL di browser biasa (tanpa login), lalu simpan salinan visual via **Print to PDF** atau **Save Page As (Complete)** / ekstensi browser seperti **SingleFile**, lalu catat tanggal dan SHA-256-nya di `docs/inventaris_bukti.csv`.
2. Simpan snapshot teks yang diekstrak dari halaman terender / JSON `__NEXT_DATA__` agar perbandingan sebelum vs sesudah 31 Desember 2026 tidak terkecoh token dinamis Cloudflare/CSRF.
3. Simpan URL arsip publik pihak ketiga (misalnya Wayback Machine / `web.archive.org`) bila tersedia.

### 5. Cara memeriksa sendiri
```bash
date -Iseconds
python3 -B -c '
import csv, hashlib
from pathlib import Path
rows = list(csv.DictReader(open("docs/inventaris_bukti.csv", encoding="utf-8")))
bad = [r["id_bukti"] for r in rows if hashlib.sha256(Path(r["file"]).read_bytes()).hexdigest() != r["sha256"]]
print(f"Total baris: {len(rows)}, gagal: {len(bad)}", bad)
'
```
Keluaran yang diharapkan: `Total baris: 12, gagal: 0 []` (saat Tahap 1 dikerjakan masih 6 baris).

### 6. Belum selesai atau terhambat
- **Wajib diulang setelah 31 Desember 2026** (misalnya 1–3 Januari 2027): jalankan ulang `python -B scripts/arsip_halaman.py`, lalu `python -B scripts/banding_arsip.py --batas 2027-01-01` untuk memeriksa SHA-256 dan membandingkan teks terlihat serta `__NEXT_DATA__` sebelum vs sesudah 31 Desember 2026.
- Status Tahap 1 karena itu masih **`sebagian`** (bagian sebelum batas waktu selesai; bagian sesudah batas waktu menunggu tanggal).
- Arsip visual (PDF/SingleFile) untuk menangkap tampilan hasil render JavaScript dan gambar belum dibuat.

### 7. Hash commit lokal
- `4eda7be` — `docs: arsip halaman resmi 29 Desember 2026` (`docs/inventaris_bukti.csv`).
- Commit dokumentasi Tahap 0–1: `eb20586` — `docs: tambah catatan pengerjaan dan glosarium tahap 0-1` (`docs/04-catatan-pengerjaan.md` dan `docs/05-glosarium-dan-tanya-jawab.md`).

---

## TAHAP 2 — Merapikan konsistensi dokumen

### 1. Tujuan
Menyelaraskan `README.md` dan `docs/01-research-plan.md` dengan kondisi repo yang sebenarnya agar tidak membingungkan pembaca/pewawancara, tanpa melebih-lebihkan temuan atau mencentang item yang belum ada buktinya.

### 2. Yang dilakukan
- Memeriksa daftar file terlacak dengan `git ls-files | sort`.
- Memperbarui [README.md](../README.md):
  - Mengubah kalimat status di bagian *Background* agar mencerminkan hasil awal H1 dengan hati-hati (korelasi antarprovinsi, **bukan** bukti salah sasaran dan bukan sebab-akibat).
  - Memperbarui *Repository Structure* sesuai file aktual di `git ls-files` (ditambah catatan `data/bukti/` lokal).
  - Memperbarui checklist *Stages of Work*: mencentang penyempurnaan metodologi/klasifikasi bukti (bukti: `docs/01-research-plan.md` bagian 2, 6, 8–10) dan menambahkan item terpisah khusus `Pengujian H1` di Phase 4, sambil membiarkan item regulasi penuh, data penyaluran, H2, ketepatan sasaran, dan pelaporan tetap `[ ]`.
  - Merapikan baris kosong berlebih di Phase 2 dan menambahkan newline di akhir file.
- Memperbarui [docs/01-research-plan.md](../docs/01-research-plan.md):
  - Memperbarui baris **Status** di header.
  - Mengganti kalimat `"Analisis Banyuwangi memerlukan data tingkat kabupaten."` di bagian 11 menjadi opsi **(b)** atas persetujuan pengguna: `"Pendalaman kabupaten/kota (bila dipilih berdasarkan temuan antarprovinsi dan ketersediaan data) memerlukan data tingkat kabupaten/kota."`
- Memverifikasi semua tautan markdown lokal di `README.md` menggunakan skrip Python.

### 3. Hasil
- `12` tautan lokal di `README.md` dicek: **0 tautan hilang**.
- Semua item checklist bertanda `[x]` memiliki bukti file di repo (dan `pytest`: 9 passed).
- `README.md` dan `docs/01-research-plan.md` kini konsisten secara cakupan wilayah (nasional 38 provinsi) dan klaim temuan (H1 = korelasi antarprovinsi, bukan bukti salah sasaran).

### 4. Artinya dalam bahasa awam, dan apa yang TIDAK bisa disimpulkan
"Halaman depan" proyek sekarang jujur dan sesuai isi repo. Orang yang membuka GitHub (atau pewawancara) langsung melihat progres nyata sekaligus batasan yang jelas.

**Yang TIDAK bisa disimpulkan:** memperbarui checklist tidak menambah data baru. H2, data penyaluran/anggaran, audit *inclusion/exclusion error*, serta regulasi turunan tetap belum selesai dan tetap tidak dicentang.

### 5. Cara memeriksa sendiri
```bash
git show --stat c19d745
python3 -B -c '
import re; from pathlib import Path
links = re.findall(r"\]\(([^)#]+)\)", Path("README.md").read_text(encoding="utf-8"))
print([l for l in links if not l.startswith("http") and not Path(l).exists()])
'
```
Keluaran yang diharapkan: daftar kosong `[]`.

### 6. Belum selesai atau terhambat
- Folder `notebooks/.virtual_documents/` belum masuk `.gitignore` (dibiarkan sampai ada keputusan pengguna).
- File lokal `data/raw/jumlah-penerima-bantuan-sosial-di-kelurahan-purwotengah-per-oktober-2022.xlsx` tetap dibiarkan di luar manifes dan pipeline.

### 7. Hash commit lokal
- `c19d745` — `docs: selaraskan README dan rencana penelitian bagian 11` (`README.md`, `docs/01-research-plan.md`).
- Pembaruan dokumen `docs/04-catatan-pengerjaan.md` ini di-commit tepat setelahnya (cek lewat `git log --oneline -3`).
