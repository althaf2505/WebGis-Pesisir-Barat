/**
 * Controller Autentikasi Operator KTH & Verifikasi Sesi
 */
const env = require('../config/env');
const { signOperatorToken, safeCompareSecret } = require('../middleware/auth');

function login(req, res, next) {
  try {
    const { access_code, operator_name } = req.body || {};
    if (!env.operatorAccessCode || !env.authSecret) {
      return res.status(503).json({
        success: false,
        error: 'Autentikasi operator belum dikonfigurasi pada server (OPERATOR_ACCESS_CODE / AUTH_SECRET kosong).'
      });
    }

    if (!safeCompareSecret(access_code, env.operatorAccessCode)) {
      return res.status(401).json({
        success: false,
        error: 'Kode akses operator tidak valid.'
      });
    }

    const opName = String(operator_name || 'Operator KTH').trim().slice(0, 80) || 'Operator KTH';
    const token = signOperatorToken({
      sub: 'operator-kth',
      name: opName,
      role: 'operator',
      exp: Date.now() + 8 * 60 * 60 * 1000 // berlaku 8 jam
    });

    res.json({
      success: true,
      token,
      user: { name: opName, role: 'operator' },
      expires_in_seconds: 8 * 3600
    });
  } catch (err) {
    next(err);
  }
}

function status(req, res) {
  res.json({
    success: true,
    authenticated: true,
    user: req.user
  });
}

module.exports = { login, status };
