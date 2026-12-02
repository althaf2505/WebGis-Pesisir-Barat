const express = require('express');
const authController = require('../controllers/authController');
const { requireWriteAuth } = require('../middleware/auth');

const router = express.Router();
router.post('/login', authController.login);
router.get('/status', requireWriteAuth, authController.status);

module.exports = router;
