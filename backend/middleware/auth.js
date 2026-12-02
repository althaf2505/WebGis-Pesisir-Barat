/**
 * Middleware Autentikasi & Otorisasi Operasi Tulis (POST/PUT/DELETE)
 * Mendukung:
 *   1. Supabase Auth JWT (Authorization: Bearer <access_token> diverifikasi ke SUPABASE_URL/auth/v1/user)
 *   2. Token Sesi Operator HMAC-SHA256 stateless (kompatibel penuh dengan Vercel Functions)
 *
 * Operasi tulis SELALU ditolak (401/403) untuk permintaan anonim.
 */
const crypto = require('crypto');
const env = require('../config/env');

function signOperatorToken(payloadObj) {
  if (!env.authSecret) {
    const err = new Error('AUTH_SECRET belum dikonfigurasi pada server.');
    err.statusCode = 503;
    throw err;
  }
  const payloadB64 = Buffer.from(JSON.stringify(payloadObj)).toString('base64url');
  const sig = crypto.createHmac('sha256', env.authSecret).update(payloadB64).digest('base64url');
  return `${payloadB64}.${sig}`;
}

function verifyOperatorToken(token) {
  if (!env.authSecret || !token || !token.includes('.')) return null;
  const parts = token.split('.');
  if (parts.length !== 2) return null;
  const [payloadB64, sig] = parts;
  const expectedSig = crypto.createHmac('sha256', env.authSecret).update(payloadB64).digest('base64url');

  const sigBuf = Buffer.from(sig);
  const expBuf = Buffer.from(expectedSig);
  if (sigBuf.length !== expBuf.length || !crypto.timingSafeEqual(sigBuf, expBuf)) {
    return null;
  }

  try {
    const decoded = JSON.parse(Buffer.from(payloadB64, 'base64url').toString('utf8'));
    if (decoded.exp && Date.now() > decoded.exp) return null;
    return decoded;
  } catch {
    return null;
  }
}

async function verifySupabaseJwt(token) {
  if (!env.supabaseUrl || !env.supabaseAnonKey) return null;
  try {
    const resp = await fetch(`${env.supabaseUrl.replace(/\/$/, '')}/auth/v1/user`, {
      method: 'GET',
      headers: {
        Authorization: `Bearer ${token}`,
        apikey: env.supabaseAnonKey
      }
    });
    if (!resp.ok) return null;
    const user = await resp.json();
    if (!user || !user.id) return null;
    return {
      sub: user.id,
      email: user.email || 'supabase-user',
      role: user.role || 'authenticated',
      provider: 'supabase-auth'
    };
  } catch {
    return null;
  }
}

function safeCompareSecret(inputStr, expectedStr) {
  if (!inputStr || !expectedStr) return false;
  const a = Buffer.from(String(inputStr), 'utf8');
  const b = Buffer.from(String(expectedStr), 'utf8');
  if (a.length !== b.length) return false;
  return crypto.timingSafeEqual(a, b);
}

async function requireWriteAuth(req, res, next) {
  try {
    const authHeader = req.headers.authorization || '';
    if (!authHeader.startsWith('Bearer ')) {
      return res.status(401).json({
        success: false,
        error: 'Akses tulis ditolak. Silakan masuk sebagai Operator KTH / Pengguna Terautentikasi terlebih dahulu.'
      });
    }

    const token = authHeader.slice(7).trim();
    if (!token) {
      return res.status(401).json({
        success: false,
        error: 'Token autentikasi kosong.'
      });
    }

    // 1. Cek Token Sesi Operator HMAC-SHA256
    const operatorUser = verifyOperatorToken(token);
    if (operatorUser) {
      req.user = operatorUser;
      return next();
    }

    // 2. Cek Supabase Auth JWT jika SUPABASE_URL & SUPABASE_ANON_KEY tersedia
    const sbUser = await verifySupabaseJwt(token);
    if (sbUser) {
      req.user = sbUser;
      return next();
    }

    return res.status(401).json({
      success: false,
      error: 'Token autentikasi tidak valid atau telah kedaluwarsa.'
    });
  } catch (err) {
    next(err);
  }
}

module.exports = {
  signOperatorToken,
  verifyOperatorToken,
  safeCompareSecret,
  requireWriteAuth
};
