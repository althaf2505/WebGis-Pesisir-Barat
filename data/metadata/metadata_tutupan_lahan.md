# METADATA DATASET TUTUPAN LAHAN (ESA WORLDCOVER 2021)
**Kecamatan Pasir Sakti, Kabupaten Lampung Timur, Provinsi Lampung**

## 1. Identitas Dataset
- **Nama Produk**: ESA WorldCover 10m 2021 v200
- **Penyedia**: European Space Agency (ESA) & Konsorsium VITO Remote Sensing
- **Tahun Basis Data**: 2021
- **Tile Sumber**: `ESA_WorldCover_10m_2021_v200_S06E105_Map.tif`
- **Sistem Koordinat (CRS)**: EPSG:32748 (WGS 84 / UTM Zone 48S)
- **Format File**: GeoPackage (`data/processed/tutupan_lahan/tutupan_lahan_pasir_sakti.gpkg`)
- **Tabel Statistik**: `data/processed/tutupan_lahan/statistik_tutupan_lahan.csv`
- **Lisensi**: Creative Commons Attribution 4.0 International (CC BY 4.0)
- **Luas Total Wilayah Delineasi**: 12,206.08 hektar

---

## 2. Definisi Kelas dan Neraca Luasan

| Kode Kelas | Nama Kelas (Indonesia) | Nama Kelas (ESA) | Luas (ha) | Persentase (%) | Definisi Metodologis ESA WorldCover |
|---|---|---|---|---|---|
| **40** | Lahan Pertanian / Tegalan | *Cropland* | 3,974.48 | 32.56% | Lahan yang dikelola aktif untuk tanaman pangan/pertanian. |
| **10** | Hutan Darat / Pepohonan | *Tree cover* | 2,731.70 | 22.38% | Pohon dan kanopi vegetasi berkayu dengan tinggi > 2 meter, penutupan kanopi > 10%. |
| **80** | Perairan & Tambak | *Permanent water bodies* | 2,249.37 | 18.43% | Danau, waduk, sungai besar, estuari, genangan air laut pesisir, serta petak tambak budidaya yang terisi air permanen (Catatan: ESA mengklasifikasikan badan air terbuka secara spektral tanpa membedakan tambak dan estuari). |
| **90** | Rawa / Lahan Basah | *Herbaceous wetland* | 1,668.75 | 13.67% | Lahan yang tergenang secara permanen atau musiman dengan dominasi vegetasi herba/rawa. |
| **30** | Padang Rumput | *Grassland* | 834.78 | 6.84% | Lahan didominasi tumbuhan herba alami/rumput. |
| **50** | Permukiman & Bangunan | *Built-up* | 616.34 | 5.05% | Struktur buatan manusia, bangunan permukiman, jalan, dan permukaan kedap air. |
| **95** | Hutan Mangrove | *Mangroves* | 111.82 | 0.92% | Pohon atau semak mangrove di zona pasang surut pesisir dan estuari air payau. |
| **60** | Lahan Terbuka | *Bare / sparse vegetation* | 18.19 | 0.15% | Lahan dengan tutupan vegetasi < 10%, termasuk gosong pasir dan tanah terbuka. |
| **20** | Semak Belukar | *Shrubland* | 0.64 | 0.01% | Vegetasi berkayu rendah dengan tinggi < 2 meter. |
| **TOTAL** | **Semua Kelas** | — | **12,206.08** | **100.00%** | Delineasi Batas Kecamatan Pasir Sakti |


---

## 3. Catatan Kritis dan Pembatasan Metodologis
1. **Kelas 80 (Permanent Water Bodies)**:
   - Di wilayah pesisir Pasir Sakti, kelas ini mencakup muara Sungai Way Sekampung, alur sungai pedalaman, estuari pesisir, dan petak tambak udang/ikan intensif yang digenangi air secara permanen.
   - **PENTING**: Kelas 80 *tidak otomatis* berarti tambak. Secara metodologis, sensor satelit optik dan radar 10m mendeteksi pantulan air tenang (*water absorption*). Untuk memisahkan tambak dari badan air alami diperlukan layer batas kadaster tambak atau digitasi pematang tambak resolusi sangat tinggi.
2. **Kelas 95 (Mangroves)**:
   - Terdeteksi seluas **111,82 hektar** (0,92% luas kecamatan), berpusat di pesisir Desa Labuhan Ratu (53,90 ha), Desa Purworejo (30,67 ha), dan Desa Mulyo Sari (27,26 ha).
   - ESA mengklasifikasikan mangrove dengan ambang kanopi pohon padat. Vegetasi transisi pematang tambak yang jarang diklasifikasikan sebagai semak (*shrubland*) atau herba rawa (*herbaceous wetland*).
3. **Pemberitahuan Geometri**:
   - Geometri vektor dipotong menggunakan poligon resmi batas Kecamatan Pasir Sakti (BPS/BIG via HDX COD-AB) dengan topologi bersih tanpa celah.
