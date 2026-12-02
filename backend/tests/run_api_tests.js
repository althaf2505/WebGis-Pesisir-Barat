/**
 * Suite Pengujian Otomatis API Express, Validasi Spasial, Keamanan Auth, & Kesiapan Vercel
 * Jalankan: `npm run test:api`
 */
const assert = require('assert');
const http = require('http');
const fs = require('fs');
const path = require('path');

// Konfigurasi env uji sementara (tanpa mengubah file .env nyata atau membocorkan secret)
process.env.AUTH_SECRET = process.env.AUTH_SECRET || 'test_secret_minimal_32_karakter_aman_lokal';
process.env.OPERATOR_ACCESS_CODE = process.env.OPERATOR_ACCESS_CODE || 'test-operator-code';

const app = require('../app');
const apiEntry = require('../../api/index');
const validator = require('../validators/spatialValidator');

function requestJson(server, method, urlPath, body = null, headers = {}) {
  return new Promise((resolve, reject) => {
    const addr = server.address();
    const data = body ? JSON.stringify(body) : null;
    const req = http.request({
      hostname: '127.0.0.1',
      port: addr.port,
      path: urlPath,
      method,
      headers: {
        ...(data ? { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(data) } : {}),
        ...headers
      }
    }, (res) => {
      let raw = '';
      res.on('data', chunk => { raw += chunk; });
      res.on('end', () => {
        try {
          resolve({ status: res.statusCode, body: raw ? JSON.parse(raw) : {} });
        } catch {
          resolve({ status: res.statusCode, body: raw });
        }
      });
    });
    req.on('error', reject);
    if (data) req.write(data);
    req.end();
  });
}

