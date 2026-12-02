/**
 * SIG MANGROVE PASIR SAKTI - MAIN APP CONTROLLER
 * Koordinasi navigasi tab, pemuatan statistik dashboard Tahap 4, modal pratinjau, dan kontrol WebGIS.
 */

document.addEventListener('DOMContentLoaded', async () => {
  console.log('Inisialisasi SIG Mangrove Pasir Sakti WebGIS (SI-PPEM Sinkronisasi Tahap 4)...');

  setupTabs();
  setupGalleryModal();

  try {
    const res = await fetch('data/statistik_dashboard.json');
    const stats = await res.json();
    populateDashboardKPI(stats);
    populateMetadataTable();
    ChartsEngine.initAll(stats);
  } catch (err) {
    console.error('Error saat memuat statistik dashboard:', err);
  }

  MapEngine.initMiniMap();
  setupMapControls();
  if (typeof CrudPanel !== 'undefined') CrudPanel.init();
  if (typeof SpatialQueryPanel !== 'undefined') SpatialQueryPanel.init();
});

function setupTabs() {
  const navLinks = document.querySelectorAll('.nav-link[data-tab]');
  navLinks.forEach(link => {
    link.addEventListener('click', (e) => {
      e.preventDefault();
      const tabId = link.getAttribute('data-tab');

      navLinks.forEach(l => l.classList.remove('active'));
      link.classList.add('active');

      document.querySelectorAll('.tab-pane').forEach(pane => pane.classList.remove('active'));
      const activePane = document.getElementById(tabId);
      if (activePane) activePane.classList.add('active');

      if (tabId === 'tab-map') {
        setTimeout(() => {
          MapEngine.initMainMap();
          if (MapEngine.map) MapEngine.map.invalidateSize();
          if (typeof CrudPanel !== 'undefined' && CrudPanel.dbConnected) {
            CrudPanel.loadAllTypes();
          }
        }, 120);
      }

      if (tabId === 'tab-analysis') {
        const subAhp = document.getElementById('subtab-ahp');
        if (subAhp && subAhp.style.display !== 'none') {
          setTimeout(() => {
            AhpSimulator.init();
            if (AhpSimulator.map) AhpSimulator.map.invalidateSize();
          }, 120);
        }
      }
    });
  });

  const subtabBtns = document.querySelectorAll('.subtab-btn');
  subtabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      const targetSub = btn.getAttribute('data-subtab');
      subtabBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');

      document.querySelectorAll('.subtab-content').forEach(c => c.style.display = 'none');
      const activeContent = document.getElementById(targetSub);
      if (activeContent) activeContent.style.display = 'block';

      if (targetSub === 'subtab-ahp') {
        setTimeout(() => {
          AhpSimulator.init();
          if (AhpSimulator.map) AhpSimulator.map.invalidateSize();
        }, 120);
      }
    });
  });
}

function populateDashboardKPI(stats) {
  if (!stats || !stats.ringkasan_umum) return;
  const r = stats.ringkasan_umum;

  const elLuas = document.getElementById('kpi-luas-kecamatan');
  const elMangrove = document.getElementById('kpi-luas-mangrove');
  const elGarisPantai = document.getElementById('kpi-garis-pantai');
  const elKebutuhanBibit = document.getElementById('kpi-kebutuhan-bibit');

  if (elLuas) elLuas.innerText = '12.206';
  if (elMangrove) elMangrove.innerText = r.area_referensi_raster_ha ? r.area_referensi_raster_ha.toFixed(2) : '111.68';
  if (elGarisPantai) elGarisPantai.innerText = r.panjang_garis_pantai_km ? r.panjang_garis_pantai_km.toFixed(2) : '10.24';
  if (elKebutuhanBibit) elKebutuhanBibit.innerText = r.total_kebutuhan_bibit_tinggi ? r.total_kebutuhan_bibit_tinggi.toLocaleString('id-ID') : '1.195.436';

  if (stats.baseline_september_2026) {
    const b = stats.baseline_september_2026;
    const elProporsi = document.getElementById('baseline-proporsi-val');
    const elMedian = document.getElementById('baseline-median-val');
    const elPiksel = document.getElementById('baseline-piksel-val');
    if (elProporsi) elProporsi.innerText = `${b.proporsi_piksel_rentang_min1_1_pct}%`;
    if (elMedian) elMedian.innerText = b.median_ndvi_subset ? b.median_ndvi_subset.toFixed(4) : '0.8597';
    if (elPiksel) elPiksel.innerText = b.piksel_ndvi_rentang_min1_1 ? `${b.piksel_ndvi_rentang_min1_1.toLocaleString('id-ID')} piksel` : '9.950 piksel';

    if (b.kesehatan_qgis_p2) {
      const k = b.kesehatan_qgis_p2;
      const elSehat = document.getElementById('p2-sehat-val');
      const elWaspada = document.getElementById('p2-waspada-val');
      const elKritis = document.getElementById('p2-kritis-val');
      if (elSehat) elSehat.innerText = `${k.sehat_ha.toFixed(2)} ha (${k.sehat_pct.toFixed(1)}%)`;
      if (elWaspada) elWaspada.innerText = `${k.waspada_ha.toFixed(2)} ha (${k.waspada_pct.toFixed(1)}%)`;
      if (elKritis) elKritis.innerText = `${k.kritis_ha.toFixed(2)} ha (${k.kritis_pct.toFixed(1)}%)`;
    }
  }

  if (stats.prioritas_rehabilitasi && stats.prioritas_rehabilitasi.catatan_teknis_bibit) {
    const elNoteBibit = document.getElementById('ahp-catatan-silvofishery');
    if (elNoteBibit) elNoteBibit.innerText = stats.prioritas_rehabilitasi.catatan_teknis_bibit;
  }

  if (stats.dinamika_garis_pantai && stats.dinamika_garis_pantai.catatan_metodologi) {
    const elNoteDsas = document.getElementById('dsas-catatan-metodologi');
    if (elNoteDsas) elNoteDsas.innerText = stats.dinamika_garis_pantai.catatan_metodologi;
  }
}

