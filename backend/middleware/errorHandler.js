/**
 * Middleware Penanganan Error & Route Tidak Ditemukan (Serverless-safe)
 */

function notFoundHandler(req, res) {
  res.status(404).json({
    success: false,
    error: `Endpoint tidak ditemukan: ${req.method} ${req.originalUrl}`
  });
}

function errorHandler(err, req, res, _next) {
  const status = err.statusCode || 500;
  const payload = {
    success: false,
    error: err.message || 'Terjadi kesalahan internal server.',
    code: err.code || 'INTERNAL_ERROR'
  };
  if (err.details) payload.details = err.details;

  if (status >= 500) {
    console.error(`[API Error ${status}] ${req.method} ${req.originalUrl}:`, err);
  }

  res.status(status).json(payload);
}

module.exports = {
  notFoundHandler,
  errorHandler
};
