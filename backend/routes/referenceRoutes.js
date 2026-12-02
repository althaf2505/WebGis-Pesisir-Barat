const express = require('express');
const referenceController = require('../controllers/referenceController');

const router = express.Router();
router.get('/batas-desa', referenceController.batasDesa);
router.get('/prioritas', referenceController.prioritas);
router.get('/transek', referenceController.transek);

module.exports = router;
