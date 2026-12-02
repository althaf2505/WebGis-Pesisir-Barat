/**
 * Layanan Pembacaan Data Referensi Spasial dari PostGIS
 */
const db = require('../database/pool');

async function getBatasDesa() {
  const res = await db.query(`
    SELECT id, adm4_pcode, adm4_name, adm3_name, luas_ha,
           luas_masker_mangrove_ha, pct_mangrove_sehat, luas_sehat_ha,
           luas_waspada_ha, luas_kritis_ha, peringatan_dini, sumber_data,
           ST_AsGeoJSON(geom)::json AS geometry
    FROM public.batas_desa
    ORDER BY adm4_name ASC
  `);
  return {
    type: 'FeatureCollection',
    features: res.rows.map(({ geometry, ...properties }) => ({
      type: 'Feature',
      geometry,
      properties
    }))
  };
}

async function getPrioritas({ desa = 'all', kelas = 'all', limit = 1000, offset = 0 } = {}) {
  const clauses = [];
  const params = [];
  if (desa && desa !== 'all') {
    params.push(desa);
    clauses.push(`desa = $${params.length}`);
  }
  if (kelas && kelas !== 'all') {
    params.push(kelas);
    clauses.push(`kelas_prioritas = $${params.length}`);
  }
  const whereSql = clauses.length ? `WHERE ${clauses.join(' AND ')}` : '';
  const safeLimit = Math.min(Math.max(Number(limit) || 1000, 1), 1500);
  const safeOffset = Math.max(Number(offset) || 0, 0);

  const countRes = await db.query(`SELECT COUNT(*)::int AS total FROM public.prioritas_rehabilitasi ${whereSql}`, params);
  const listParams = [...params, safeLimit, safeOffset];
  const res = await db.query(
    `SELECT id_grid, desa, skor_dss_ahp, kelas_prioritas, warna_hex, kebutuhan_bibit,
            skor_kesehatan, skor_abrasi_epr, skor_jarak_pantai, skor_jarak_muara,
            skor_elevasi, skor_aksesibilitas, sumber_data,
            ST_AsGeoJSON(geom)::json AS geometry
     FROM public.prioritas_rehabilitasi
     ${whereSql}
     ORDER BY id_grid ASC
     LIMIT $${listParams.length - 1} OFFSET $${listParams.length}`,
    listParams
  );

  return {
    total: countRes.rows[0]?.total || 0,
    limit: safeLimit,
    offset: safeOffset,
    geojson: {
      type: 'FeatureCollection',
      features: res.rows.map(({ geometry, ...properties }) => ({
        type: 'Feature',
        geometry,
        properties
      }))
    }
  };
}

async function getTransek({ desa = 'all', limit = 200, offset = 0 } = {}) {
  const clauses = [];
  const params = [];
  if (desa && desa !== 'all') {
    params.push(desa);
    clauses.push(`desa = $${params.length}`);
  }
  const whereSql = clauses.length ? `WHERE ${clauses.join(' AND ')}` : '';
  const safeLimit = Math.min(Math.max(Number(limit) || 200, 1), 500);
  const safeOffset = Math.max(Number(offset) || 0, 0);

  const countRes = await db.query(`SELECT COUNT(*)::int AS total FROM public.transek_dsas ${whereSql}`, params);
  const listParams = [...params, safeLimit, safeOffset];
  const res = await db.query(
    `SELECT id_transek, desa, panjang_m, jarak_pantai_m, epr_m_thn, nsm_m,
            kelas_dinamika, skor_kerentanan, warna_hex, status_verifikasi,
            sumber_data, tahun_data,
            ST_AsGeoJSON(geom)::json AS geometry
     FROM public.transek_dsas
     ${whereSql}
     ORDER BY id_transek ASC
     LIMIT $${listParams.length - 1} OFFSET $${listParams.length}`,
    listParams
  );

  return {
    total: countRes.rows[0]?.total || 0,
    limit: safeLimit,
    offset: safeOffset,
    geojson: {
      type: 'FeatureCollection',
      features: res.rows.map(({ geometry, ...properties }) => ({
        type: 'Feature',
        geometry,
        properties
      }))
    }
  };
}

module.exports = {
  getBatasDesa,
  getPrioritas,
  getTransek
};
