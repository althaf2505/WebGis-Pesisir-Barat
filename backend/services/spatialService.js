/**
 * Layanan Analisis & Query Spasial PostGIS (EPSG:4326 -> Transformasi Metrik EPSG:32748)
 *
 * Seluruh operasi geometri dijalankan di PostgreSQL + PostGIS:
 *   1. Analisis Radius Lokasi (ST_SetSRID, ST_MakePoint, ST_Transform 32748, ST_Buffer, ST_DWithin)
 *   2. Analisis Prioritas per Desa (ST_Intersects, ST_Intersection, ST_Area pada EPSG:32748)
 *   3. Cari Data dalam Wilayah Point-in-Polygon (ST_Within / ST_Covers pada batas_desa)
 *   4. Ringkasan Validitas & Kesehatan Spasial Database
 */
const db = require('../database/pool');

/**
 * Query 1: Analisis Radius / Buffer (Meter) dari titik klik peta
 */
async function queryRadiusBuffer(lng, lat, radiusM) {
  const sql = `
    WITH center_pt AS (
      SELECT
        ST_SetSRID(ST_MakePoint($1::double precision, $2::double precision), 4326) AS pt_4326,
        ST_Transform(ST_SetSRID(ST_MakePoint($1::double precision, $2::double precision), 4326), 32748) AS pt_32748
    ),
    buf AS (
      SELECT
        pt_4326,
        pt_32748,
        ST_Buffer(pt_32748, $3::double precision) AS geom_32748,
        ST_Transform(ST_Buffer(pt_32748, $3::double precision), 4326) AS geom_4326
      FROM center_pt
    ),
    matched_grids AS (
      SELECT
        p.id_grid,
        p.desa,
        p.kelas_prioritas,
        p.skor_dss_ahp,
        p.kebutuhan_bibit,
        p.warna_hex,
        ST_Area(ST_Intersection(ST_Transform(p.geom, 32748), b.geom_32748)) / 10000.0 AS luas_irisan_ha,
        ST_Area(ST_Transform(p.geom, 32748)) / 10000.0 AS luas_grid_ha,
        ST_AsGeoJSON(p.geom)::json AS geometry
      FROM public.prioritas_rehabilitasi p
      CROSS JOIN buf b
      WHERE ST_DWithin(ST_Transform(p.geom, 32748), b.pt_32748, $3::double precision)
    ),
    matched_transek AS (
      SELECT
        t.id_transek, t.desa, t.epr_m_thn, t.status_verifikasi
      FROM public.transek_dsas t
      CROSS JOIN buf b
      WHERE ST_DWithin(ST_Transform(t.geom, 32748), b.pt_32748, $3::double precision)
    ),
    matched_monitoring AS (
      SELECT
        m.id, m.nama_lokasi, m.desa, m.kondisi_mangrove, m.status_verifikasi,
        ROUND(ST_Distance(ST_Transform(m.geom, 32748), b.pt_32748)::numeric, 1) AS jarak_m
      FROM public.monitoring_mangrove m
      CROSS JOIN buf b
      WHERE ST_DWithin(ST_Transform(m.geom, 32748), b.pt_32748, $3::double precision)
    ),
    matched_penanaman AS (
      SELECT
        pn.id, pn.nama_kegiatan, pn.desa, pn.jumlah_bibit, pn.kondisi_penanaman,
        ROUND(ST_Distance(ST_Transform(pn.geom, 32748), b.pt_32748)::numeric, 1) AS jarak_m
      FROM public.data_penanaman pn
      CROSS JOIN buf b
      WHERE ST_DWithin(ST_Transform(pn.geom, 32748), b.pt_32748, $3::double precision)
    ),
    matched_abrasi AS (
      SELECT
        ab.id, ab.nama_lokasi, ab.desa, ab.jenis_perubahan, ab.tingkat_perubahan,
        ROUND(ST_Distance(ST_Transform(ab.geom, 32748), b.pt_32748)::numeric, 1) AS jarak_m
      FROM public.data_abrasi_lapangan ab
      CROSS JOIN buf b
      WHERE ST_DWithin(ST_Transform(ab.geom, 32748), b.pt_32748, $3::double precision)
    ),
    matched_kth AS (
      SELECT
        k.id, k.nama_kth, k.desa_diklaim, k.status_verifikasi,
        ROUND(ST_Distance(ST_Transform(k.geom, 32748), b.pt_32748)::numeric, 1) AS jarak_m
      FROM public.titik_kth_indikatif k
      CROSS JOIN buf b
      WHERE ST_DWithin(ST_Transform(k.geom, 32748), b.pt_32748, $3::double precision)
    )
    SELECT
      ST_AsGeoJSON((SELECT geom_4326 FROM buf))::json AS buffer_geojson,
      ROUND((ST_Area((SELECT geom_32748 FROM buf)) / 10000.0)::numeric, 2) AS luas_zona_buffer_ha,
      (SELECT COUNT(*)::int FROM matched_grids) AS total_grid,
      (SELECT COUNT(*)::int FROM matched_grids WHERE kelas_prioritas = 'Tinggi') AS grid_tinggi,
      (SELECT COUNT(*)::int FROM matched_grids WHERE kelas_prioritas = 'Sedang') AS grid_sedang,
      (SELECT COUNT(*)::int FROM matched_grids WHERE kelas_prioritas = 'Rendah') AS grid_rendah,
      ROUND(COALESCE((SELECT SUM(luas_irisan_ha) FROM matched_grids), 0)::numeric, 2) AS total_luas_irisan_grid_ha,
      ROUND(COALESCE((SELECT SUM(luas_grid_ha) FROM matched_grids), 0)::numeric, 2) AS total_luas_penuh_grid_ha,
      COALESCE((SELECT SUM(kebutuhan_bibit)::int FROM matched_grids), 0) AS total_estimasi_bibit,
      (SELECT COUNT(*)::int FROM matched_transek) AS total_transek,
      ROUND(COALESCE((SELECT AVG(epr_m_thn) FROM matched_transek), 0)::numeric, 2) AS rata_rata_epr_m_thn,
      (SELECT COUNT(*)::int FROM matched_monitoring) AS total_monitoring,
      (SELECT COUNT(*)::int FROM matched_penanaman) AS total_penanaman,
      COALESCE((SELECT SUM(jumlah_bibit)::int FROM matched_penanaman), 0) AS total_bibit_tertanam,
      (SELECT COUNT(*)::int FROM matched_abrasi) AS total_abrasi,
      (SELECT COUNT(*)::int FROM matched_kth) AS total_kth_indikatif,
      COALESCE((SELECT json_agg(row_to_json(mg)) FROM matched_grids mg), '[]'::json) AS grids,
      COALESCE((SELECT json_agg(row_to_json(mm)) FROM matched_monitoring mm), '[]'::json) AS monitoring_items,
      COALESCE((SELECT json_agg(row_to_json(mp)) FROM matched_penanaman mp), '[]'::json) AS penanaman_items,
      COALESCE((SELECT json_agg(row_to_json(ma)) FROM matched_abrasi ma), '[]'::json) AS abrasi_items,
      COALESCE((SELECT json_agg(row_to_json(mk)) FROM matched_kth mk), '[]'::json) AS kth_items
  `;

  const res = await db.query(sql, [lng, lat, radiusM]);
  const r = res.rows[0];

  const gridsGeoJson = {
    type: 'FeatureCollection',
    features: (r.grids || []).map(g => ({
      type: 'Feature',
      geometry: g.geometry,
      properties: {
        id_grid: g.id_grid,
        desa: g.desa,
        kelas_prioritas: g.kelas_prioritas,
        skor_dss_ahp: Number(g.skor_dss_ahp),
        kebutuhan_bibit: g.kebutuhan_bibit,
        warna_hex: g.warna_hex,
        luas_irisan_ha: Number(Number(g.luas_irisan_ha).toFixed(3))
      }
    }))
  };

  return {
    query_type: 'ST_DWithin + ST_Buffer (EPSG:32748)',
    input: { lat, lng, radius_m: radiusM },
    ringkasan: {
      luas_zona_buffer_ha: Number(r.luas_zona_buffer_ha),
      total_grid: r.total_grid,
      grid_tinggi: r.grid_tinggi,
      grid_sedang: r.grid_sedang,
      grid_rendah: r.grid_rendah,
      total_luas_irisan_grid_ha: Number(r.total_luas_irisan_grid_ha),
      total_luas_penuh_grid_ha: Number(r.total_luas_penuh_grid_ha),
      total_estimasi_bibit: r.total_estimasi_bibit,
      total_transek: r.total_transek,
      rata_rata_epr_m_thn: Number(r.rata_rata_epr_m_thn),
      total_monitoring: r.total_monitoring,
      total_penanaman: r.total_penanaman,
      total_bibit_tertanam: r.total_bibit_tertanam,
      total_abrasi: r.total_abrasi,
      total_kth_indikatif: r.total_kth_indikatif
    },
    buffer_geojson: {
      type: 'Feature',
      geometry: r.buffer_geojson,
      properties: { radius_m: radiusM, luas_ha: Number(r.luas_zona_buffer_ha) }
    },
    grids_geojson: gridsGeoJson,
    detail_lapangan: {
      monitoring: r.monitoring_items || [],
      penanaman: r.penanaman_items || [],
      abrasi: r.abrasi_items || [],
      kth_indikatif: r.kth_items || []
    }
  };
}

