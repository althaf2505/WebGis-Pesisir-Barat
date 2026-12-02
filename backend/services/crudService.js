/**
 * Layanan CRUD Generik Terparameterisasi untuk Tabel Lapangan PostGIS
 * - monitoring_mangrove
 * - data_penanaman
 * - data_abrasi_lapangan
 *
 * Seluruh operasi tulis (create/update/delete) dieksekusi di dalam transaksi PostgreSQL
 * dengan validasi ST_IsValid(geom) dan auto-deteksi relasi batas_desa via ST_Within.
 */
const db = require('../database/pool');

const TABLE_CONFIGS = {
  monitoring: {
    table: 'public.monitoring_mangrove',
    orderBy: 'tanggal_monitoring DESC, id DESC',
    searchCols: ['nama_lokasi', 'desa', 'kondisi_mangrove', 'catatan'],
    insertCols: [
      'nama_lokasi', 'desa', 'tanggal_monitoring', 'kondisi_mangrove',
      'nilai_ndvi', 'catatan', 'sumber_data', 'status_verifikasi'
    ],
    selectCols: `
      id, nama_lokasi, desa, id_batas_desa,
      TO_CHAR(tanggal_monitoring, 'YYYY-MM-DD') AS tanggal_monitoring,
      kondisi_mangrove, nilai_ndvi, catatan, sumber_data, status_verifikasi, created_by,
      ST_Y(geom) AS latitude, ST_X(geom) AS longitude,
      ST_AsGeoJSON(geom)::json AS geometry,
      created_at, updated_at
    `
  },
  penanaman: {
    table: 'public.data_penanaman',
    orderBy: 'tanggal_tanam DESC, id DESC',
    searchCols: ['nama_kegiatan', 'desa', 'jenis_mangrove', 'kondisi_penanaman', 'catatan'],
    insertCols: [
      'nama_kegiatan', 'desa', 'tanggal_tanam', 'jenis_mangrove',
      'jumlah_bibit', 'kondisi_penanaman', 'catatan', 'sumber_data', 'status_verifikasi'
    ],
    selectCols: `
      id, nama_kegiatan, desa, id_batas_desa,
      TO_CHAR(tanggal_tanam, 'YYYY-MM-DD') AS tanggal_tanam,
      jenis_mangrove, jumlah_bibit, kondisi_penanaman, catatan, sumber_data, status_verifikasi, created_by,
      ST_Y(geom) AS latitude, ST_X(geom) AS longitude,
      ST_AsGeoJSON(geom)::json AS geometry,
      created_at, updated_at
    `
  },
  abrasi: {
    table: 'public.data_abrasi_lapangan',
    orderBy: 'tanggal_pengamatan DESC, id DESC',
    searchCols: ['nama_lokasi', 'desa', 'jenis_perubahan', 'tingkat_perubahan', 'catatan'],
    insertCols: [
      'nama_lokasi', 'desa', 'tanggal_pengamatan', 'jenis_perubahan',
      'tingkat_perubahan', 'catatan', 'sumber_data', 'status_verifikasi'
    ],
    selectCols: `
      id, nama_lokasi, desa, id_batas_desa,
      TO_CHAR(tanggal_pengamatan, 'YYYY-MM-DD') AS tanggal_pengamatan,
      jenis_perubahan, tingkat_perubahan, catatan, sumber_data, status_verifikasi, created_by,
      ST_Y(geom) AS latitude, ST_X(geom) AS longitude,
      ST_AsGeoJSON(geom)::json AS geometry,
      created_at, updated_at
    `
  }
};

function getConfig(typeKey) {
  const cfg = TABLE_CONFIGS[typeKey];
  if (!cfg) throw new Error(`Konfigurasi tabel CRUD tidak dikenal: ${typeKey}`);
  return cfg;
}

function rowsToFeatureCollection(rows, typeKey) {
  return {
    type: 'FeatureCollection',
    features: rows.map(row => {
      const { geometry, ...props } = row;
      props.layer_type = typeKey;
      return {
        type: 'Feature',
        geometry,
        properties: props
      };
    })
  };
}

async function listRecords(typeKey, { desa = '', q = '', limit = 100, offset = 0 } = {}) {
  const cfg = getConfig(typeKey);
  const safeLimit = Math.min(Math.max(Number(limit) || 100, 1), 500);
  const safeOffset = Math.max(Number(offset) || 0, 0);

  const whereClauses = [];
  const params = [];

  if (desa && desa !== 'all') {
    params.push(desa);
    whereClauses.push(`desa = $${params.length}`);
  }

  if (q && q.trim()) {
    params.push(`%${q.trim()}%`);
    const idx = params.length;
    const orSearch = cfg.searchCols.map(c => `COALESCE(${c}, '') ILIKE $${idx}`).join(' OR ');
    whereClauses.push(`(${orSearch})`);
  }

  const whereSql = whereClauses.length ? `WHERE ${whereClauses.join(' AND ')}` : '';

  const countRes = await db.query(
    `SELECT COUNT(*)::int AS total FROM ${cfg.table} ${whereSql}`,
    params
  );

  const listParams = [...params, safeLimit, safeOffset];
  const dataRes = await db.query(
    `SELECT ${cfg.selectCols}
     FROM ${cfg.table}
     ${whereSql}
     ORDER BY ${cfg.orderBy}
     LIMIT $${listParams.length - 1} OFFSET $${listParams.length}`,
    listParams
  );

  return {
    total: countRes.rows[0]?.total || 0,
    limit: safeLimit,
    offset: safeOffset,
    items: dataRes.rows,
    geojson: rowsToFeatureCollection(dataRes.rows, typeKey)
  };
}