function setupMapControls() {
  const layerCheckboxes = document.querySelectorAll('.layer-checkbox[data-layer]');
  layerCheckboxes.forEach(cb => {
    cb.addEventListener('change', async (e) => {
      const layerKey = e.target.getAttribute('data-layer');
      await MapEngine.toggleLayer(layerKey, e.target.checked);
    });
  });

  const basemapSelect = document.getElementById('select-basemap');
  if (basemapSelect) {
    basemapSelect.addEventListener('change', (e) => {
      MapEngine.switchBasemap(e.target.value);
    });
  }

  const villageSelect = document.getElementById('select-village-filter');
  if (villageSelect) {
    villageSelect.addEventListener('change', (e) => {
      MapEngine.filterByVillage(e.target.value);
    });
  }

  const prioritySelect = document.getElementById('select-priority-filter');
  if (prioritySelect) {
    prioritySelect.addEventListener('change', (e) => {
      MapEngine.filterByPriority(e.target.value);
    });
  }

  const opacitySlider = document.getElementById('slider-opacity');
  if (opacitySlider) {
    opacitySlider.addEventListener('input', (e) => {
      MapEngine.setOpacity(e.target.value);
      const valEl = document.getElementById('val-opacity');
      if (valEl) valEl.innerText = `${Math.round(e.target.value * 100)}%`;
    });
  }

  const btnResetView = document.getElementById('btn-reset-view');
  if (btnResetView) btnResetView.addEventListener('click', () => MapEngine.resetView());

  const btnZoomMangrove = document.getElementById('btn-zoom-mangrove');
  if (btnZoomMangrove) btnZoomMangrove.addEventListener('click', () => MapEngine.zoomToMangrove());

  const btnResetFilters = document.getElementById('btn-reset-filters');
  if (btnResetFilters) btnResetFilters.addEventListener('click', () => MapEngine.resetFiltersAndView());

  const btnToggleLegend = document.getElementById('btn-toggle-legend');
  if (btnToggleLegend) {
    btnToggleLegend.addEventListener('click', () => {
      const box = document.getElementById('map-legend-overlay');
      if (!box) return;
      box.classList.toggle('collapsed');
      const icon = btnToggleLegend.querySelector('i');
      if (icon) {
        icon.className = box.classList.contains('collapsed') ? 'fa-solid fa-chevron-up' : 'fa-solid fa-chevron-down';
      }
    });
  }

  const mapPresetBtns = document.querySelectorAll('.scenario-chip[data-map-preset]');
  mapPresetBtns.forEach(btn => {
    btn.addEventListener('click', async () => {
      mapPresetBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      await MapEngine.applyMapPreset(btn.getAttribute('data-map-preset'));
    });
  });
}

