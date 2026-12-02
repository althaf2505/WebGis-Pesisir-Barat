/**
 * Aplikasi Express.js Utama (Kompatibel Vercel Functions & Pengembangan Lokal)
 * - Di Vercel: diekspor melalui api/index.js; file statis di public/ dilayani otomatis oleh CDN Vercel.
 * - Di Lokal: backend/server.js menjalankan app.listen() dan express.static('public').
 */
const path = require('path');
const express = require('express');
const cors = require('cors');

const env = require('./config/env');
const spatialController = require('./controllers/spatialController');
const authRoutes = require('./routes/authRoutes');
const monitoringRoutes = require('./routes/monitoringRoutes');
const penanamanRoutes = require('./routes/penanamanRoutes');
const abrasiRoutes = require('./routes/abrasiRoutes');
const referenceRoutes = require('./routes/referenceRoutes');
const spatialRoutes = require('./routes/spatialRoutes');
const { notFoundHandler, errorHandler } = require('./middleware/errorHandler');

const app = express();

// Konfigurasi CORS berbasis environment variable (tanpa hardcode localhost di production)
const allowedOrigins = env.corsOrigin
  ? env.corsOrigin.split(',').map(s => s.trim()).filter(Boolean)
  : [];

app.use(cors({
  origin(origin, callback) {
    // Izinkan request same-origin / non-browser tools (curl / test runner)
    if (!origin) return callback(null, true);
    if (allowedOrigins.includes('*') || allowedOrigins.includes(origin)) {
      return callback(null, true);
    }
    // Saat production Vercel same-origin, izinkan domain vercel.app terkait bila CORS_ORIGIN belum diisi
    if (allowedOrigins.length === 0) {
      return callback(null, true);
    }
    return callback(new Error(`Origin '${origin}' tidak diizinkan oleh kebijakan CORS.`));
  },
  methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
  allowedHeaders: ['Content-Type', 'Authorization']
}));

app.use(express.json({ limit: '1mb' }));

// Endpoint Kesehatan & Koneksi Supabase PostGIS
app.get('/api/health', spatialController.health);

// Endpoint Autentikasi & CRUD Persisten
app.use('/api/auth', authRoutes);
app.use('/api/monitoring', monitoringRoutes);
app.use('/api/penanaman', penanamanRoutes);
app.use('/api/abrasi', abrasiRoutes);

// Endpoint Referensi & Query Spasial PostGIS
app.use('/api/referensi', referenceRoutes);
app.use('/api/spatial', spatialRoutes);

// Sajikan aset statis public/ hanya saat berjalan secara lokal (di Vercel dilayani CDN otomatis)
if (!env.isVercel) {
  const publicDir = path.resolve(__dirname, '..', 'public');
  app.use(express.static(publicDir));
}

// 404 untuk /api/* dan Global Error Handler
app.use('/api', notFoundHandler);
app.use(errorHandler);

module.exports = app;