/**
 * Query 2: Analisis Prioritas & Rekap Spasial per Desa (ST_Intersects & ST_Area EPSG:32748)
 * Catatan konsistensi:
 * - Untuk mencegah penghitungan ganda grid perbatasan saat agregasi seluruh desa,
 *   setiap grid dipasangkan ke poligon desa dengan luas irisan terbesar (DISTINCT ON id_grid).
 * - Untuk query satu desa tunggal, sistem melaporkan luas irisan di poligon darat desa
 *   maupun luas penuh grid yang bersinggungan, serta membandingkannya dengan atribut AHP desa.
 */
async function queryVillageSummary(desaName = 'all') {
  const isAll = !desaName || desaName === 'all';

  if (isAll) {
    const sqlAll = `
      WITH grid_primary_desa AS (
        SELECT DISTINCT ON (p.id_grid)
          p.id_grid,
          d.id AS id_desa,
          d.adm4_name AS desa_geometri,
          p.kelas_prioritas,
          p.kebutuhan_bibit,
          ST_Area(ST_Intersection(ST_Transform(p.geom, 32748), ST_Transform(d.geom, 32748))) / 10000.0 AS luas_irisan_ha,
          ST_Area(ST_Transform(p.geom, 32748)) / 10000.0 AS luas_penuh_ha
        FROM public.prioritas_rehabilitasi p
        JOIN public.batas_desa d ON ST_Intersects(p.geom, d.geom)
        ORDER BY p.id_grid, ST_Area(ST_Intersection(ST_Transform(p.geom, 32748), ST_Transform(d.geom, 32748))) DESC
      )
      SELECT
        d.adm4_name AS desa,
        ROUND((ST_Area(ST_Transform(d.geom, 32748)) / 10000.0)::numeric, 2) AS luas_desa_ha,
        COALESCE((SELECT COUNT(*)::int FROM grid_primary_desa g WHERE g.id_desa = d.id), 0) AS total_grid_unik,
        COALESCE((SELECT COUNT(*)::int FROM grid_primary_desa g WHERE g.id_desa = d.id AND g.kelas_prioritas = 'Tinggi'), 0) AS grid_tinggi,
        COALESCE((SELECT COUNT(*)::int FROM grid_primary_desa g WHERE g.id_desa = d.id AND g.kelas_prioritas = 'Sedang'), 0) AS grid_sedang,
        COALESCE((SELECT COUNT(*)::int FROM grid_primary_desa g WHERE g.id_desa = d.id AND g.kelas_prioritas = 'Rendah'), 0) AS grid_rendah,
        ROUND(COALESCE((SELECT SUM(luas_irisan_ha) FROM grid_primary_desa g WHERE g.id_desa = d.id AND g.kelas_prioritas = 'Tinggi'), 0)::numeric, 2) AS luas_irisan_tinggi_ha,
        ROUND(COALESCE((SELECT SUM(luas_irisan_ha) FROM grid_primary_desa g WHERE g.id_desa = d.id AND g.kelas_prioritas = 'Sedang'), 0)::numeric, 2) AS luas_irisan_sedang_ha,
        ROUND(COALESCE((SELECT SUM(luas_irisan_ha) FROM grid_primary_desa g WHERE g.id_desa = d.id AND g.kelas_prioritas = 'Rendah'), 0)::numeric, 2) AS luas_irisan_rendah_ha,
        COALESCE((SELECT SUM(kebutuhan_bibit)::int FROM grid_primary_desa g WHERE g.id_desa = d.id), 0) AS estimasi_bibit,
        (SELECT COUNT(*)::int FROM public.monitoring_mangrove m WHERE ST_Within(m.geom, d.geom)) AS jumlah_monitoring,
        (SELECT COUNT(*)::int FROM public.data_penanaman pn WHERE ST_Within(pn.geom, d.geom)) AS jumlah_penanaman,
        (SELECT COUNT(*)::int FROM public.data_abrasi_lapangan ab WHERE ST_Within(ab.geom, d.geom)) AS jumlah_abrasi
      FROM public.batas_desa d
      ORDER BY total_grid_unik DESC, d.adm4_name ASC
    `;
    const res = await db.query(sqlAll);
    return {
      query_type: 'ST_Intersects + DISTINCT ON + ST_Area (EPSG:32748)',
      desa: 'all',
      catatan_metodologi: 'Agregasi seluruh desa memetakan setiap grid ke satu desa dengan irisan terluas agar tidak terjadi penghitungan ganda. Grid pasang surut di luar poligon darat COD-AB tetap terdata pada tabel AHP penuh (964 grid).',
      rows: res.rows
    };
  }

  const sqlOne = `
    WITH target_desa AS (
      SELECT id, adm4_name, geom,
             ROUND((ST_Area(ST_Transform(geom, 32748)) / 10000.0)::numeric, 2) AS luas_desa_ha,
             ST_AsGeoJSON(geom)::json AS desa_geojson
      FROM public.batas_desa
      WHERE adm4_name = $1
      LIMIT 1
    ),
    intersect_grids AS (
      SELECT DISTINCT ON (p.id_grid)
        p.id_grid,
        p.desa AS desa_atribut_ahp,
        p.kelas_prioritas,
        p.skor_dss_ahp,
        p.kebutuhan_bibit,
        p.warna_hex,
        ST_Area(ST_Intersection(ST_Transform(p.geom, 32748), ST_Transform(td.geom, 32748))) / 10000.0 AS luas_irisan_ha,
        ST_Area(ST_Transform(p.geom, 32748)) / 10000.0 AS luas_penuh_ha,
        ST_AsGeoJSON(p.geom)::json AS geometry
      FROM public.prioritas_rehabilitasi p
      CROSS JOIN target_desa td
      WHERE ST_Intersects(p.geom, td.geom)
    )
    SELECT
      td.adm4_name AS desa,
      td.luas_desa_ha,
      td.desa_geojson,
      (SELECT COUNT(*)::int FROM intersect_grids) AS total_grid,
      (SELECT COUNT(*)::int FROM intersect_grids WHERE kelas_prioritas = 'Tinggi') AS grid_tinggi,
      (SELECT COUNT(*)::int FROM intersect_grids WHERE kelas_prioritas = 'Sedang') AS grid_sedang,
      (SELECT COUNT(*)::int FROM intersect_grids WHERE kelas_prioritas = 'Rendah') AS grid_rendah,
      ROUND(COALESCE((SELECT SUM(luas_irisan_ha) FROM intersect_grids WHERE kelas_prioritas = 'Tinggi'), 0)::numeric, 2) AS luas_irisan_tinggi_ha,
      ROUND(COALESCE((SELECT SUM(luas_irisan_ha) FROM intersect_grids WHERE kelas_prioritas = 'Sedang'), 0)::numeric, 2) AS luas_irisan_sedang_ha,
      ROUND(COALESCE((SELECT SUM(luas_irisan_ha) FROM intersect_grids WHERE kelas_prioritas = 'Rendah'), 0)::numeric, 2) AS luas_irisan_rendah_ha,
      ROUND(COALESCE((SELECT SUM(luas_penuh_ha) FROM intersect_grids WHERE kelas_prioritas = 'Tinggi'), 0)::numeric, 2) AS luas_penuh_tinggi_ha,
      ROUND(COALESCE((SELECT SUM(luas_penuh_ha) FROM intersect_grids WHERE kelas_prioritas = 'Sedang'), 0)::numeric, 2) AS luas_penuh_sedang_ha,
      ROUND(COALESCE((SELECT SUM(luas_penuh_ha) FROM intersect_grids WHERE kelas_prioritas = 'Rendah'), 0)::numeric, 2) AS luas_penuh_rendah_ha,
      COALESCE((SELECT SUM(kebutuhan_bibit)::int FROM intersect_grids), 0) AS estimasi_bibit,
      (SELECT COUNT(*)::int FROM public.monitoring_mangrove m WHERE ST_Within(m.geom, td.geom)) AS jumlah_monitoring,
      (SELECT COUNT(*)::int FROM public.data_penanaman pn WHERE ST_Within(pn.geom, td.geom)) AS jumlah_penanaman,
      COALESCE((SELECT SUM(pn.jumlah_bibit)::int FROM public.data_penanaman pn WHERE ST_Within(pn.geom, td.geom)), 0) AS total_bibit_tertanam,
      (SELECT COUNT(*)::int FROM public.data_abrasi_lapangan ab WHERE ST_Within(ab.geom, td.geom)) AS jumlah_abrasi,
      COALESCE((SELECT json_agg(row_to_json(ig)) FROM intersect_grids ig), '[]'::json) AS grids
    FROM target_desa td
  `;

  const res = await db.query(sqlOne, [desaName]);
  if (res.rows.length === 0) {
    const err = new Error(`Desa '${desaName}' tidak ditemukan pada tabel batas_desa.`);
    err.statusCode = 404;
    err.code = 'NOT_FOUND';
    throw err;
  }

  const row = res.rows[0];
  return {
    query_type: 'ST_Intersects + ST_Intersection + ST_Area (EPSG:32748) & ST_Within',
    desa: row.desa,
    luas_desa_ha: Number(row.luas_desa_ha),
    desa_geojson: { type: 'Feature', geometry: row.desa_geojson, properties: { adm4_name: row.desa } },
    ringkasan: {
      total_grid: row.total_grid,
      grid_tinggi: row.grid_tinggi,
      grid_sedang: row.grid_sedang,
      grid_rendah: row.grid_rendah,
      luas_irisan_tinggi_ha: Number(row.luas_irisan_tinggi_ha),
      luas_irisan_sedang_ha: Number(row.luas_irisan_sedang_ha),
      luas_irisan_rendah_ha: Number(row.luas_irisan_rendah_ha),
      luas_penuh_tinggi_ha: Number(row.luas_penuh_tinggi_ha),
      luas_penuh_sedang_ha: Number(row.luas_penuh_sedang_ha),
      luas_penuh_rendah_ha: Number(row.luas_penuh_rendah_ha),
      estimasi_bibit: row.estimasi_bibit,
      jumlah_monitoring: row.jumlah_monitoring,
      jumlah_penanaman: row.jumlah_penanaman,
      total_bibit_tertanam: row.total_bibit_tertanam,
      jumlah_abrasi: row.jumlah_abrasi
    },
    catatan_metodologi: 'Luas irisan dihitung menggunakan ST_Intersection dalam EPSG:32748 terhadap poligon darat COD-AB. Sebagian grid intertidal pesisir dapat memanjang di luar batas darat sehingga luas irisan lebih kecil dari luas penuh grid (1 ha/grid). Angka estimasi bibit merupakan batas atas asumsi 4.444/2.222 btg/ha.',
    grids_geojson: {
      type: 'FeatureCollection',
      features: (row.grids || []).map(g => ({
        type: 'Feature',
        geometry: g.geometry,
        properties: {
          id_grid: g.id_grid,
          desa: g.desa_atribut_ahp,
          kelas_prioritas: g.kelas_prioritas,
          skor_dss_ahp: Number(g.skor_dss_ahp),
          kebutuhan_bibit: g.kebutuhan_bibit,
          warna_hex: g.warna_hex,
          luas_irisan_ha: Number(Number(g.luas_irisan_ha).toFixed(3))
        }
      }))
    }
  };
}

