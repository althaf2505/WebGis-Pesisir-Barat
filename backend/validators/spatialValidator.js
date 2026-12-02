/**
 * Validator Input & Data Spasial (EPSG:4326 / WGS 84 untuk wilayah Kec. Pasir Sakti)
 * Menolak pertukaran lat/lon, koordinat di luar area studi, tipe geometri salah, serta atribut invalid.
 */

// Bounding box area studi Kec. Pasir Sakti & koridor pesisir AOI (dengan toleransi wajar pesisir)
const STUDY_BBOX = {
  lonMin: 105.60,
  lonMax: 105.90,
  latMin: -5.72,
  latMax: -5.20
};

const PASIR_SAKTI_BBOX = {
  lonMin: 105.71,
  lonMax: 105.85,
  latMin: -5.64,
  latMax: -5.45
};

const VALID_DESA_PASIR_SAKTI = [
  'Mulyo Sari',
  'Purworejo',
  'Labuhan Ratu',
  'Pasir Sakti',
  'Mekar Sari',
  'Rejo Mulyo',
  'Kedung Ringin',
  'Sumur Kucing',
  'Koridor Pesisir (Luar Batas Darat)'
];

function createValidationError(message, details = null) {
  const err = new Error(message);
  err.statusCode = 400;
  err.code = 'VALIDATION_ERROR';
  if (details) err.details = details;
  return err;
}

function validateCoordinates(rawLat, rawLon, { strictPasirSakti = true } = {}) {
  const lat = Number(rawLat);
  const lon = Number(rawLon);

  if (!Number.isFinite(lat) || !Number.isFinite(lon)) {
    throw createValidationError('Koordinat latitude dan longitude harus berupa angka yang valid.');
  }

  // Deteksi pertukaran latitude dan longitude secara eksplisit
  if (lat > 90 && lon >= -90 && lon <= 90) {
    throw createValidationError(
      `Koordinat tampak tertukar (latitude=${lat}, longitude=${lon}). Untuk Pasir Sakti, latitude sekitar -5.5x dan longitude sekitar 105.8x.`
    );
  }
  if (Math.abs(lat) > 90 || Math.abs(lon) > 180) {
    throw createValidationError('Koordinat berada di luar rentang derajat WGS 84 yang sah (-90..90 lat, -180..180 lon).');
  }

  const box = strictPasirSakti ? PASIR_SAKTI_BBOX : STUDY_BBOX;
  if (lon < box.lonMin || lon > box.lonMax || lat < box.latMin || lat > box.latMax) {
    throw createValidationError(
      `Koordinat (${lat.toFixed(5)}, ${lon.toFixed(5)}) berada di luar area studi Kecamatan Pasir Sakti (lon ${box.lonMin}..${box.lonMax}, lat ${box.latMin}..${box.latMax}).`
    );
  }

  return { lat, lon };
}

function validateDateString(dateStr, fieldLabel = 'tanggal') {
  if (!dateStr || typeof dateStr !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(dateStr)) {
    throw createValidationError(`${fieldLabel} wajib berformat YYYY-MM-DD.`);
  }
  const d = new Date(`${dateStr}T00:00:00Z`);
  if (Number.isNaN(d.getTime())) {
    throw createValidationError(`${fieldLabel} tidak merupakan tanggal yang valid.`);
  }
  return dateStr;
}

function sanitizeText(val, fieldLabel, maxLen = 150, required = true) {
  if (val === undefined || val === null) {
    if (required) throw createValidationError(`${fieldLabel} wajib diisi.`);
    return null;
  }
  const str = String(val).trim();
  if (required && str.length === 0) {
    throw createValidationError(`${fieldLabel} tidak boleh kosong.`);
  }
  if (str.length > maxLen) {
    throw createValidationError(`${fieldLabel} melebihi batas maksimum ${maxLen} karakter.`);
  }
  return str;
}

function validateMonitoringPayload(body) {
  const { lat, lon } = validateCoordinates(body.latitude ?? body.lat, body.longitude ?? body.lon);
  const nama_lokasi = sanitizeText(body.nama_lokasi, 'Nama lokasi', 150, true);
  const desa = sanitizeText(body.desa, 'Desa', 100, true);
  const tanggal_monitoring = validateDateString(body.tanggal_monitoring, 'Tanggal monitoring');

  const allowedKondisi = ['Sehat', 'Waspada', 'Kritis'];
  if (!allowedKondisi.includes(body.kondisi_mangrove)) {
    throw createValidationError(`kondisi_mangrove harus salah satu dari: ${allowedKondisi.join(', ')}.`);
  }

  let nilai_ndvi = null;
  if (body.nilai_ndvi !== undefined && body.nilai_ndvi !== null && body.nilai_ndvi !== '') {
    nilai_ndvi = Number(body.nilai_ndvi);
    if (!Number.isFinite(nilai_ndvi) || nilai_ndvi < -1.0 || nilai_ndvi > 1.0) {
      throw createValidationError('nilai_ndvi harus berada pada rentang -1.000 hingga 1.000.');
    }
  }

  const status_verifikasi = ['perlu_verifikasi_lapangan', 'terverifikasi_lapangan', 'indikatif_belum_verifikasi'].includes(body.status_verifikasi)
    ? body.status_verifikasi
    : 'perlu_verifikasi_lapangan';

  return {
    nama_lokasi,
    desa,
    tanggal_monitoring,
    kondisi_mangrove: body.kondisi_mangrove,
    nilai_ndvi,
    catatan: sanitizeText(body.catatan, 'Catatan', 1000, false) || '',
    sumber_data: sanitizeText(body.sumber_data, 'Sumber data', 150, false) || 'Input Lapangan WebGIS SI-PPEM',
    status_verifikasi,
    lat,
    lon
  };
}

