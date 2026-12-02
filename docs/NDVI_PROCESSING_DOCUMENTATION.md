# DOKUMENTASI METODOLOGI DAN PEMROSESAN NDVI BULANAN
## Standar Operasional Pemrosesan Deret Waktu Sentinel-2 L2A Pasir Sakti

**Versi:** 2.0 (Standarisasi Mandiri)  
**Tanggal:** 1 Desember 2026  
**Penulis:** Tim SIG Mangrove Pasir Sakti  

---

## 1. STRUKTUR DAN LOKASI DIREKTORI BERKAS

| Kategori Data | Jalur Direktori | Keterangan |
|---|---|---|
| **Raster Sumber Asli** | `data/processed/s2_ndvi_2026-*.tif` | Berkas asli hasil komposit STAC COG (Tetap dipertahankan, tidak diubah) |
| **Masker Valid Sumber** | `data/processed/s2_valid_mask_2026-*.tif` | Layer biner piksel bebas awan hasil evaluasi SCL per bulan |
| **Raster Terseragamkan** | `data/processed/ndvi_standardized/NDVI_2026_*.tif` | Berkas resmi hasil penyeragaman nama, terkompresi LZW, grid selaras |
| **Berkas Terkarantina** | `data/karantina/s2_ndvi_2026-10.tif` | Berkas Oktober 2026 rusak (di luar periode analisis proyek) |
| **Katalog Citra STAC** | `docs/katalog_citra.csv` | Catatan 56 scene satelit Sentinel-2 L2A asli per tanggal dan tile MGRS |
| **Dokumentasi Output** | Root Workspace & `docs/` | Berkas CSV dan Markdown inventarisasi dan validasi teknis |

---

## 2. FORMULA SPEKTRAL DAN PENANGANAN REFLEKTANSI

1. **Formula NDVI:**
   $$\text{NDVI} = \frac{\rho_{\text{NIR}} - \rho_{\text{Red}}}{\rho_{\text{NIR}} + \rho_{\text{Red}}}$$
   Keterangan band Sentinel-2:
   * $\rho_{\text{NIR}}$: Band 8 (panjang gelombang pusat 842 nm, resolusi 10 meter).
   * $\rho_{\text{Red}}$: Band 4 (panjang gelombang pusat 665 nm, resolusi 10 meter).
2. **Konversi Digital Number (DN) ke Reflektansi Permukaan (SR):**
   $$\rho = \text{DN} \times 0.0001$$
3. **Kondisi Validitas Spektral:**
   Piksel diproses hanya jika:
   * $\text{DN}_{\text{Red}} > 0$ dan $\text{DN}_{\text{NIR}} > 0$
   * $(\rho_{\text{NIR}} + \rho_{\text{Red}}) > 0.01$
   * Nilai NDVI dipotong (*clipped*) pada rentang matematis valid $[-1.0, 1.0]$.

---

## 3. PENANGANAN AWAN DAN SKEMA PENOLAKAN SCL

Citra Sentinel-2 L2A menyertakan layer *Scene Classification* (SCL) resolusi 20m yang di-resample ke 10m dengan *Nearest Neighbour*. Piksel dengan nilai SCL berikut dikeluarkan dari perhitungan (*masked as NoData*):

| Nilai SCL | Deskripsi SCL | Status Penanganan |
|:---:|---|:---:|
| **0** | No Data | Ditolak (NoData `-9999.0`) |
| **1** | Saturated or Defective | Ditolak (NoData `-9999.0`) |
| **3** | Cloud Shadows (Bayangan Awan) | Ditolak (NoData `-9999.0`) |
| **8** | Cloud Medium Probability | Ditolak (NoData `-9999.0`) |
| **9** | Cloud High Probability | Ditolak (NoData `-9999.0`) |
| **10** | Thin Cirrus | Ditolak (NoData `-9999.0`) |
| **11** | Snow or Ice | Ditolak (NoData `-9999.0`) |

---

## 4. METODOLOGI ANALISIS DERET WAKTU (TEMPORAL EVALUATION)

1. **Prinsip Piksel Acuan Konsisten:**
   Analisis kondisi tajuk mangrove dihitung menggunakan masker batas mangrove alami resmi ESA WorldCover 2021 v200 di wilayah Kecamatan Pasir Sakti seluas **111.68 hektar (11,168 piksel)**.
2. **Pembedaan Metode A vs Metode B:**
   * **Metode A (Seluruh Piksel Teramati):** Menyajikan luas teramati riil dan persentase kelas kondisi pada setiap bulan, dilengkapi persentase keterwakilan spasial (*coverage metric*).
   * **Metode B (Piksel Bersama / Common Mask):** Menyajikan perbandingan murni perubahan fisiologis vegetasi pada koordinat piksel yang sama persis tanpa distorsi akibat fluktuasi bentuk tutupan awan.
3. **Ambang Batas Kondisi Vegetasi (Okta Mulya Sari, 2023):**
   * **Sehat (Kerapatan Tinggi):** $\text{NDVI} \ge 0.55$
   * **Waspada (Kerapatan Sedang):** $0.35 \le \text{NDVI} < 0.55$
   * **Kritis (Kerapatan Rendah / Tertekan):** $\text{NDVI} < 0.35$

---

## 5. PENYIMPANAN DAN REPRODUSIBILITAS

Seluruh proses di atas dapat diuji dan direproduksi ulang secara mandiri melalui perintah:
```powershell
powershell -ExecutionPolicy Bypass -File scripts\run_pyqgis.ps1 scripts\standardize_and_audit_ndvi.py
```
