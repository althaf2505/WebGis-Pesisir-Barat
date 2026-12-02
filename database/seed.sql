-- =============================================================================
-- SEED DATA AWAL BASIS DATA SPASIAL WEBGIS MANGROVE PASIR SAKTI
-- Catatan Kejujuran Ilmiah:
-- 1. Seed SQL ini hanya memasukkan 3 titik indikatif KTH dari literatur proyek
--    dengan koordinat asli dan catatan audit Point-in-Polygon (tanpa fiktif).
-- 2. Dataset referensi besar (batas_desa 8 poligon, prioritas_rehabilitasi
--    964 grid, transek_dsas 102 garis) diimpor dari GeoJSON resmi proyek
--    menggunakan script terpisah: `node database/import_referensi.js`.
-- 3. Tabel dinamis (monitoring_mangrove, data_penanaman, data_abrasi_lapangan)
--    dibiarkan kosong pada seed awal agar tidak mengarang data survei fiktif;
--    pengisian dilakukan melalui form CRUD WebGIS.
-- =============================================================================

SET search_path TO public, extensions;

INSERT INTO public.titik_kth_indikatif (
  nama_kth,
  desa_diklaim,
  hasil_pip_audit,
  jarak_ke_desa_diklaim_m,
  fokus_kegiatan,
  status_verifikasi,
  catatan_audit,
  sumber_literatur,
  geom
) VALUES
(
  'KTH Muara Jaya (Indikatif)',
  'Labuhan Ratu',
  'Di dalam poligon Desa Labuhan Ratu (Kec. Pasir Sakti)',
  0.00,
  'Restorasi Delta Muara Sekampung & Silvofishery',
  'indikatif_belum_verifikasi',
  'Titik indikatif berada di dalam batas administrasi Desa Labuhan Ratu, namun koordinat GPS lapangan definitif belum divalidasi.',
  'Safe''i et al. (2020); Kusuma et al. (2022); Dea Annisa (2024)',
  ST_SetSRID(ST_MakePoint(105.8115, -5.5725), 4326)
),
(
  'KTH Purworejo Asri (Indikatif)',
  'Purworejo',
  'DI LUAR poligon Purworejo & Kec. Pasir Sakti (jatuh di Kec. Sragi)',
  3358.50,
  'Penguatan Sabuk Hijau Pematang Tambak',
  'indikatif_belum_verifikasi',
  'ANOMALI SPASIAL AUDIT: Koordinat literatur (-5.5840, 105.8142) berjarak 3.358,5 m di selatan Desa Purworejo (jatuh di Kec. Sragi). Koordinat asli dipertahankan hingga verifikasi GPS lapangan.',
  'Safe''i et al. (2020); Dea Annisa (2024)',
  ST_SetSRID(ST_MakePoint(105.8142, -5.5840), 4326)
),
(
  'KTH Pesisir Mulyo (Indikatif)',
  'Mulyo Sari',
  'DI LUAR poligon Mulyo Sari & Kec. Pasir Sakti (jatuh di Kec. Sragi)',
  8756.80,
  'Mitigasi Abrasi Kritis & Penanaman Rhizophora sp.',
  'indikatif_belum_verifikasi',
  'ANOMALI SPASIAL AUDIT: Koordinat literatur (-5.6020, 105.8170) berjarak 8.756,8 m di selatan Desa Mulyo Sari (jatuh di Kec. Sragi). Koordinat asli dipertahankan hingga verifikasi GPS lapangan.',
  'Angelina et al. (2025)',
  ST_SetSRID(ST_MakePoint(105.8170, -5.6020), 4326)
)
ON CONFLICT (nama_kth) DO UPDATE SET
  desa_diklaim = EXCLUDED.desa_diklaim,
  hasil_pip_audit = EXCLUDED.hasil_pip_audit,
  jarak_ke_desa_diklaim_m = EXCLUDED.jarak_ke_desa_diklaim_m,
  fokus_kegiatan = EXCLUDED.fokus_kegiatan,
  status_verifikasi = EXCLUDED.status_verifikasi,
  catatan_audit = EXCLUDED.catatan_audit,
  sumber_literatur = EXCLUDED.sumber_literatur,
  geom = EXCLUDED.geom,
  updated_at = NOW();
