/**
 * Konfigurasi Endpoint API Terpusat (Tanpa Hardcode Localhost di Produksi)
 * - Same-origin ('') digunakan otomatis saat aplikasi berjalan di Vercel maupun server Express lokal (port 3000).
 * - Jika dibuka dari Live Server terpisah, dapat membaca override window.__APP_API_BASE__ jika disediakan.
 */
window.APP_CONFIG = {
  API_BASE_URL: (typeof window.__APP_API_BASE__ === 'string') ? window.__APP_API_BASE__ : '',
  apiUrl(endpoint) {
    const cleanPath = endpoint.startsWith('/') ? endpoint : `/${endpoint}`;
    return `${this.API_BASE_URL}${cleanPath}`;
  }
};
