-- =============================================================================
-- SKEMA BASIS DATA SPASIAL WEBGIS MANGROVE PASIR SAKTI
-- Target: Supabase PostgreSQL 15+ dengan Ekstensi PostGIS 3+
-- Proyeksi Penyimpanan Standar: WGS 84 (EPSG:4326)
-- Proyeksi Perhitungan Metrik (Luas, Jarak, Buffer): UTM Zone 48S (EPSG:32748)
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS extensions;
CREATE EXTENSION IF NOT EXISTS postgis WITH SCHEMA extensions;

-- Pastikan fungsi PostGIS (ST_*) dapat diakses dari schema public maupun extensions
SET search_path TO public, extensions;

-- Fungsi trigger untuk memperbarui kolom updated_at secara otomatis
CREATE OR REPLACE FUNCTION public.set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- =============================================================================
-- A. TABEL REFERENSI SPASIAL (DARI DATASET TERVALIDASI PROYEK)
-- =============================================================================

-- 1. Batas Administrasi Desa (8 Desa Kec. Pasir Sakti)
CREATE TABLE IF NOT EXISTS public.batas_desa (
  id SERIAL PRIMARY KEY,
  adm4_pcode VARCHAR(32) NOT NULL UNIQUE,
  adm4_name VARCHAR(100) NOT NULL UNIQUE,
  adm3_name VARCHAR(100) NOT NULL DEFAULT 'Pasir Sakti',
  luas_ha NUMERIC(12, 2) NOT NULL CHECK (luas_ha >= 0),
  luas_masker_mangrove_ha NUMERIC(10, 2) NOT NULL DEFAULT 0 CHECK (luas_masker_mangrove_ha >= 0),
  pct_mangrove_sehat NUMERIC(6, 2),
  luas_sehat_ha NUMERIC(10, 2) NOT NULL DEFAULT 0,
  luas_waspada_ha NUMERIC(10, 2) NOT NULL DEFAULT 0,
  luas_kritis_ha NUMERIC(10, 2) NOT NULL DEFAULT 0,
  peringatan_dini VARCHAR(16) NOT NULL DEFAULT 'Tidak',
  sumber_data VARCHAR(200) NOT NULL DEFAULT 'HDX COD-AB Indonesia (BPS/BIG) & Sentinel-2 L2A',
  geom geometry(MultiPolygon, 4326) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT chk_batas_desa_geom_valid CHECK (ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND ST_SRID(geom) = 4326)
);

CREATE INDEX IF NOT EXISTS idx_batas_desa_geom ON public.batas_desa USING GIST (geom);

DROP TRIGGER IF EXISTS trg_batas_desa_updated_at ON public.batas_desa;
CREATE TRIGGER trg_batas_desa_updated_at
  BEFORE UPDATE ON public.batas_desa
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

-- 2. Grid Prioritas Rehabilitasi DSS AHP (964 Grid 100m x 100m)
CREATE TABLE IF NOT EXISTS public.prioritas_rehabilitasi (
  id_grid INTEGER PRIMARY KEY,
  desa VARCHAR(100) NOT NULL,
  id_batas_desa INTEGER REFERENCES public.batas_desa(id) ON DELETE SET NULL,
  skor_dss_ahp NUMERIC(8, 4) NOT NULL CHECK (skor_dss_ahp >= 0 AND skor_dss_ahp <= 1.0001),
  kelas_prioritas VARCHAR(20) NOT NULL CHECK (kelas_prioritas IN ('Tinggi', 'Sedang', 'Rendah')),
  warna_hex VARCHAR(16) NOT NULL,
  kebutuhan_bibit INTEGER NOT NULL DEFAULT 0 CHECK (kebutuhan_bibit >= 0),
  skor_kesehatan NUMERIC(6, 3),
  skor_abrasi_epr NUMERIC(6, 3),
  skor_jarak_pantai NUMERIC(6, 3),
  skor_jarak_muara NUMERIC(6, 3),
  skor_elevasi NUMERIC(6, 3),
  skor_aksesibilitas NUMERIC(6, 3),
  sumber_data VARCHAR(200) NOT NULL DEFAULT 'Spatial MCE AHP Saaty (CR=0.0065)',
  geom geometry(Polygon, 4326) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT chk_prioritas_geom_valid CHECK (ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND ST_SRID(geom) = 4326)
);

CREATE INDEX IF NOT EXISTS idx_prioritas_geom ON public.prioritas_rehabilitasi USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_prioritas_kelas ON public.prioritas_rehabilitasi (kelas_prioritas);
CREATE INDEX IF NOT EXISTS idx_prioritas_desa ON public.prioritas_rehabilitasi (desa);

