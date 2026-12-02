/**
 * Pengelola Pool Koneksi PostgreSQL + PostGIS (Kompatibel Vercel + Supabase Transaction Pooler)
 * - Menggunakan max pool kecil (default 1 di Vercel) agar tidak kehabisan koneksi pada serverless
 * - SSL aktif untuk Supabase
 * - Tidak memakai named prepared statements
 */
const { Pool } = require('pg');
const env = require('../config/env');

let poolInstance = null;

function isDbConfigured() {
  return Boolean(env.databaseUrl);
}

function getPool() {
  if (!isDbConfigured()) {
    const err = new Error('DATABASE_URL belum dikonfigurasi pada environment variable (.env / Vercel).');
    err.statusCode = 503;
    err.code = 'DB_NOT_CONFIGURED';
    throw err;
  }

  if (!poolInstance) {
    poolInstance = new Pool({
      connectionString: env.databaseUrl,
      ssl: env.dbSsl ? { rejectUnauthorized: false } : false,
      max: env.dbPoolMax,
      idleTimeoutMillis: 10000,
      connectionTimeoutMillis: 10000
    });

    poolInstance.on('error', (err) => {
      console.error('[PostgreSQL Pool Error]', err.message);
    });
  }

  return poolInstance;
}

/**
 * Menjalankan query SQL berparameter secara stateless (aman untuk Supavisor Transaction Mode)
 */
async function query(sql, params = []) {
  const pool = getPool();
  try {
    return await pool.query(sql, params);
  } catch (err) {
    if (err.code === 'ECONNREFUSED' || err.code === 'ENOTFOUND' || err.code === 'ETIMEDOUT') {
      const connErr = new Error(`Koneksi database PostgreSQL/PostGIS gagal: ${err.message}`);
      connErr.statusCode = 503;
      connErr.code = 'DB_CONNECTION_ERROR';
      throw connErr;
    }
    throw err;
  }
}

/**
 * Menjalankan operasi dalam satu transaksi PostgreSQL (BEGIN -> COMMIT / ROLLBACK)
 */
async function withTransaction(workFn) {
  const pool = getPool();
  const client = await pool.connect();
  try {
    await client.query('BEGIN');
    const result = await workFn(client);
    await client.query('COMMIT');
    return result;
  } catch (err) {
    await client.query('ROLLBACK').catch(() => {});
    throw err;
  } finally {
    client.release();
  }
}

module.exports = {
  isDbConfigured,
  getPool,
  query,
  withTransaction
};