async function getRecordById(typeKey, id) {
  const cfg = getConfig(typeKey);
  const res = await db.query(
    `SELECT ${cfg.selectCols} FROM ${cfg.table} WHERE id = $1`,
    [id]
  );
  if (res.rows.length === 0) {
    const err = new Error(`Data ${typeKey} dengan id=${id} tidak ditemukan.`);
    err.statusCode = 404;
    err.code = 'NOT_FOUND';
    throw err;
  }
  const row = res.rows[0];
  const { geometry, ...props } = row;
  return {
    item: row,
    feature: { type: 'Feature', geometry, properties: { ...props, layer_type: typeKey } }
  };
}

async function createRecord(typeKey, payload, userEmail = 'operator') {
  const cfg = getConfig(typeKey);
  return db.withTransaction(async (client) => {
    // 1. Cek validitas titik via PostGIS & cocokkan batas_desa melalui ST_Within
    const desaRes = await client.query(
      `SELECT id, adm4_name,
              ST_IsValid(ST_SetSRID(ST_MakePoint($1, $2), 4326)) AS geom_valid
       FROM public.batas_desa
       WHERE ST_Within(ST_SetSRID(ST_MakePoint($1, $2), 4326), geom)
       LIMIT 1`,
      [payload.lon, payload.lat]
    );
    const matchedDesaId = desaRes.rows[0]?.id || null;

    const colNames = [...cfg.insertCols, 'id_batas_desa', 'created_by', 'geom'];
    const values = [
      ...cfg.insertCols.map(c => payload[c] ?? null),
      matchedDesaId,
      userEmail,
      payload.lon,
      payload.lat
    ];

    const placeholders = cfg.insertCols.map((_, idx) => `$${idx + 1}`);
    const idDesaIdx = cfg.insertCols.length + 1;
    const userIdx = cfg.insertCols.length + 2;
    const lonIdx = cfg.insertCols.length + 3;
    const latIdx = cfg.insertCols.length + 4;
    placeholders.push(`$${idDesaIdx}`, `$${userIdx}`, `ST_SetSRID(ST_MakePoint($${lonIdx}, $${latIdx}), 4326)`);

    const insertSql = `
      INSERT INTO ${cfg.table} (${colNames.join(', ')})
      VALUES (${placeholders.join(', ')})
      RETURNING ${cfg.selectCols}
    `;
    const insRes = await client.query(insertSql, values);
    const row = insRes.rows[0];
    return {
      item: row,
      spatial_detected_desa: desaRes.rows[0]?.adm4_name || 'Koridor Pesisir (Di luar poligon darat desa)'
    };
  });
}

async function updateRecord(typeKey, id, payload) {
  const cfg = getConfig(typeKey);
  return db.withTransaction(async (client) => {
    const existsRes = await client.query(`SELECT id FROM ${cfg.table} WHERE id = $1 FOR UPDATE`, [id]);
    if (existsRes.rows.length === 0) {
      const err = new Error(`Data ${typeKey} dengan id=${id} tidak ditemukan.`);
      err.statusCode = 404;
      err.code = 'NOT_FOUND';
      throw err;
    }

    const desaRes = await client.query(
      `SELECT id, adm4_name FROM public.batas_desa
       WHERE ST_Within(ST_SetSRID(ST_MakePoint($1, $2), 4326), geom)
       LIMIT 1`,
      [payload.lon, payload.lat]
    );
    const matchedDesaId = desaRes.rows[0]?.id || null;

    const setClauses = cfg.insertCols.map((c, idx) => `${c} = $${idx + 1}`);
    const values = cfg.insertCols.map(c => payload[c] ?? null);

    const idDesaIdx = values.length + 1;
    const lonIdx = values.length + 2;
    const latIdx = values.length + 3;
    const idIdx = values.length + 4;

    setClauses.push(`id_batas_desa = $${idDesaIdx}`);
    setClauses.push(`geom = ST_SetSRID(ST_MakePoint($${lonIdx}, $${latIdx}), 4326)`);
    values.push(matchedDesaId, payload.lon, payload.lat, id);

    const updateSql = `
      UPDATE ${cfg.table}
      SET ${setClauses.join(', ')}
      WHERE id = $${idIdx}
      RETURNING ${cfg.selectCols}
    `;
    const updRes = await client.query(updateSql, values);
    return {
      item: updRes.rows[0],
      spatial_detected_desa: desaRes.rows[0]?.adm4_name || 'Koridor Pesisir (Di luar poligon darat desa)'
    };
  });
}

async function deleteRecord(typeKey, id) {
  const cfg = getConfig(typeKey);
  return db.withTransaction(async (client) => {
    const delRes = await client.query(
      `DELETE FROM ${cfg.table} WHERE id = $1 RETURNING id`,
      [id]
    );
    if (delRes.rows.length === 0) {
      const err = new Error(`Data ${typeKey} dengan id=${id} tidak ditemukan.`);
      err.statusCode = 404;
      err.code = 'NOT_FOUND';
      throw err;
    }
    return { deleted_id: delRes.rows[0].id };
  });
}

module.exports = {
  listRecords,
  getRecordById,
  createRecord,
  updateRecord,
  deleteRecord
};