/**
 * Query 3: Point-in-Polygon (ST_Within / ST_Covers terhadap batas_desa)
 */
async function queryPointInPolygon(desaName) {
  const desaRes = await db.query(
    `SELECT id, adm4_name, ST_AsGeoJSON(geom)::json AS geometry
     FROM public.batas_desa
     WHERE adm4_name = $1
     LIMIT 1`,
    [desaName]
  );
  if (desaRes.rows.length === 0) {
    const err = new Error(`Desa '${desaName}' tidak ditemukan pada tabel batas_desa.`);
    err.statusCode = 404;
    err.code = 'NOT_FOUND';
    throw err;
  }

  const sql = `
    WITH target AS (
      SELECT geom FROM public.batas_desa WHERE adm4_name = $1 LIMIT 1
    )
    SELECT
      'monitoring' AS jenis_data,
      m.id,
      m.nama_lokasi AS judul,
      m.desa AS desa_input,
      m.kondisi_mangrove AS detail_status,
      TO_CHAR(m.tanggal_monitoring, 'YYYY-MM-DD') AS tanggal,
      m.status_verifikasi,
      ST_Y(m.geom) AS latitude,
      ST_X(m.geom) AS longitude,
      ST_AsGeoJSON(m.geom)::json AS geometry
    FROM public.monitoring_mangrove m, target t
    WHERE ST_Covers(t.geom, m.geom)
    UNION ALL
    SELECT
      'penanaman' AS jenis_data,
      pn.id,
      pn.nama_kegiatan AS judul,
      pn.desa AS desa_input,
      CONCAT(pn.jenis_mangrove, ' (', pn.jumlah_bibit, ' bibit)') AS detail_status,
      TO_CHAR(pn.tanggal_tanam, 'YYYY-MM-DD') AS tanggal,
      pn.status_verifikasi,
      ST_Y(pn.geom) AS latitude,
      ST_X(pn.geom) AS longitude,
      ST_AsGeoJSON(pn.geom)::json AS geometry
    FROM public.data_penanaman pn, target t
    WHERE ST_Covers(t.geom, pn.geom)
    UNION ALL
    SELECT
      'abrasi' AS jenis_data,
      ab.id,
      ab.nama_lokasi AS judul,
      ab.desa AS desa_input,
      CONCAT(ab.jenis_perubahan, ' - ', ab.tingkat_perubahan) AS detail_status,
      TO_CHAR(ab.tanggal_pengamatan, 'YYYY-MM-DD') AS tanggal,
      ab.status_verifikasi,
      ST_Y(ab.geom) AS latitude,
      ST_X(ab.geom) AS longitude,
      ST_AsGeoJSON(ab.geom)::json AS geometry
    FROM public.data_abrasi_lapangan ab, target t
    WHERE ST_Covers(t.geom, ab.geom)
    UNION ALL
    SELECT
      'kth_indikatif' AS jenis_data,
      k.id,
      k.nama_kth AS judul,
      k.desa_diklaim AS desa_input,
      k.hasil_pip_audit AS detail_status,
      '2026-09-01' AS tanggal,
      k.status_verifikasi,
      ST_Y(k.geom) AS latitude,
      ST_X(k.geom) AS longitude,
      ST_AsGeoJSON(k.geom)::json AS geometry
    FROM public.titik_kth_indikatif k, target t
    WHERE ST_Covers(t.geom, k.geom)
  `;

  const ptsRes = await db.query(sql, [desaName]);
  const counts = {
    monitoring: ptsRes.rows.filter(r => r.jenis_data === 'monitoring').length,
    penanaman: ptsRes.rows.filter(r => r.jenis_data === 'penanaman').length,
    abrasi: ptsRes.rows.filter(r => r.jenis_data === 'abrasi').length,
    kth_indikatif: ptsRes.rows.filter(r => r.jenis_data === 'kth_indikatif').length
  };

  return {
    query_type: 'ST_Covers / Point-in-Polygon (EPSG:4326)',
    desa: desaName,
    counts,
    total_titik: ptsRes.rows.length,
    desa_geojson: {
      type: 'Feature',
      geometry: desaRes.rows[0].geometry,
      properties: { adm4_name: desaRes.rows[0].adm4_name }
    },
    points_geojson: {
      type: 'FeatureCollection',
      features: ptsRes.rows.map(r => ({
        type: 'Feature',
        geometry: r.geometry,
        properties: {
          jenis_data: r.jenis_data,
          id: r.id,
          judul: r.judul,
          desa_input: r.desa_input,
          detail_status: r.detail_status,
          tanggal: r.tanggal,
          status_verifikasi: r.status_verifikasi,
          latitude: r.latitude,
          longitude: r.longitude
        }
      }))
    },
    items: ptsRes.rows.map(({ geometry, ...rest }) => rest)
  };
}

