/**
 * Entry Point Server Pengembangan Lokal (Node.js + Express)
 * Jalankan dengan: `npm start` atau `npm run dev`
 */
const app = require('./app');
const env = require('./config/env');

app.listen(env.port, () => {
  console.log('==============================================================');
  console.log('  SIG MANGROVE PASIR SAKTI — SERVER PENGEMBANGAN LOKAL');
  console.log(`  URL Aplikasi : http://localhost:${env.port}`);
  console.log(`  API Health   : http://localhost:${env.port}/api/health`);
  console.log(`  Database Env : ${env.databaseUrl ? 'DATABASE_URL Terkonfigurasi' : 'BELUM DIKONFIGURASI (.env)'}`);
  console.log('==============================================================');
});