DROP TRIGGER IF EXISTS trg_prioritas_updated_at ON public.prioritas_rehabilitasi;
CREATE TRIGGER trg_prioritas_updated_at
  BEFORE UPDATE ON public.prioritas_rehabilitasi
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

-- 3. Transek Dinamika Garis Pantai DSAS (102 Transek)
CREATE TABLE IF NOT EXISTS public.transek_dsas (
  id_transek INTEGER PRIMARY KEY,
  desa VARCHAR(100) NOT NULL,
  panjang_m NUMERIC(8, 2) NOT NULL DEFAULT 1200.0,
  jarak_pantai_m NUMERIC(8, 2),
  epr_m_thn NUMERIC(8, 2) NOT NULL,
  nsm_m NUMERIC(10, 2) NOT NULL,
  kelas_dinamika VARCHAR(40) NOT NULL,
  skor_kerentanan NUMERIC(6, 3),
  warna_hex VARCHAR(16),
  status_verifikasi VARCHAR(80) NOT NULL DEFAULT 'Terverifikasi Citra',
  sumber_data VARCHAR(200) NOT NULL DEFAULT 'Analisis DSAS 2021-2026 (Angelina et al., 2025)',
  tahun_data INTEGER NOT NULL DEFAULT 2026,
  geom geometry(LineString, 4326) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT chk_transek_geom_valid CHECK (ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND ST_SRID(geom) = 4326)
);

CREATE INDEX IF NOT EXISTS idx_transek_geom ON public.transek_dsas USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_transek_desa ON public.transek_dsas (desa);

DROP TRIGGER IF EXISTS trg_transek_updated_at ON public.transek_dsas;
CREATE TRIGGER trg_transek_updated_at
  BEFORE UPDATE ON public.transek_dsas
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

-- 4. Titik Indikatif Kelompok Tani Hutan (Audit Anomali Spasial Dipertahankan Jujur)
CREATE TABLE IF NOT EXISTS public.titik_kth_indikatif (
  id SERIAL PRIMARY KEY,
  nama_kth VARCHAR(120) NOT NULL UNIQUE,
  desa_diklaim VARCHAR(100) NOT NULL,
  hasil_pip_audit VARCHAR(200) NOT NULL,
  jarak_ke_desa_diklaim_m NUMERIC(10, 2) NOT NULL DEFAULT 0,
  fokus_kegiatan TEXT NOT NULL,
  status_verifikasi VARCHAR(60) NOT NULL DEFAULT 'indikatif_belum_verifikasi'
    CHECK (status_verifikasi IN ('indikatif_belum_verifikasi', 'terverifikasi_gps')),
  catatan_audit TEXT NOT NULL,
  sumber_literatur VARCHAR(255) NOT NULL,
  geom geometry(Point, 4326) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT chk_kth_geom_valid CHECK (ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND ST_SRID(geom) = 4326)
);

CREATE INDEX IF NOT EXISTS idx_kth_geom ON public.titik_kth_indikatif USING GIST (geom);

-- =============================================================================
-- B. TABEL DATA DINAMIS LAPANGAN (CRUD WEBGIS PERSISTEN)
-- Konsisten POINT (SRID 4326) sesuai template_digitasi.gpkg & validasi ST_IsValid
-- =============================================================================

-- 5. Monitoring Kondisi Mangrove Lapangan
CREATE TABLE IF NOT EXISTS public.monitoring_mangrove (
  id SERIAL PRIMARY KEY,
  nama_lokasi VARCHAR(150) NOT NULL,
  desa VARCHAR(100) NOT NULL,
  id_batas_desa INTEGER REFERENCES public.batas_desa(id) ON DELETE SET NULL,
  tanggal_monitoring DATE NOT NULL,
  kondisi_mangrove VARCHAR(30) NOT NULL CHECK (kondisi_mangrove IN ('Sehat', 'Waspada', 'Kritis')),
  nilai_ndvi NUMERIC(5, 3) CHECK (nilai_ndvi IS NULL OR (nilai_ndvi >= -1.0 AND nilai_ndvi <= 1.0)),
  catatan TEXT,
  sumber_data VARCHAR(150) NOT NULL DEFAULT 'Input Lapangan WebGIS SI-PPEM',
  status_verifikasi VARCHAR(60) NOT NULL DEFAULT 'perlu_verifikasi_lapangan'
    CHECK (status_verifikasi IN ('perlu_verifikasi_lapangan', 'terverifikasi_lapangan', 'indikatif_belum_verifikasi')),
  created_by VARCHAR(100) DEFAULT 'operator',
  geom geometry(Point, 4326) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT chk_monitoring_geom_valid CHECK (ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND ST_SRID(geom) = 4326)
);

