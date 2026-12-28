-- Skema data penelitian Perlinsos. Jalankan pada database "perlinsos",
-- bukan database metadata Airflow.
BEGIN;

CREATE TABLE dim_provinsi (
    provinsi_id smallint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nama        text NOT NULL UNIQUE
);

-- Satu baris per file mentah, diisi dari docs/manifes_sumber.csv.
CREATE TABLE sumber_data (
    sumber_id     smallint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    indikator     text     NOT NULL CHECK (indikator IN ('kemiskinan', 'internet')),
    tahun         smallint NOT NULL,
    file          text     NOT NULL UNIQUE,
    sha256        char(64) NOT NULL,
    url           text     NOT NULL,
    tanggal_unduh date     NOT NULL,
    UNIQUE (indikator, tahun)
);

-- Sel kosong tetap disimpan sebagai baris: nilai NULL disertai alasannya.
CREATE TABLE fact_kemiskinan (
    provinsi_id smallint NOT NULL REFERENCES dim_provinsi,
    tahun       smallint NOT NULL CHECK (tahun BETWEEN 2000 AND 2100),
    nilai       numeric  CHECK (nilai BETWEEN 0 AND 100),
    status      text     NOT NULL CHECK (status IN (
        'tersedia', 'source_marker_missing', 'source_file_not_found_locally',
        'blank_in_source', 'source_missing_token',
        'province_row_not_found_in_source', 'unparseable_source_value')),
    sumber_id   smallint REFERENCES sumber_data,
    PRIMARY KEY (provinsi_id, tahun),
    CONSTRAINT nilai_sesuai_status
        CHECK ((nilai IS NOT NULL) = (status = 'tersedia')),
    CONSTRAINT sumber_sesuai_status
        CHECK ((sumber_id IS NULL) = (status = 'source_file_not_found_locally'))
);

CREATE TABLE fact_akses_internet (
    LIKE fact_kemiskinan INCLUDING CONSTRAINTS INCLUDING INDEXES
);
ALTER TABLE fact_akses_internet
    ADD FOREIGN KEY (provinsi_id) REFERENCES dim_provinsi,
    ADD FOREIGN KEY (sumber_id) REFERENCES sumber_data;
-- LIKE menyalin nama constraint lama; ganti agar pesan error tidak membingungkan.
ALTER TABLE fact_akses_internet
    RENAME CONSTRAINT fact_kemiskinan_nilai_check TO fact_akses_internet_nilai_check;
ALTER TABLE fact_akses_internet
    RENAME CONSTRAINT fact_kemiskinan_status_check TO fact_akses_internet_status_check;
ALTER TABLE fact_akses_internet
    RENAME CONSTRAINT fact_kemiskinan_tahun_check TO fact_akses_internet_tahun_check;

-- Audit diturunkan dari tabel fakta, sehingga tidak bisa berbeda isinya.
CREATE VIEW data_quality_audit AS
SELECT f.tahun, p.nama AS provinsi, f.indikator, f.status, s.file AS sumber_file
FROM (
    SELECT 'kemiskinan' AS indikator, * FROM fact_kemiskinan
    UNION ALL
    SELECT 'internet', * FROM fact_akses_internet
) AS f
JOIN dim_provinsi AS p USING (provinsi_id)
LEFT JOIN sumber_data AS s USING (sumber_id)
WHERE f.status <> 'tersedia';

COMMIT;
