const path = require('path');

// Muat .env hanya jika tersedia secara lokal (Vercel menyuntikkan env vars secara otomatis)
if (!process.env.VERCEL) {
  require('dotenv').config({ path: path.resolve(__dirname, '..', '..', '.env') });
}

const isProduction = process.env.NODE_ENV === 'production' || Boolean(process.env.VERCEL);

module.exports = {
  port: Number(process.env.PORT || 3000),
  isVercel: Boolean(process.env.VERCEL),
  isProduction,
  databaseUrl: (process.env.DATABASE_URL || '').trim(),
  dbSsl: process.env.DB_SSL !== 'false',
  dbPoolMax: Number(process.env.DB_POOL_MAX || (process.env.VERCEL ? 1 : 5)),
  corsOrigin: (process.env.CORS_ORIGIN || '').trim(),
  authSecret: (process.env.AUTH_SECRET || '').trim(),
  operatorAccessCode: (process.env.OPERATOR_ACCESS_CODE || '').trim(),
  supabaseUrl: (process.env.SUPABASE_URL || '').trim(),
  supabaseAnonKey: (process.env.SUPABASE_ANON_KEY || '').trim()
};