CREATE INDEX IF NOT EXISTS idx_monitoring_geom ON public.monitoring_mangrove USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_monitoring_desa ON public.monitoring_mangrove (desa);
CREATE INDEX IF NOT EXISTS idx_monitoring_kondisi ON public.monitoring_mangrove (kondisi_mangrove);

DROP TRIGGER IF EXISTS trg_monitoring_updated_at ON public.monitoring_mangrove;
CREATE TRIGGER trg_monitoring_updated_at
  BEFORE UPDATE ON public.monitoring_mangrove
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

-- 6. Data Penanaman Bibit Mangrove KTH
CREATE TABLE IF NOT EXISTS public.data_penanaman (
  id SERIAL PRIMARY KEY,
  nama_kegiatan VARCHAR(150) NOT NULL,
  desa VARCHAR(100) NOT NULL,
  id_batas_desa INTEGER REFERENCES public.batas_desa(id) ON DELETE SET NULL,
  tanggal_tanam DATE NOT NULL,
  jenis_mangrove VARCHAR(120) NOT NULL,
  jumlah_bibit INTEGER NOT NULL CHECK (jumlah_bibit > 0 AND jumlah_bibit <= 5000000),
  kondisi_penanaman VARCHAR(50) NOT NULL CHECK (kondisi_penanaman IN ('Baru Tanam', 'Tumbuh Baik', 'Perlu Penyulaman', 'Terdampak Abrasi')),
  catatan TEXT,
  sumber_data VARCHAR(150) NOT NULL DEFAULT 'Input Penanaman KTH WebGIS SI-PPEM',
  status_verifikasi VARCHAR(60) NOT NULL DEFAULT 'perlu_verifikasi_lapangan'
    CHECK (status_verifikasi IN ('perlu_verifikasi_lapangan', 'terverifikasi_lapangan', 'indikatif_belum_verifikasi')),
  created_by VARCHAR(100) DEFAULT 'operator',
  geom geometry(Point, 4326) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT chk_penanaman_geom_valid CHECK (ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND ST_SRID(geom) = 4326)
);

CREATE INDEX IF NOT EXISTS idx_penanaman_geom ON public.data_penanaman USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_penanaman_desa ON public.data_penanaman (desa);

DROP TRIGGER IF EXISTS trg_penanaman_updated_at ON public.data_penanaman;
CREATE TRIGGER trg_penanaman_updated_at
  BEFORE UPDATE ON public.data_penanaman
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();

-- 7. Data Pengamatan Abrasi / Kerusakan Pantai Lapangan
-- Desain geometri konsisten: POINT (SRID 4326) sesuai layer titik_abrasi pada template_digitasi.gpkg
CREATE TABLE IF NOT EXISTS public.data_abrasi_lapangan (
  id SERIAL PRIMARY KEY,
  nama_lokasi VARCHAR(150) NOT NULL,
  desa VARCHAR(100) NOT NULL,
  id_batas_desa INTEGER REFERENCES public.batas_desa(id) ON DELETE SET NULL,
  tanggal_pengamatan DATE NOT NULL,
  jenis_perubahan VARCHAR(30) NOT NULL CHECK (jenis_perubahan IN ('Abrasi', 'Akresi', 'Stabil', 'Kerusakan Tajuk')),
  tingkat_perubahan VARCHAR(30) NOT NULL CHECK (tingkat_perubahan IN ('Ringan', 'Sedang', 'Berat')),
  catatan TEXT,
  sumber_data VARCHAR(150) NOT NULL DEFAULT 'Input Pengamatan Abrasi WebGIS SI-PPEM',
  status_verifikasi VARCHAR(60) NOT NULL DEFAULT 'perlu_verifikasi_lapangan'
    CHECK (status_verifikasi IN ('perlu_verifikasi_lapangan', 'terverifikasi_lapangan', 'indikatif_belum_verifikasi')),
  created_by VARCHAR(100) DEFAULT 'operator',
  geom geometry(Point, 4326) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CONSTRAINT chk_abrasi_geom_valid CHECK (ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND ST_SRID(geom) = 4326)
);

CREATE INDEX IF NOT EXISTS idx_abrasi_geom ON public.data_abrasi_lapangan USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_abrasi_desa ON public.data_abrasi_lapangan (desa);

DROP TRIGGER IF EXISTS trg_abrasi_updated_at ON public.data_abrasi_lapangan;
CREATE TRIGGER trg_abrasi_updated_at
  BEFORE UPDATE ON public.data_abrasi_lapangan
  FOR EACH ROW EXECUTE FUNCTION public.set_updated_at();
