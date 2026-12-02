const express = require('express');
const spatialController = require('../controllers/spatialController');

const router = express.Router();
router.get('/summary', spatialController.summary);
router.get('/buffer', spatialController.bufferAnalysis);
router.get('/radius', spatialController.bufferAnalysis);
router.get('/village-summary', spatialController.villageSummary);
router.get('/point-in-polygon', spatialController.pointInPolygon);

module.exports = router;