/**
 * Ringkasan global sistem & validasi PostGIS
 */
async function querySystemSummary() {
  const sql = `
    SELECT
      PostGIS_Version() AS postgis_version,
      (SELECT COUNT(*)::int FROM public.batas_desa WHERE ST_IsValid(geom)) AS total_batas_desa_valid,
      (SELECT COUNT(*)::int FROM public.prioritas_rehabilitasi WHERE ST_IsValid(geom)) AS total_grid_prioritas_valid,
      (SELECT COUNT(*)::int FROM public.transek_dsas WHERE ST_IsValid(geom)) AS total_transek_dsas_valid,
      (SELECT COUNT(*)::int FROM public.titik_kth_indikatif WHERE ST_IsValid(geom)) AS total_kth_indikatif,
      (SELECT COUNT(*)::int FROM public.monitoring_mangrove WHERE ST_IsValid(geom)) AS total_monitoring,
      (SELECT COUNT(*)::int FROM public.data_penanaman WHERE ST_IsValid(geom)) AS total_penanaman,
      (SELECT COALESCE(SUM(jumlah_bibit), 0)::int FROM public.data_penanaman) AS total_bibit_lapangan,
      (SELECT COUNT(*)::int FROM public.data_abrasi_lapangan WHERE ST_IsValid(geom)) AS total_abrasi
  `;
  const res = await db.query(sql);
  return res.rows[0];
}

module.exports = {
  queryRadiusBuffer,
  queryVillageSummary,
  queryPointInPolygon,
  querySystemSummary
};
