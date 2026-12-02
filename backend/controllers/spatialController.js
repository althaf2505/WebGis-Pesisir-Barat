/**
 * Controller Query & Analisis Spasial PostGIS serta Kesehatan Sistem
 */
const db = require('../database/pool');
const spatialService = require('../services/spatialService');
const { validateRadiusQuery, createValidationError } = require('../validators/spatialValidator');

async function health(req, res) {
  const configured = db.isDbConfigured();
  if (!configured) {
    return res.status(200).json({
      success: true,
      service: 'SIG Mangrove Pasir Sakti API',
      runtime: process.env.VERCEL ? 'vercel-serverless' : 'node-local',
      db_configured: false,
      db_connected: false,
      postgis_ready: false,
      message: 'API berjalan, namun DATABASE_URL (Supabase PostGIS) belum dikonfigurasi di environment.'
    });
  }

  try {
    const pgRes = await db.query('SELECT NOW() AS server_time, PostGIS_Version() AS postgis_version');
    return res.json({
      success: true,
      service: 'SIG Mangrove Pasir Sakti API',
      runtime: process.env.VERCEL ? 'vercel-serverless' : 'node-local',
      db_configured: true,
      db_connected: true,
      postgis_ready: true,
      postgis_version: pgRes.rows[0].postgis_version,
      server_time: pgRes.rows[0].server_time
    });
  } catch (err) {
    return res.status(503).json({
      success: false,
      service: 'SIG Mangrove Pasir Sakti API',
      db_configured: true,
      db_connected: false,
      postgis_ready: false,
      error: err.message
    });
  }
}

async function summary(req, res, next) {
  try {
    const data = await spatialService.querySystemSummary();
    res.json({ success: true, summary: data });
  } catch (err) {
    next(err);
  }
}

async function bufferAnalysis(req, res, next) {
  try {
    const params = validateRadiusQuery(req.query);
    const data = await spatialService.queryRadiusBuffer(params.lon, params.lat, params.radius_m);
    res.json({ success: true, ...data });
  } catch (err) {
    next(err);
  }
}

async function villageSummary(req, res, next) {
  try {
    const desa = String(req.query.desa || 'all').trim();
    const data = await spatialService.queryVillageSummary(desa);
    res.json({ success: true, ...data });
  } catch (err) {
    next(err);
  }
}

async function pointInPolygon(req, res, next) {
  try {
    const desa = String(req.query.desa || '').trim();
    if (!desa || desa === 'all') {
      throw createValidationError('Parameter query ?desa= wajib diisi dengan nama desa (mis. Mulyo Sari, Purworejo, atau Labuhan Ratu).');
    }
    const data = await spatialService.queryPointInPolygon(desa);
    res.json({ success: true, ...data });
  } catch (err) {
    next(err);
  }
}

module.exports = {
  health,
  summary,
  bufferAnalysis,
  villageSummary,
  pointInPolygon
};