async function runTests() {
  let passed = 0;
  let skipped = 0;
  const check = (name, fn) => {
    fn();
    console.log(`  [PASS] ${name}`);
    passed++;
  };

  console.log('=== 1. PENGUJIAN VALIDATOR SPASIAL & INPUT ===');
  check('Validasi koordinat Pasir Sakti valid (-5.5105, 105.8165)', () => {
    const res = validator.validateCoordinates(-5.5105, 105.8165);
    assert.strictEqual(res.lat, -5.5105);
    assert.strictEqual(res.lon, 105.8165);
  });

  check('Menolak pertukaran lat/lon (lat=105.81, lon=-5.51)', () => {
    assert.throws(() => validator.validateCoordinates(105.81, -5.51), /tertukar/i);
  });

  check('Menolak koordinat di luar area studi (-6.20, 106.80)', () => {
    assert.throws(() => validator.validateCoordinates(-6.20, 106.80), /luar area studi/i);
  });

  check('Menolak payload monitoring dengan NDVI invalid (1.8)', () => {
    assert.throws(() => validator.validateMonitoringPayload({
      nama_lokasi: 'Uji', desa: 'Mulyo Sari', tanggal_monitoring: '2026-12-02',
      kondisi_mangrove: 'Sehat', nilai_ndvi: 1.8, lat: -5.51, lon: 105.81
    }), /nilai_ndvi/i);
  });

  check('Menolak payload penanaman dengan jumlah_bibit <= 0', () => {
    assert.throws(() => validator.validatePenanamanPayload({
      nama_kegiatan: 'Uji', desa: 'Labuhan Ratu', tanggal_tanam: '2026-12-02',
      jenis_mangrove: 'Rhizophora', jumlah_bibit: 0, kondisi_penanaman: 'Baru Tanam',
      lat: -5.57, lon: 105.81
    }), /jumlah_bibit/i);
  });

  check('Menolak radius buffer di luar batas (25 m atau 20000 m)', () => {
    assert.throws(() => validator.validateRadiusQuery({ lat: -5.51, lng: 105.81, radius_m: 25 }), /radius_m/i);
    assert.throws(() => validator.validateRadiusQuery({ lat: -5.51, lng: 105.81, radius_m: 20000 }), /radius_m/i);
  });

  console.log('\n=== 2. PENGUJIAN VERCEL ENTRYPOINT & STATIC ASSETS ===');
  check('api/index.js mengekspor Express app function (tanpa app.listen)', () => {
    assert.strictEqual(typeof apiEntry, 'function');
  });

  check('public/index.html dan 12 GeoJSON tersedia di public/data/', () => {
    const root = path.resolve(__dirname, '..', '..');
    assert(fs.existsSync(path.join(root, 'public', 'index.html')));
    const gjCount = fs.readdirSync(path.join(root, 'public', 'data')).filter(f => f.endsWith('.geojson')).length;
    assert(gjCount >= 12, `Expected >= 12 GeoJSONs in public/data, got ${gjCount}`);
    assert(fs.existsSync(path.join(root, 'vercel.json')));
    assert(fs.existsSync(path.join(root, '.vercelignore')));
  });

  console.log('\n=== 3. PENGUJIAN HTTP API, AUTH, & PENANGANAN ERROR DB ===');
  const server = http.createServer(app);
  await new Promise(r => server.listen(0, '127.0.0.1', r));

  try {
    const health = await requestJson(server, 'GET', '/api/health');
    assert.strictEqual(health.status === 200 || health.status === 503, true);
    assert.strictEqual(health.body.service, 'SIG Mangrove Pasir Sakti API');
    console.log(`  [PASS] GET /api/health -> HTTP ${health.status} (db_configured=${health.body.db_configured})`);
    passed++;

    // Uji Penolakan Operasi Tulis Anonim
    for (const [m, p] of [['POST', '/api/monitoring'], ['PUT', '/api/penanaman/1'], ['DELETE', '/api/abrasi/1']]) {
      const rAnon = await requestJson(server, m, p, {});
      assert.strictEqual(rAnon.status, 401);
    }
    console.log('  [PASS] Operasi tulis anonim (POST/PUT/DELETE) ditolak dengan HTTP 401');
    passed++;

    // Uji Login Salah & Benar
    const badLogin = await requestJson(server, 'POST', '/api/auth/login', { access_code: 'salah' });
    assert.strictEqual(badLogin.status, 401);
    const okLogin = await requestJson(server, 'POST', '/api/auth/login', {
      operator_name: 'QA Tester',
      access_code: process.env.OPERATOR_ACCESS_CODE
    });
    assert.strictEqual(okLogin.status, 200);
    assert(okLogin.body.token);
    const token = okLogin.body.token;

    const statusRes = await requestJson(server, 'GET', '/api/auth/status', null, { Authorization: `Bearer ${token}` });
    assert.strictEqual(statusRes.status, 200);
    assert.strictEqual(statusRes.body.authenticated, true);
    console.log('  [PASS] Autentikasi Operator (/api/auth/login & /api/auth/status) berjalan benar');
    passed++;

    // Uji Live Database CRUD & PostGIS hanya jika DATABASE_URL aktif
    if (!process.env.DATABASE_URL) {
      const noDbRes = await requestJson(server, 'GET', '/api/monitoring');
      assert.strictEqual(noDbRes.status, 503);
      assert.strictEqual(noDbRes.body.code, 'DB_NOT_CONFIGURED');
      console.log('  [PASS] Error DB belum dikonfigurasi ditangani rapi dengan HTTP 503 DB_NOT_CONFIGURED');
      passed++;
      console.log('  [SKIP] Live CRUD & Query PostGIS dilewati karena DATABASE_URL Supabase belum diisi di .env');
      skipped++;
    } else {
      // Live DB end-to-end CRUD test (Create -> Read -> Update -> Delete)
      for (const [tk, createBody, updateBody] of [
        [
          'monitoring',
          { nama_lokasi: 'QA Test Monitoring', desa: 'Mulyo Sari', tanggal_monitoring: '2026-12-02', kondisi_mangrove: 'Waspada', nilai_ndvi: 0.48, lat: -5.5105, lon: 105.8165 },
          { nama_lokasi: 'QA Test Monitoring Updated', desa: 'Mulyo Sari', tanggal_monitoring: '2026-12-02', kondisi_mangrove: 'Sehat', nilai_ndvi: 0.62, lat: -5.5110, lon: 105.8168 }
        ],
        [
          'penanaman',
          { nama_kegiatan: 'QA Tanam KTH', desa: 'Labuhan Ratu', tanggal_tanam: '2026-12-02', jenis_mangrove: 'Rhizophora apiculata', jumlah_bibit: 250, kondisi_penanaman: 'Baru Tanam', lat: -5.5725, lon: 105.8115 },
          { nama_kegiatan: 'QA Tanam KTH Updated', desa: 'Labuhan Ratu', tanggal_tanam: '2026-12-02', jenis_mangrove: 'Rhizophora mucronata', jumlah_bibit: 300, kondisi_penanaman: 'Tumbuh Baik', lat: -5.5730, lon: 105.8118 }
        ],
        [
          'abrasi',
          { nama_lokasi: 'QA Abrasi Pantai', desa: 'Mulyo Sari', tanggal_pengamatan: '2026-12-02', jenis_perubahan: 'Abrasi', tingkat_perubahan: 'Berat', lat: -5.5050, lon: 105.8200 },
          { nama_lokasi: 'QA Abrasi Pantai Updated', desa: 'Mulyo Sari', tanggal_pengamatan: '2026-12-02', jenis_perubahan: 'Abrasi', tingkat_perubahan: 'Sedang', lat: -5.5055, lon: 105.8195 }
        ]
      ]) {
        const headers = { Authorization: `Bearer ${token}` };
        const cr = await requestJson(server, 'POST', `/api/${tk}`, createBody, headers);
        assert.strictEqual(cr.status, 201, `Create ${tk} failed: ${JSON.stringify(cr.body)}`);
        const id = cr.body.item.id;
        const rd = await requestJson(server, 'GET', `/api/${tk}/${id}`);
        assert.strictEqual(rd.status, 200);
        const up = await requestJson(server, 'PUT', `/api/${tk}/${id}`, updateBody, headers);
        assert.strictEqual(up.status, 200);
        const dl = await requestJson(server, 'DELETE', `/api/${tk}/${id}`, null, headers);
        assert.strictEqual(dl.status, 200);
        const gone = await requestJson(server, 'GET', `/api/${tk}/${id}`);
        assert.strictEqual(gone.status, 404);
        console.log(`  [PASS] Live CRUD PostGIS ${tk} (POST -> GET -> PUT -> DELETE -> 404)`);
        passed++;
      }

      const bufRes = await requestJson(server, 'GET', '/api/spatial/buffer?lat=-5.5105&lng=105.8165&radius_m=1000');
      assert.strictEqual(bufRes.status, 200);
      assert(bufRes.body.ringkasan.total_grid > 0);

      const vilRes = await requestJson(server, 'GET', '/api/spatial/village-summary?desa=Mulyo%20Sari');
      assert.strictEqual(vilRes.status, 200);
      assert(vilRes.body.ringkasan.total_grid > 0);

      const pipRes = await requestJson(server, 'GET', '/api/spatial/point-in-polygon?desa=Labuhan%20Ratu');
      assert.strictEqual(pipRes.status, 200);
      console.log('  [PASS] Live PostGIS Spatial Queries (buffer, village-summary, point-in-polygon)');
      passed++;
    }
  } finally {
    server.close();
  }

  console.log(`\nRINGKASAN TEST API: ${passed} PASS, ${skipped} SKIPPED (0 FAIL)`);
}

runTests().catch(err => {
  console.error('[FAIL]', err);
  process.exit(1);
});
