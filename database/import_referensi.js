/**
 * Importer Referensi Spasial GeoJSON -> Supabase PostgreSQL/PostGIS
 * Memuat:
 *   1. batas_desa (8 desa Kec. Pasir Sakti)
 *   2. prioritas_rehabilitasi (964 grid AHP)
 *   3. transek_dsas (102 transek garis pantai)
 *   4. titik_kth_indikatif (dari database/seed.sql)
 *
 * Idempoten (ON CONFLICT DO UPDATE). Tidak mengubah angka analisis penelitian.
 */
const fs = require('fs');
const path = require('path');
require('dotenv').config({ path: path.resolve(__dirname, '..', '.env') });
const { Pool } = require('pg');

const DATA_DIR = path.resolve(__dirname, '..', 'public', 'data');
const FALLBACK_DATA_DIR = path.resolve(__dirname, '..', 'webgis', 'data');

function getGeoJson(filename) {
  const p1 = path.join(DATA_DIR, filename);
  const p2 = path.join(FALLBACK_DATA_DIR, filename);
  const target = fs.existsSync(p1) ? p1 : p2;
  return JSON.parse(fs.readFileSync(target, 'utf8'));
}

async function main() {
  if (!process.env.DATABASE_URL) {
    console.error('ERROR: DATABASE_URL belum diset di file .env.');
    process.exit(1);
  }

  const pool = new Pool({
    connectionString: process.env.DATABASE_URL,
    ssl: process.env.DB_SSL === 'false' ? false : { rejectUnauthorized: false },
    max: 1
  });

  const client = await pool.connect();
  try {
    console.log('1. Menjalankan database/schema.sql...');
    const schemaSql = fs.readFileSync(path.join(__dirname, 'schema.sql'), 'utf8');
    await client.query(schemaSql);

    await client.query('BEGIN');

    // 2. Import Batas Desa (8 desa)
    console.log('2. Mengimpor batas_desa_pasir_sakti.geojson (8 fitur)...');
    const desaGj = getGeoJson('batas_desa_pasir_sakti.geojson');
    for (const f of desaGj.features) {
      const p = f.properties;
      await client.query(
        `INSERT INTO public.batas_desa (
          adm4_pcode, adm4_name, adm3_name, luas_ha, luas_masker_mangrove_ha,
          pct_mangrove_sehat, luas_sehat_ha, luas_waspada_ha, luas_kritis_ha,
          peringatan_dini, geom
        ) VALUES (
          $1, $2, $3, $4, $5, $6, $7, $8, $9, $10,
          ST_Multi(ST_SetSRID(ST_GeomFromGeoJSON($11), 4326))
        )
        ON CONFLICT (adm4_pcode) DO UPDATE SET
          adm4_name = EXCLUDED.adm4_name,
          luas_ha = EXCLUDED.luas_ha,
          luas_masker_mangrove_ha = EXCLUDED.luas_masker_mangrove_ha,
          pct_mangrove_sehat = EXCLUDED.pct_mangrove_sehat,
          luas_sehat_ha = EXCLUDED.luas_sehat_ha,
          luas_waspada_ha = EXCLUDED.luas_waspada_ha,
          luas_kritis_ha = EXCLUDED.luas_kritis_ha,
          peringatan_dini = EXCLUDED.peringatan_dini,
          geom = EXCLUDED.geom`,
        [
          p.adm4_pcode,
          p.adm4_name,
          p.adm3_name || 'Pasir Sakti',
          p.luas_ha || 0,
          p.luas_masker_mangrove_ha || 0,
          p.pct_mangrove_sehat ?? null,
          p.luas_sehat_ha || 0,
          p.luas_waspada_ha || 0,
          p.luas_kritis_ha || 0,
          p.peringatan_dini || 'Tidak',
          JSON.stringify(f.geometry)
        ]
      );
    }

    // 3. Import Grid Prioritas AHP (964 grid)
    console.log('3. Mengimpor prioritas_rehabilitasi_kth.geojson (964 fitur)...');
    const prioGj = getGeoJson('prioritas_rehabilitasi_kth.geojson');
    for (const f of prioGj.features) {
      const p = f.properties;
      await client.query(
        `INSERT INTO public.prioritas_rehabilitasi (
          id_grid, desa, id_batas_desa, skor_dss_ahp, kelas_prioritas, warna_hex,
          kebutuhan_bibit, skor_kesehatan, skor_abrasi_epr, skor_jarak_pantai,
          skor_jarak_muara, skor_elevasi, skor_aksesibilitas, geom
        ) VALUES (
  $1, $2::text,
  (SELECT id FROM public.batas_desa
   WHERE adm4_name::text = $2::text
   LIMIT 1),
  $3, $4, $5, $6, $7, $8, $9, $10, $11, $12,
  ST_SetSRID(ST_GeomFromGeoJSON($13), 4326)
)
        ON CONFLICT (id_grid) DO UPDATE SET
          desa = EXCLUDED.desa,
          id_batas_desa = EXCLUDED.id_batas_desa,
          skor_dss_ahp = EXCLUDED.skor_dss_ahp,
          kelas_prioritas = EXCLUDED.kelas_prioritas,
          warna_hex = EXCLUDED.warna_hex,
          kebutuhan_bibit = EXCLUDED.kebutuhan_bibit,
          geom = EXCLUDED.geom`,
        [
          p.id_grid,
          p.desa,
          p.skor_dss_ahp,
          p.kelas_prioritas,
          p.warna_hex,
          p.kebutuhan_bibit || 0,
          p.skor_kesehatan ?? null,
          p.skor_abrasi_epr ?? null,
          p.skor_jarak_pantai ?? null,
          p.skor_jarak_muara ?? null,
          p.skor_elevasi ?? null,
          p.skor_aksesibilitas ?? null,
          JSON.stringify(f.geometry)
        ]
      );
    }

    // 4. Import Transek DSAS (102 transek)
    console.log('4. Mengimpor transek_garis_pantai_epr.geojson (102 fitur)...');
    const transekGj = getGeoJson('transek_garis_pantai_epr.geojson');
    for (const f of transekGj.features) {
      const p = f.properties;
      const statusVerif = p.desa === 'Luar Pasir Sakti'
        ? 'indikatif_belum_verifikasi'
        : 'terverifikasi_citra_2021_2026';
      await client.query(
        `INSERT INTO public.transek_dsas (
          id_transek, desa, panjang_m, jarak_pantai_m, epr_m_thn, nsm_m,
          kelas_dinamika, skor_kerentanan, warna_hex, status_verifikasi, tahun_data, geom
        ) VALUES (
          $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11,
          ST_SetSRID(ST_GeomFromGeoJSON($12), 4326)
        )
        ON CONFLICT (id_transek) DO UPDATE SET
          desa = EXCLUDED.desa,
          epr_m_thn = EXCLUDED.epr_m_thn,
          nsm_m = EXCLUDED.nsm_m,
          kelas_dinamika = EXCLUDED.kelas_dinamika,
          status_verifikasi = EXCLUDED.status_verifikasi,
          geom = EXCLUDED.geom`,
        [
          p.id_transek,
          p.desa,
          p.panjang_m || 1200,
          p.jarak_pantai_m ?? null,
          p.epr_m_thn,
          p.nsm_m,
          p.kelas_dinamika,
          p.skor_kerentanan ?? null,
          p.warna_hex || '#7f8c8d',
          statusVerif,
          Number(String(p.tahun_data || '2026').match(/\d{4}$/)?.[0] || 2026),
JSON.stringify(f.geometry)
        ]
      );
    }

    // 5. Jalankan seed.sql (Titik KTH Indikatif)
    console.log('5. Menjalankan database/seed.sql...');
    const seedSql = fs.readFileSync(path.join(__dirname, 'seed.sql'), 'utf8');
    await client.query(seedSql);

    await client.query('COMMIT');

    // 6. Verifikasi PostGIS ringkas
    const stats = await client.query(`
      SELECT
        (SELECT COUNT(*) FROM public.batas_desa WHERE ST_IsValid(geom)) AS desa_valid,
        (SELECT COUNT(*) FROM public.prioritas_rehabilitasi WHERE ST_IsValid(geom)) AS grid_valid,
        (SELECT COUNT(*) FROM public.transek_dsas WHERE ST_IsValid(geom)) AS transek_valid,
        (SELECT COUNT(*) FROM public.titik_kth_indikatif WHERE ST_IsValid(geom)) AS kth_valid
    `);
    console.log('Impor selesai! Ringkasan validitas PostGIS:', stats.rows[0]);
  } catch (err) {
    await client.query('ROLLBACK').catch(() => {});
    console.error('Gagal mengimpor data referensi:', err);
    process.exitCode = 1;
  } finally {
    client.release();
    await pool.end();
  }
}

main();
