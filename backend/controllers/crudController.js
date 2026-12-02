/**
 * Controller Generik untuk CRUD Tabel Monitoring, Penanaman, dan Abrasi Lapangan
 */
const crudService = require('../services/crudService');
const {
  validateIdParam,
  validateMonitoringPayload,
  validatePenanamanPayload,
  validateAbrasiPayload
} = require('../validators/spatialValidator');

const VALIDATORS = {
  monitoring: validateMonitoringPayload,
  penanaman: validatePenanamanPayload,
  abrasi: validateAbrasiPayload
};

function makeCrudController(typeKey) {
  const validatePayload = VALIDATORS[typeKey];

  return {
    async list(req, res, next) {
      try {
        const result = await crudService.listRecords(typeKey, {
          desa: req.query.desa,
          q: req.query.q,
          limit: req.query.limit,
          offset: req.query.offset
        });
        res.json({ success: true, ...result });
      } catch (err) {
        next(err);
      }
    },

    async getById(req, res, next) {
      try {
        const id = validateIdParam(req.params.id);
        const result = await crudService.getRecordById(typeKey, id);
        res.json({ success: true, ...result });
      } catch (err) {
        next(err);
      }
    },

    async create(req, res, next) {
      try {
        const cleanPayload = validatePayload(req.body || {});
        const actor = req.user?.name || req.user?.email || 'operator';
        const result = await crudService.createRecord(typeKey, cleanPayload, actor);
        res.status(201).json({
          success: true,
          message: `Data ${typeKey} berhasil disimpan ke PostgreSQL/PostGIS.`,
          ...result
        });
      } catch (err) {
        next(err);
      }
    },

    async update(req, res, next) {
      try {
        const id = validateIdParam(req.params.id);
        const cleanPayload = validatePayload(req.body || {});
        const result = await crudService.updateRecord(typeKey, id, cleanPayload);
        res.json({
          success: true,
          message: `Data ${typeKey} #${id} berhasil diperbarui di database.`,
          ...result
        });
      } catch (err) {
        next(err);
      }
    },

    async remove(req, res, next) {
      try {
        const id = validateIdParam(req.params.id);
        const result = await crudService.deleteRecord(typeKey, id);
        res.json({
          success: true,
          message: `Data ${typeKey} #${id} berhasil dihapus dari database.`,
          ...result
        });
      } catch (err) {
        next(err);
      }
    }
  };
}

module.exports = { makeCrudController };