function setupGalleryModal() {
  const modal = document.getElementById('map-preview-modal');
  const modalImg = document.getElementById('modal-preview-img');
  const modalTitle = document.getElementById('modal-preview-title');
  const modalClose = document.getElementById('modal-preview-close');
  if (!modal || !modalImg) return;

  const closeModal = () => modal.classList.remove('open');

  document.querySelectorAll('.gallery-img-wrap img').forEach(img => {
    img.style.cursor = 'zoom-in';
    img.addEventListener('click', () => {
      modalImg.src = img.getAttribute('src');
      const titleEl = img.closest('.gallery-card')?.querySelector('.gallery-title');
      if (modalTitle) modalTitle.innerText = titleEl ? titleEl.innerText : img.alt;
      modal.classList.add('open');
    });
  });

  if (modalClose) modalClose.addEventListener('click', closeModal);
  modal.addEventListener('click', (e) => {
    if (e.target === modal) closeModal();
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && modal.classList.contains('open')) closeModal();
  });
}

function populateMetadataTable() {
  const catalog = [
    { no: 1, dataset: 'Batas Administrasi Kecamatan & Desa (P1)', sumber: 'Badan Informasi Geospasial (BIG) / Kemendagri 2024', format: 'GeoPackage / GeoJSON', res: 'Skala 1:25.000', lisensi: 'Open Data Pemerintah RI', status: 'Terverifikasi' },
    { no: 2, dataset: 'Jaringan Jalan & Alur Sungai Muara (P1)', sumber: 'OpenStreetMap (OSM) Contributors 2026', format: 'GeoPackage / GeoJSON', res: 'Vektor Topologi', lisensi: 'ODbL 1.0', status: 'Terverifikasi' },
    { no: 3, dataset: 'Tutupan Lahan ESA WorldCover 2021 (P_TL)', sumber: 'European Space Agency (ESA) v200', format: 'GeoTIFF / GeoJSON (9 Kelas)', res: '10 Meter', lisensi: 'CC-BY 4.0', status: 'Terverifikasi' },
    { no: 4, dataset: 'Pembanding Mangrove Global Mangrove Watch', sumber: 'GMW v3.0 (Bunting et al., 2022)', format: 'GeoPackage / GeoJSON', res: '25 Meter', lisensi: 'CC-BY 4.0', status: 'Terverifikasi' },
    { no: 5, dataset: 'Model Elevasi Digital (DEM) Pasang Surut', sumber: 'Copernicus GLO-30 Digital Elevation Model', format: 'GeoTIFF 32-bit Float', res: '30 Meter', lisensi: 'Copernicus Open Access', status: 'Terverifikasi' },
    { no: 6, dataset: 'Kesehatan Tajuk & Deret Waktu NDVI (P2, P5, P6)', sumber: 'Sentinel-2 L2A (Mar–Sep 2026) + Raster P2 Sept 2026', format: 'GeoTIFF & GeoJSON', res: '10 Meter (111,68 ha)', lisensi: 'Copernicus Open Access', status: 'Baseline Awal (Sept 2026)' },
    { no: 7, dataset: 'Dinamika Garis Pantai DSAS EPR/NSM (P3)', sumber: 'Transek 100m (Angelina et al., 2025)', format: 'GeoPackage / GeoJSON (102 Transek)', res: '100m Interval', lisensi: 'Hasil Analisis Ilmiah', status: '58 Transek Tengah Belum Terverifikasi' },
    { no: 8, dataset: 'Zonasi Prioritas Rehabilitasi KTH AHP (P4)', sumber: 'Spatial MCE Saaty 6 Kriteria (CR=0,0065)', format: 'GeoPackage / GeoJSON (964 Grid)', res: '1 Hektar (100x100m)', lisensi: 'Hasil Analisis Ilmiah', status: 'Sinkron Tahap 4 (269/676/19 ha)' },
    { no: 9, dataset: 'Data Primer Posko & Tanam KTH', sumber: 'Template Pengukuran Lapangan KTH', format: 'GeoPackage Template', res: 'Titik Lapangan', lisensi: 'Internal KTH Pasir Sakti', status: 'Status: Belum Survei (Indikatif)' }
  ];

  const tbody = document.getElementById('metadata-table-body');
  if (!tbody) return;

  tbody.innerHTML = catalog.map(c => {
    const isOk = c.status.includes('Terverifikasi') || c.status.includes('Sinkron') || c.status.includes('Baseline');
    const isWarn = c.status.includes('Belum');
    const badgeCls = isWarn ? 'badge-warning' : (isOk ? 'badge-success' : 'badge-info');
    return `
      <tr>
        <td style="font-weight: bold; text-align: center;">${c.no}</td>
        <td><b>${c.dataset}</b></td>
        <td>${c.sumber}</td>
        <td><code>${c.format}</code></td>
        <td>${c.res}</td>
        <td>${c.lisensi}</td>
        <td><span class="badge-tag ${badgeCls}">${c.status}</span></td>
      </tr>
    `;
  }).join('');
}
