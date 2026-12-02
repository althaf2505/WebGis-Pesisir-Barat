/**
 * Controller Data Referensi Spasial dari PostGIS
 */
const referenceService = require('../services/referenceService');

async function batasDesa(req, res, next) {
  try {
    const geojson = await referenceService.getBatasDesa();
    res.json({ success: true, total: geojson.features.length, geojson });
  } catch (err) {
    next(err);
  }
}

async function prioritas(req, res, next) {
  try {
    const result = await referenceService.getPrioritas({
      desa: req.query.desa,
      kelas: req.query.kelas,
      limit: req.query.limit,
      offset: req.query.offset
    });
    res.json({ success: true, ...result });
  } catch (err) {
    next(err);
  }
}

async function transek(req, res, next) {
  try {
    const result = await referenceService.getTransek({
      desa: req.query.desa,
      limit: req.query.limit,
      offset: req.query.offset
    });
    res.json({ success: true, ...result });
  } catch (err) {
    next(err);
  }
}

module.exports = {
  batasDesa,
  prioritas,
  transek
};
