/**
 * Entry Point Vercel Serverless Function (https://vercel.com/docs/frameworks/backend/express)
 * Meng-export instance Express tanpa app.listen().
 */
const app = require('../backend/app');

module.exports = app;