function validatePenanamanPayload(body) {
  const { lat, lon } = validateCoordinates(body.latitude ?? body.lat, body.longitude ?? body.lon);
  const nama_kegiatan = sanitizeText(body.nama_kegiatan, 'Nama kegiatan', 150, true);
  const desa = sanitizeText(body.desa, 'Desa', 100, true);
  const tanggal_tanam = validateDateString(body.tanggal_tanam, 'Tanggal tanam');
  const jenis_mangrove = sanitizeText(body.jenis_mangrove, 'Jenis mangrove', 120, true);

  const jumlah_bibit = Number(body.jumlah_bibit);
  if (!Number.isInteger(jumlah_bibit) || jumlah_bibit <= 0 || jumlah_bibit > 5000000) {
    throw createValidationError('jumlah_bibit harus berupa bilangan bulat antara 1 hingga 5.000.000.');
  }

  const allowedKondisi = ['Baru Tanam', 'Tumbuh Baik', 'Perlu Penyulaman', 'Terdampak Abrasi'];
  if (!allowedKondisi.includes(body.kondisi_penanaman)) {
    throw createValidationError(`kondisi_penanaman harus salah satu dari: ${allowedKondisi.join(', ')}.`);
  }

  const status_verifikasi = ['perlu_verifikasi_lapangan', 'terverifikasi_lapangan', 'indikatif_belum_verifikasi'].includes(body.status_verifikasi)
    ? body.status_verifikasi
    : 'perlu_verifikasi_lapangan';

  return {
    nama_kegiatan,
    desa,
    tanggal_tanam,
    jenis_mangrove,
    jumlah_bibit,
    kondisi_penanaman: body.kondisi_penanaman,
    catatan: sanitizeText(body.catatan, 'Catatan', 1000, false) || '',
    sumber_data: sanitizeText(body.sumber_data, 'Sumber data', 150, false) || 'Input Penanaman KTH WebGIS SI-PPEM',
    status_verifikasi,
    lat,
    lon
  };
}

function validateAbrasiPayload(body) {
  const { lat, lon } = validateCoordinates(body.latitude ?? body.lat, body.longitude ?? body.lon);
  const nama_lokasi = sanitizeText(body.nama_lokasi, 'Nama lokasi', 150, true);
  const desa = sanitizeText(body.desa, 'Desa', 100, true);
  const tanggal_pengamatan = validateDateString(body.tanggal_pengamatan, 'Tanggal pengamatan');

  const allowedJenis = ['Abrasi', 'Akresi', 'Stabil', 'Kerusakan Tajuk'];
  if (!allowedJenis.includes(body.jenis_perubahan)) {
    throw createValidationError(`jenis_perubahan harus salah satu dari: ${allowedJenis.join(', ')}.`);
  }

  const allowedTingkat = ['Ringan', 'Sedang', 'Berat'];
  if (!allowedTingkat.includes(body.tingkat_perubahan)) {
    throw createValidationError(`tingkat_perubahan harus salah satu dari: ${allowedTingkat.join(', ')}.`);
  }

  const status_verifikasi = ['perlu_verifikasi_lapangan', 'terverifikasi_lapangan', 'indikatif_belum_verifikasi'].includes(body.status_verifikasi)
    ? body.status_verifikasi
    : 'perlu_verifikasi_lapangan';

  return {
    nama_lokasi,
    desa,
    tanggal_pengamatan,
    jenis_perubahan: body.jenis_perubahan,
    tingkat_perubahan: body.tingkat_perubahan,
    catatan: sanitizeText(body.catatan, 'Catatan', 1000, false) || '',
    sumber_data: sanitizeText(body.sumber_data, 'Sumber data', 150, false) || 'Input Pengamatan Abrasi WebGIS SI-PPEM',
    status_verifikasi,
    lat,
    lon
  };
}

function validateRadiusQuery(queryObj) {
  const { lat, lon } = validateCoordinates(queryObj.lat, queryObj.lng ?? queryObj.lon, { strictPasirSakti: false });
  const radius = Number(queryObj.radius_m ?? queryObj.radius);
  if (!Number.isFinite(radius) || radius < 50 || radius > 10000) {
    throw createValidationError('Parameter radius_m harus antara 50 hingga 10.000 meter.');
  }
  return { lat, lon, radius_m: Math.round(radius) };
}

function validateIdParam(rawId) {
  const id = Number(rawId);
  if (!Number.isInteger(id) || id <= 0) {
    throw createValidationError('Parameter id harus berupa bilangan bulat positif.');
  }
  return id;
}

module.exports = {
  STUDY_BBOX,
  PASIR_SAKTI_BBOX,
  VALID_DESA_PASIR_SAKTI,
  createValidationError,
  validateCoordinates,
  validateMonitoringPayload,
  validatePenanamanPayload,
  validateAbrasiPayload,
  validateRadiusQuery,
  validateIdParam
};
