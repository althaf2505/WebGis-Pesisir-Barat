/**
 * SIG MANGROVE PASIR SAKTI - LEAFLET MAP ENGINE
 * Manajemen multi-basemap, layer statis P1-P6, layer dinamis PostGIS (CRUD & Query Spasial),
 * audit koordinat KTH indikatif, filter desa/prioritas, dan mode klik koordinat.
 */

const MapEngine = {
  map: null,
  miniMap: null,
  layers: {},
  geojsonData: {},
  activeFilterVillage: 'all',
  activeFilterPriority: 'all',
  initialBounds: [[-5.610, 105.735], [-5.475, 105.840]],
  mangroveBounds: [[-5.590, 105.795], [-5.495, 105.830]],
  pickCallback: null,
  tempPickMarker: null,

  setLoading(isLoading, text = 'Memuat layer geospasial...') {
    const pill = document.getElementById('map-loading-pill');
    if (!pill) return;
    const textEl = pill.querySelector('span');
    if (textEl) textEl.innerText = text;
    pill.classList.toggle('active', isLoading);
  },

  initMainMap() {
    if (this.map) return;

    this.map = L.map('main-map', {
      center: [-5.545, 105.795],
      zoom: 12,
      zoomControl: false,
      maxZoom: 18,
      minZoom: 10
    });

    L.control.zoom({ position: 'topright' }).addTo(this.map);
    L.control.scale({ imperial: false, position: 'bottomleft' }).addTo(this.map);

    // Custom panes agar urutan tumpukan layer selalu rapi
    this.map.createPane('paneBaseAdmin');
    this.map.getPane('paneBaseAdmin').style.zIndex = 310;
    this.map.createPane('paneLandCover');
    this.map.getPane('paneLandCover').style.zIndex = 320;
    this.map.createPane('paneChoropleth');
    this.map.getPane('paneChoropleth').style.zIndex = 330;
    this.map.createPane('paneMangrove');
    this.map.getPane('paneMangrove').style.zIndex = 340;
    this.map.createPane('paneAhpGrid');
    this.map.getPane('paneAhpGrid').style.zIndex = 350;
    this.map.createPane('paneSpatialQuery');
    this.map.getPane('paneSpatialQuery').style.zIndex = 355;
    this.map.createPane('paneVectorsLine');
    this.map.getPane('paneVectorsLine').style.zIndex = 360;
    this.map.createPane('paneProportional');
    this.map.getPane('paneProportional').style.zIndex = 370;
    this.map.createPane('paneDbPoints');
    this.map.getPane('paneDbPoints').style.zIndex = 410;

    // 1. Basemaps
    const lightGray = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}', {
      attribution: '&copy; Esri, HERE, Garmin, OpenStreetMap',
      maxZoom: 16
    }).addTo(this.map);

    const osm = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors',
      maxZoom: 19
    });

    const esriSat = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
      attribution: '&copy; Esri, Maxar, Earthstar Geographics',
      maxZoom: 18
    });

    this.basemaps = {
      'Esri Light Gray': lightGray,
      'OpenStreetMap': osm,
      'Esri World Imagery': esriSat
    };

    // 2. Setup Layer Groups (Statis P1-P6 + Dinamis PostGIS)
    this.layers = {
      batasAoi: L.layerGroup(),
      batasKec: L.layerGroup().addTo(this.map),
      batasDesa: L.layerGroup().addTo(this.map),
      tutupanLahan: L.layerGroup(),
      mangroveEsa: L.layerGroup().addTo(this.map),
      mangroveGmw: L.layerGroup(),
      kesehatanP2: L.layerGroup().addTo(this.map),
      p5Koroplet: L.layerGroup(),
      p6SimbolKritis: L.layerGroup(),
      transekEpr: L.layerGroup().addTo(this.map),
      prioritasAhp: L.layerGroup().addTo(this.map),
      sungaiMuara: L.layerGroup().addTo(this.map),
      jaringanJalan: L.layerGroup(),
      poskoKth: L.layerGroup().addTo(this.map),
      dbMonitoring: L.layerGroup().addTo(this.map),
      dbPenanaman: L.layerGroup().addTo(this.map),
      dbAbrasi: L.layerGroup().addTo(this.map),
      spatialQuery: L.layerGroup().addTo(this.map)
    };

    this.map.on('mousemove', (e) => {
      const coordEl = document.getElementById('map-coords');
      if (coordEl) {
        coordEl.innerText = `Lat: ${e.latlng.lat.toFixed(5)}, Lng: ${e.latlng.lng.toFixed(5)} | EPSG:4326`;
      }
    });

    // Handler klik peta untuk pemilihan koordinat CRUD atau pusat Buffer PostGIS
    this.map.on('click', (e) => {
      if (typeof this.pickCallback === 'function') {
        const lat = Number(e.latlng.lat.toFixed(6));
        const lng = Number(e.latlng.lng.toFixed(6));
        this.setTempPickMarker(lat, lng, 'Lokasi dipilih (belum disimpan)');
        const cb = this.pickCallback;
        cb(lat, lng);
      }
    });

    this.loadCoreGeoJSON();
  },

  enablePickMode(labelText, callback) {
    this.initMainMap();
    this.pickCallback = callback;
    const mapContainer = document.getElementById('main-map');
    if (mapContainer) mapContainer.style.cursor = 'crosshair';
    const banner = document.getElementById('map-pick-banner');
    if (banner) {
      banner.style.display = 'flex';
      const span = banner.querySelector('span');
      if (span) span.innerText = labelText;
    }
  },

  disablePickMode() {
    this.pickCallback = null;
    const mapContainer = document.getElementById('main-map');
    if (mapContainer) mapContainer.style.cursor = '';
    const banner = document.getElementById('map-pick-banner');
    if (banner) banner.style.display = 'none';
  },

  setTempPickMarker(lat, lng, title = 'Titik Terpilih') {
    if (!this.map) return;
    if (this.tempPickMarker) {
      this.map.removeLayer(this.tempPickMarker);
      this.tempPickMarker = null;
    }
    const pin = L.divIcon({
      className: 'custom-pick-pin',
      html: `<div style="background:#0ea5e9;border:2px solid #ffffff;width:20px;height:20px;border-radius:50%;box-shadow:0 0 0 4px rgba(14,165,233,0.35);"></div>`,
      iconSize: [20, 20],
      iconAnchor: [10, 10]
    });
    this.tempPickMarker = L.marker([lat, lng], { icon: pin })
      .bindPopup(`<b>${title}</b><br>Lat: ${lat.toFixed(6)}<br>Lng: ${lng.toFixed(6)}`)
      .addTo(this.map)
      .openPopup();
  },

  clearTempPickMarker() {
    if (this.map && this.tempPickMarker) {
      this.map.removeLayer(this.tempPickMarker);
      this.tempPickMarker = null;
    }
  },

  initMiniMap() {
    if (this.miniMap) return;
    const miniEl = document.getElementById('mini-map');
    if (!miniEl) return;

    this.miniMap = L.map('mini-map', {
      center: [-5.545, 105.795],
      zoom: 11,
      zoomControl: false,
      attributionControl: false,
      dragging: false,
      scrollWheelZoom: false
    });

    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}', {
      maxZoom: 16
    }).addTo(this.miniMap);

    fetch('data/batas_pasir_sakti.geojson')
      .then(res => res.json())
      .then(data => {
        const lyr = L.geoJSON(data, {
          style: { color: '#008b70', weight: 2, fillOpacity: 0.06 }
        }).addTo(this.miniMap);
        if (lyr.getBounds().isValid()) this.miniMap.fitBounds(lyr.getBounds(), { padding: [8, 8] });
      })
      .catch(err => console.error('Mini-map batas error:', err));

    fetch('data/kesehatan_mangrove_2026_09.geojson')
      .then(res => res.json())
      .then(data => {
        L.geoJSON(data, {
          style: (f) => ({
            color: f.properties.warna_hex || '#00cf75',
            fillColor: f.properties.warna_hex || '#00cf75',
            weight: 1,
            fillOpacity: 0.85
          })
        }).addTo(this.miniMap);
      })
      .catch(() => {});
  },

  async loadCoreGeoJSON() {
    this.setLoading(true, 'Memuat layer geospasial P1–P6...');
    try {
      const [
        resPs, resDesa, resEsa, resKesehatan, resTransek, resPrioritas, resSungai
      ] = await Promise.all([
        fetch('data/batas_pasir_sakti.geojson'),
        fetch('data/batas_desa_pasir_sakti.geojson'),
        fetch('data/mangrove_esa_2021.geojson'),
        fetch('data/kesehatan_mangrove_2026_09.geojson'),
        fetch('data/transek_garis_pantai_epr.geojson'),
        fetch('data/prioritas_rehabilitasi_kth.geojson'),
        fetch('data/osm_sungai.geojson')
      ]);

      const dataPs = await resPs.json();
      const psLayer = L.geoJSON(dataPs, {
        pane: 'paneBaseAdmin',
        style: { color: '#0a3d62', weight: 2.5, fillOpacity: 0, dashArray: '5, 4' }
      }).addTo(this.layers.batasKec);
      if (psLayer.getBounds().isValid()) {
        this.initialBounds = psLayer.getBounds();
        this.map.fitBounds(this.initialBounds, { padding: [15, 15] });
      }

      this.geojsonData.desa = await resDesa.json();
      this.renderDesaLayer();
      this.renderP5KoropletLayer();
      this.renderP6SimbolKritisLayer();

      const dataEsa = await resEsa.json();
      L.geoJSON(dataEsa, {
        pane: 'paneMangrove',
        style: { color: '#008b70', fillColor: '#00cf75', weight: 1, fillOpacity: 0.45 },
        onEachFeature: (f, l) => {
          l.bindPopup(`
            <div style="font-family: sans-serif; font-size: 12px;">
              <h4 style="margin: 0 0 5px 0; color: #008b70;">Masker Mangrove (ESA 2021)</h4>
              <p style="margin: 2px 0;"><b>Luas Poligon:</b> ${f.properties.luas_ha || '-'} ha</p>
              <p style="margin: 2px 0;"><b>Resolusi:</b> 10 Meter (Total Masker Raster: 111,68 ha)</p>
              <span class="badge-tag badge-success">Acuan Tutupan Tajuk</span>
            </div>
          `);
        }
      }).addTo(this.layers.mangroveEsa);

      this.geojsonData.kesehatan = await resKesehatan.json();
      this.renderKesehatanP2Layer();

      this.geojsonData.transek = await resTransek.json();
      this.renderTransekLayer();

      this.geojsonData.prioritas = await resPrioritas.json();
      this.renderPrioritasLayer();

      const dataSungai = await resSungai.json();
      L.geoJSON(dataSungai, {
        pane: 'paneVectorsLine',
        style: { color: '#0984e3', weight: 2 },
        onEachFeature: (f, l) => {
          if (f.properties.name) l.bindTooltip(f.properties.name, { sticky: true });
        }
      }).addTo(this.layers.sungaiMuara);

      this.renderPoskoKthLayer();
    } catch (err) {
      console.error('Error saat memuat layer GeoJSON inti WebGIS:', err);
    } finally {
      this.setLoading(false);
    }
  },

  async ensureOptionalLayerLoaded(layerKey) {
    if (layerKey === 'batasAoi' && !this.geojsonData.aoi) {
      this.setLoading(true, 'Memuat batas kecamatan sekitar (AOI)...');
      try {
        const res = await fetch('data/batas_kecamatan_aoi.geojson');
        this.geojsonData.aoi = await res.json();
        L.geoJSON(this.geojsonData.aoi, {
          pane: 'paneBaseAdmin',
          style: (f) => ({
            color: f.properties.is_fokus ? '#0a3d62' : '#94a3b8',
            weight: f.properties.is_fokus ? 2 : 1,
            dashArray: f.properties.is_fokus ? null : '3, 3',
            fillColor: f.properties.is_fokus ? 'transparent' : '#e2e8f0',
            fillOpacity: f.properties.is_fokus ? 0 : 0.25
          }),
          onEachFeature: (f, l) => {
            l.bindPopup(`<b>Kec. ${f.properties.adm3_name}</b><br>Kab. ${f.properties.adm2_name}<br>Luas: ${Number(f.properties.area_sqkm || 0).toFixed(2)} km²`);
          }
        }).addTo(this.layers.batasAoi);
      } finally {
        this.setLoading(false);
      }
    } else if (layerKey === 'mangroveGmw' && !this.geojsonData.gmw) {
      this.setLoading(true, 'Memuat pembanding GMW v3 2020...');
      try {
        const res = await fetch('data/mangrove_gmw_2020.geojson');
        this.geojsonData.gmw = await res.json();
        L.geoJSON(this.geojsonData.gmw, {
          pane: 'paneMangrove',
          style: { color: '#1e6091', fillColor: '#1e6091', weight: 1.4, fillOpacity: 0.4, dashArray: '3, 3' },
          onEachFeature: (f, l) => {
            l.bindPopup(`
              <div style="font-family: sans-serif; font-size: 12px;">
                <h4 style="margin: 0 0 5px 0; color: #1e6091;">Pembanding Mangrove (GMW v3)</h4>
                <p style="margin: 2px 0;"><b>Luas Poligon:</b> ${f.properties.luas_ha || '-'} ha</p>
                <p style="margin: 2px 0;"><b>Tahun:</b> 2020 (Resolusi 25m; Total 225,85 ha)</p>
                <span class="badge-tag badge-info">Termasuk Pematang Tambak</span>
              </div>
            `);
          }
        }).addTo(this.layers.mangroveGmw);
      } finally {
        this.setLoading(false);
      }
    } else if (layerKey === 'tutupanLahan' && !this.geojsonData.tutupan) {
      this.setLoading(true, 'Memuat Tutupan Lahan 9 Kelas (~11 MB)...');
      try {
        const res = await fetch('data/tutupan_lahan_pasir_sakti_fast.geojson');
        this.geojsonData.tutupan = await res.json();
        L.geoJSON(this.geojsonData.tutupan, {
          pane: 'paneLandCover',
          style: (f) => ({
            color: f.properties.warna_hex || '#888',
            fillColor: f.properties.warna_hex || '#888',
            weight: 0.4,
            fillOpacity: 0.65
          }),
          onEachFeature: (f, l) => {
            l.bindPopup(`
              <div style="font-family: sans-serif; font-size: 12px;">
                <h4 style="margin: 0 0 5px 0; color: #333;">${f.properties.nama_id || 'Tutupan Lahan'}</h4>
                <p style="margin: 2px 0;"><b>Kategori:</b> ${f.properties.kategori || '-'}</p>
                <p style="margin: 2px 0;"><b>Luas Total Kelas:</b> ${f.properties.luas_ha ? Number(f.properties.luas_ha).toLocaleString('id-ID') : '-'} ha</p>
                <p style="margin: 2px 0;"><b>Sumber:</b> ESA WorldCover 2021 (10m)</p>
              </div>
            `);
          }
        }).addTo(this.layers.tutupanLahan);
      } finally {
        this.setLoading(false);
      }
    } else if (layerKey === 'jaringanJalan' && !this.geojsonData.jalan) {
      this.setLoading(true, 'Memuat jaringan jalan OSM...');
      try {
        const res = await fetch('data/osm_jalan.geojson');
        this.geojsonData.jalan = await res.json();
        L.geoJSON(this.geojsonData.jalan, {
          pane: 'paneVectorsLine',
          style: { color: '#64748b', weight: 1.25 }
        }).addTo(this.layers.jaringanJalan);
      } finally {
        this.setLoading(false);
      }
    }
  },

  renderDesaLayer() {
    this.layers.batasDesa.clearLayers();
    if (!this.geojsonData.desa) return;

    L.geoJSON(this.geojsonData.desa, {
      pane: 'paneBaseAdmin',
      style: (f) => {
        const isSelected = this.activeFilterVillage === 'all' || f.properties.adm4_name === this.activeFilterVillage;
        return {
          color: isSelected ? '#008b70' : '#cbd5e1',
          weight: isSelected ? 1.8 : 0.9,
          fillOpacity: isSelected ? 0.06 : 0.01,
          fillColor: '#008b70'
        };
      },
      onEachFeature: (f, l) => {
        const p = f.properties;
        const pct = p.pct_mangrove_sehat !== null && p.pct_mangrove_sehat !== undefined ? `${p.pct_mangrove_sehat}%` : '0% (Non-pesisir)';
        l.bindPopup(`
          <div style="font-family: sans-serif; font-size: 12px; min-width: 195px;">
            <h4 style="margin: 0 0 4px 0; color: #0a3d62;">Desa ${p.adm4_name}</h4>
            <p style="margin: 2px 0;"><b>Luas Desa:</b> ${p.luas_ha ? p.luas_ha.toFixed(2) : '-'} ha</p>
            <p style="margin: 2px 0;"><b>Masker Mangrove:</b> ${p.luas_masker_mangrove_ha || 0} ha</p>
            <p style="margin: 2px 0;"><b>P5 (% Sehat):</b> ${pct}</p>
            <p style="margin: 2px 0;"><b>P6 (Luas Kritis):</b> ${p.luas_kritis_ha || 0} ha</p>
            <span class="badge-tag ${p.peringatan_dini === 'Ya' ? 'badge-danger' : 'badge-success'}">
              ${p.peringatan_dini === 'Ya' ? 'Peringatan Dini Aktif' : 'Non-Pesisir / Terpantau'}
            </span>
          </div>
        `);
      }
    }).addTo(this.layers.batasDesa);
  },

  renderKesehatanP2Layer() {
    this.layers.kesehatanP2.clearLayers();
    if (!this.geojsonData.kesehatan) return;

    const opEl = document.getElementById('slider-opacity');
    const op = opEl ? parseFloat(opEl.value) : 0.78;

    L.geoJSON(this.geojsonData.kesehatan, {
      pane: 'paneMangrove',
      filter: (f) => {
        if (this.activeFilterVillage === 'all') return true;
        return f.properties.adm4_name === this.activeFilterVillage;
      },
      style: (f) => ({
        color: f.properties.warna_hex || '#1a9850',
        fillColor: f.properties.warna_hex || '#1a9850',
        weight: 0.8,
        fillOpacity: Math.min(0.9, op + 0.1)
      }),
      onEachFeature: (f, l) => {
        const p = f.properties;
        const badgeCls = p.kelas_nama === 'Sehat' ? 'badge-success' : (p.kelas_nama === 'Waspada' ? 'badge-warning' : 'badge-danger');
        l.bindPopup(`
          <div style="font-family: sans-serif; font-size: 12px; min-width: 215px;">
            <h4 style="margin: 0 0 4px 0; color: #0a3d62;">P2: Kesehatan Tajuk (Sept 2026)</h4>
            <p style="margin: 2px 0;"><b>Desa:</b> ${p.adm4_name}</p>
            <p style="margin: 2px 0;"><b>Kelas:</b> <span class="badge-tag ${badgeCls}">${p.kelas_nama}</span></p>
            <p style="margin: 2px 0;"><b>Kriteria:</b> ${p.kriteria}</p>
            <p style="margin: 2px 0;"><b>Luas Poligon Segmen:</b> ${p.luas_ha} ha</p>
            <div style="margin-top: 6px; padding: 5px; background: #f8fafc; border-left: 3px solid #0284c7; font-size: 10.5px; color: #334155;">
              ${p.catatan}
            </div>
          </div>
        `);
      }
    }).addTo(this.layers.kesehatanP2);
  },

  renderP5KoropletLayer() {
    this.layers.p5Koroplet.clearLayers();
    if (!this.geojsonData.desa) return;

    const getP5Color = (pct, mangroveHa) => {
      if (!mangroveHa || mangroveHa <= 0 || pct === null || pct === undefined) return '#eeeeee';
      if (pct <= 23.16) return '#edf8e9';
      if (pct <= 42.59) return '#bae4b3';
      if (pct <= 61.48) return '#74c476';
      if (pct <= 87.60) return '#31a354';
      return '#006d2c';
    };

    L.geoJSON(this.geojsonData.desa, {
      pane: 'paneChoropleth',
      style: (f) => {
        const p = f.properties;
        const fill = getP5Color(p.pct_mangrove_sehat, p.luas_masker_mangrove_ha);
        const isSel = this.activeFilterVillage === 'all' || p.adm4_name === this.activeFilterVillage;
        return {
          color: '#334155',
          weight: isSel ? 1.4 : 0.7,
          fillColor: fill,
          fillOpacity: isSel ? 0.65 : 0.25
        };
      },
      onEachFeature: (f, l) => {
        const p = f.properties;
        const pct = p.pct_mangrove_sehat !== null && p.pct_mangrove_sehat !== undefined ? `${p.pct_mangrove_sehat}%` : 'Tidak Ada Mangrove (0 ha)';
        l.bindPopup(`
          <div style="font-family: sans-serif; font-size: 12px; min-width: 200px;">
            <h4 style="margin: 0 0 4px 0; color: #006d2c;">P5: Koroplet % Sehat — ${p.adm4_name}</h4>
            <p style="margin: 2px 0;"><b>% Mangrove Sehat:</b> <b>${pct}</b></p>
            <p style="margin: 2px 0;"><b>Luas Sehat:</b> ${p.luas_sehat_ha || 0} ha dari ${p.luas_masker_mangrove_ha || 0} ha</p>
            <p style="margin: 2px 0;"><b>Metode:</b> 5 Kelas Natural Breaks Beku (QGIS P5)</p>
          </div>
        `);
      }
    }).addTo(this.layers.p5Koroplet);
  },

  renderP6SimbolKritisLayer() {
    this.layers.p6SimbolKritis.clearLayers();
    if (!this.geojsonData.desa) return;

    this.geojsonData.desa.features.forEach(f => {
      const p = f.properties;
      const kritisHa = Number(p.luas_kritis_ha || 0);
      if (kritisHa <= 0 || !p.center_lat || !p.center_lon) return;
      if (this.activeFilterVillage !== 'all' && p.adm4_name !== this.activeFilterVillage) return;

      const radiusPx = Math.max(10, Math.round(Math.sqrt(kritisHa) * 5.2));
      const circle = L.circleMarker([p.center_lat, p.center_lon], {
        pane: 'paneProportional',
        radius: radiusPx,
        color: '#7f2704',
        weight: 2,
        fillColor: '#d95f0e',
        fillOpacity: 0.72
      });

      circle.bindTooltip(`P6 Kritis — ${p.adm4_name}: ${kritisHa.toFixed(2)} ha`, { permanent: false, direction: 'top' });
      circle.bindPopup(`
        <div style="font-family: sans-serif; font-size: 12px; min-width: 200px;">
          <h4 style="margin: 0 0 4px 0; color: #d95f0e;">P6: Luas Mangrove Kritis — ${p.adm4_name}</h4>
          <p style="margin: 2px 0;"><b>Luas Kritis (Sept 2026):</b> <b>${kritisHa.toFixed(2)} ha</b></p>
          <p style="margin: 2px 0;"><b>Total Mangrove Desa:</b> ${p.luas_masker_mangrove_ha} ha</p>
          <p style="margin: 2px 0;"><b>Proporsi Kritis:</b> ${((kritisHa / p.luas_masker_mangrove_ha) * 100).toFixed(1)}%</p>
          <p style="margin: 4px 0 0 0; font-size: 10.5px; color: #64748b;">
            *Proksi kerapatan tajuk jarang / genangan pasang surut (belum divalidasi lapangan).
          </p>
        </div>
      `);
      circle.addTo(this.layers.p6SimbolKritis);
    });
  },

  renderTransekLayer() {
    this.layers.transekEpr.clearLayers();
    if (!this.geojsonData.transek) return;

    L.geoJSON(this.geojsonData.transek, {
      pane: 'paneVectorsLine',
      filter: (f) => {
        if (this.activeFilterVillage === 'all') return true;
        if (this.activeFilterVillage === 'Purworejo') {
          return f.properties.desa === 'Purworejo' || f.properties.desa === 'Luar Pasir Sakti';
        }
        return f.properties.desa === this.activeFilterVillage;
      },
      style: (f) => ({
        color: f.properties.warna_hex || '#7f8c8d',
        weight: 3.5,
        opacity: 0.95
      }),
      onEachFeature: (f, l) => {
        const p = f.properties;
        const isUnverifiedMid = p.desa === 'Luar Pasir Sakti';
        const statusHtml = isUnverifiedMid
          ? `<div style="margin-top: 6px; padding: 5px; background: #fff3cd; border: 1px solid #ffeeba; border-radius: 4px; font-size: 10.5px; color: #856404;">
               <i class="fa-solid fa-triangle-exclamation"></i> <b>BELUM TERVERIFIKASI LAPANGAN (Indikatif):</b> Segmen tengah (58 transek); batas darat COD-AB berjarak 300–600 m dari garis pantai OSM. Menunggu delineasi multitemporal terkoreksi pasut.
             </div>`
          : `<span class="badge-tag ${p.epr_m_thn < -1.5 ? 'badge-danger' : (p.epr_m_thn > 1.5 ? 'badge-info' : 'badge-warning')}">${p.kelas_dinamika}</span>`;

        l.bindPopup(`
          <div style="font-family: sans-serif; font-size: 12px; min-width: 215px;">
            <h4 style="margin: 0 0 4px 0; color: #0a3d62;">P3: Transek DSAS #${p.id_transek}</h4>
            <p style="margin: 2px 0;"><b>Segmen / Atribut Desa:</b> ${isUnverifiedMid ? 'Segmen Tengah (Luar Pasir Sakti)' : p.desa}</p>
            <p style="margin: 2px 0;"><b>Laju Perubahan (EPR):</b> <span style="color: ${p.epr_m_thn < 0 ? '#e74c3c' : '#2980b9'}; font-weight: bold;">${p.epr_m_thn > 0 ? '+' : ''}${p.epr_m_thn} m/thn</span></p>
            <p style="margin: 2px 0;"><b>Pergeseran Total (NSM):</b> ${p.nsm_m > 0 ? '+' : ''}${p.nsm_m} meter</p>
            <p style="margin: 2px 0;"><b>Klasifikasi:</b> <b>${p.kelas_dinamika}</b></p>
            ${statusHtml}
          </div>
        `);
      }
    }).addTo(this.layers.transekEpr);
  },

  renderPrioritasLayer() {
    this.layers.prioritasAhp.clearLayers();
    if (!this.geojsonData.prioritas) return;

    const opEl = document.getElementById('slider-opacity');
    const op = opEl ? parseFloat(opEl.value) : 0.75;

    L.geoJSON(this.geojsonData.prioritas, {
      pane: 'paneAhpGrid',
      filter: (f) => {
        const villageMatch = (this.activeFilterVillage === 'all') || (f.properties.desa === this.activeFilterVillage);
        const priorityMatch = (this.activeFilterPriority === 'all') || (f.properties.kelas_prioritas === this.activeFilterPriority);
        return villageMatch && priorityMatch;
      },
      style: (f) => {
        const p = f.properties.kelas_prioritas;
        let color = '#fef0d9';
        let stroke = '#bdbdbd';
        if (p === 'Tinggi') { color = '#d7301f'; stroke = '#7f0000'; }
        else if (p === 'Sedang') { color = '#fdcc8a'; stroke = '#e6550d'; }
        return {
          color: stroke,
          fillColor: color,
          weight: 0.6,
          fillOpacity: op
        };
      },
      onEachFeature: (f, l) => {
        const p = f.properties;
        l.bindPopup(`
          <div style="font-family: sans-serif; font-size: 12px; min-width: 220px;">
            <h4 style="margin: 0 0 4px 0; color: #0a3d62;">P4: Grid Prioritas AHP #${p.id_grid}</h4>
            <p style="margin: 2px 0;"><b>Desa:</b> ${p.desa}</p>
            <p style="margin: 2px 0;"><b>Skor Kesesuaian AHP:</b> <b>${p.skor_dss_ahp}</b> (CR = 0,0065)</p>
            <p style="margin: 2px 0;"><b>Kategori:</b> <span class="badge-tag ${p.kelas_prioritas === 'Tinggi' ? 'badge-danger' : (p.kelas_prioritas === 'Sedang' ? 'badge-warning' : 'badge-info')}">Prioritas ${p.kelas_prioritas}</span></p>
            <p style="margin: 4px 0 2px 0;"><b>Estimasi Bibit:</b> ${p.kebutuhan_bibit.toLocaleString('id-ID')} batang (Rhizophora sp.)</p>
            <hr style="margin: 6px 0; border: none; border-top: 1px dashed #ccc;">
            <div style="font-size: 10.5px; color: #475569; line-height: 1.4;">
              Subskor: K1(NDVI)=${p.skor_kesehatan ?? '-'} | K2(EPR)=${p.skor_abrasi_epr ?? '-'} | K3(Pantai)=${p.skor_jarak_pantai ?? '-'} | K4(Muara)=${p.skor_jarak_muara ?? '-'} | K5(DEM)=${p.skor_elevasi ?? '-'} | K6(Akses)=${p.skor_aksesibilitas ?? '-'}
            </div>
            <div style="margin-top: 5px; font-size: 10px; color: #64748b;">
              *Estimasi batas atas (4.444 btg/ha). Pada tambak aktif wajib menyesuaikan pola <i>silvofishery</i> pematang (20%-30%).
            </div>
          </div>
        `);
      }
    }).addTo(this.layers.prioritasAhp);
  },

  renderPoskoKthLayer() {
    this.layers.poskoKth.clearLayers();
    // 3 Posko KTH Indikatif Literatur — koordinat asli dipertahankan tanpa fabrikasi + hasil audit PiP
    const poskoData = [
      {
        nama: 'KTH Muara Jaya (Indikatif)',
        desa: 'Labuhan Ratu (Selatan)',
        lat: -5.5725,
        lng: 105.8115,
        fokus: 'Restorasi Delta Muara Sekampung & Silvofishery',
        pip_status: 'Sesuai poligon Desa Labuhan Ratu (jarak 0,0 m).',
        is_anomali: false,
        status: 'Lokasi indikatif berdasarkan literatur — menunggu verifikasi GPS lapangan.'
      },
      {
        nama: 'KTH Purworejo Asri (Indikatif)',
        desa: 'Purworejo (Tengah)',
        lat: -5.5840,
        lng: 105.8142,
        fokus: 'Penguatan Sabuk Hijau Pematang Tambak',
        pip_status: 'ANOMALI SPASIAL: Titik jatuh di luar poligon Purworejo/Pasir Sakti (Kec. Sragi; 3.358,5 m di selatan Purworejo). Koordinat asli dipertahankan hingga survei GPS.',
        is_anomali: true,
        status: 'Lokasi indikatif berdasarkan literatur — menunggu verifikasi GPS lapangan.'
      },
      {
        nama: 'KTH Pesisir Mulyo (Indikatif)',
        desa: 'Mulyo Sari (Utara)',
        lat: -5.6020,
        lng: 105.8170,
        fokus: 'Mitigasi Abrasi Kritis & Penanaman Rhizophora sp.',
        pip_status: 'ANOMALI SPASIAL: Titik jatuh di luar poligon Mulyo Sari/Pasir Sakti (Kec. Sragi; 8.756,8 m di selatan Mulyo Sari). Koordinat asli dipertahankan hingga survei GPS.',
        is_anomali: true,
        status: 'Lokasi indikatif berdasarkan literatur — menunggu verifikasi GPS lapangan.'
      }
    ];

    poskoData.forEach(p => {
      const icon = L.divIcon({
        className: 'custom-kth-pin',
        html: p.is_anomali
          ? `<div title="Anomali Koordinat Literatur — Belum Verifikasi GPS" style="background-color: #fde68a; border: 2.5px dashed #b45309; width: 24px; height: 24px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 11px; box-shadow: 0 2px 6px rgba(0,0,0,0.35);"><i class="fa-solid fa-triangle-exclamation" style="color: #b45309;"></i></div>`
          : `<div style="background-color: #f1c40f; border: 2px solid #2c3e50; width: 22px; height: 22px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 11px; box-shadow: 0 2px 6px rgba(0,0,0,0.3);"><i class="fa-solid fa-house-flag" style="color: #2c3e50;"></i></div>`,
        iconSize: [24, 24],
        iconAnchor: [12, 12]
      });

      L.marker([p.lat, p.lng], { icon })
        .bindPopup(`
          <div style="font-family: sans-serif; font-size: 12px; min-width: 235px;">
            <h4 style="margin: 0 0 4px 0; color: #d35400;">${p.nama}</h4>
            <p style="margin: 2px 0;"><b>Desa Diklaim:</b> ${p.desa}</p>
            <p style="margin: 2px 0;"><b>Koordinat:</b> <code>${p.lat}, ${p.lng}</code></p>
            <p style="margin: 2px 0;"><b>Fokus Kegiatan:</b> ${p.fokus}</p>
            <div style="margin-top: 6px; padding: 5px; background: #fff3cd; border: 1px solid #ffeeba; border-radius: 4px; font-size: 10.5px; color: #856404;">
              <i class="fa-solid fa-triangle-exclamation"></i> <b>STATUS DATA (indikatif_belum_verifikasi):</b> ${p.status}
            </div>
            <div style="margin-top: 5px; padding: 5px; background: ${p.is_anomali ? '#fee2e2' : '#f0fdf4'}; border-left: 3px solid ${p.is_anomali ? '#dc2626' : '#16a34a'}; font-size: 10.5px; color: ${p.is_anomali ? '#7f1d1d' : '#14532d'};">
              <b>Audit Point-in-Polygon:</b> ${p.pip_status}
            </div>
          </div>
        `)
        .addTo(this.layers.poskoKth);
    });
  },

  // Render marker dinamis dari PostgreSQL/PostGIS per kategori
  renderDbFeatureLayer(typeKey, featureCollection, onEditFn, onDeleteFn) {
    const layerMap = {
      monitoring: this.layers.dbMonitoring,
      penanaman: this.layers.dbPenanaman,
      abrasi: this.layers.dbAbrasi
    };
    const grp = layerMap[typeKey];
    if (!grp) return;
    grp.clearLayers();
    if (!featureCollection || !Array.isArray(featureCollection.features)) return;

    const styleCfg = {
      monitoring: { bg: '#0ea5e9', icon: 'fa-binoculars', label: 'Monitoring Mangrove' },
      penanaman: { bg: '#16a34a', icon: 'fa-seedling', label: 'Penanaman KTH' },
      abrasi: { bg: '#dc2626', icon: 'fa-water', label: 'Pengamatan Abrasi' }
    }[typeKey];

    featureCollection.features.forEach(f => {
      const p = f.properties || {};
      const coords = f.geometry?.coordinates;
      if (!coords || coords.length < 2) return;
      const [lng, lat] = coords;

      const markerIcon = L.divIcon({
        className: `db-pin-${typeKey}`,
        html: `<div style="background:${styleCfg.bg};border:2px solid #ffffff;width:24px;height:24px;border-radius:6px;display:flex;align-items:center;justify-content:center;color:#ffffff;font-size:11px;box-shadow:0 2px 6px rgba(0,0,0,0.35);"><i class="fa-solid ${styleCfg.icon}"></i></div>`,
        iconSize: [24, 24],
        iconAnchor: [12, 12]
      });

      const title = p.nama_lokasi || p.nama_kegiatan || `${styleCfg.label} #${p.id}`;
      const detailLine = typeKey === 'monitoring'
        ? `<p style="margin:2px 0;"><b>Kondisi:</b> ${p.kondisi_mangrove}${p.nilai_ndvi !== null && p.nilai_ndvi !== undefined ? ` (NDVI: ${p.nilai_ndvi})` : ''}</p><p style="margin:2px 0;"><b>Tanggal:</b> ${p.tanggal_monitoring}</p>`
        : (typeKey === 'penanaman'
          ? `<p style="margin:2px 0;"><b>Jenis &amp; Bibit:</b> ${p.jenis_mangrove} (${Number(p.jumlah_bibit || 0).toLocaleString('id-ID')} btg)</p><p style="margin:2px 0;"><b>Kondisi:</b> ${p.kondisi_penanaman} | ${p.tanggal_tanam}</p>`
          : `<p style="margin:2px 0;"><b>Perubahan:</b> ${p.jenis_perubahan} (${p.tingkat_perubahan})</p><p style="margin:2px 0;"><b>Tanggal:</b> ${p.tanggal_pengamatan}</p>`);

      const marker = L.marker([lat, lng], { pane: 'paneDbPoints', icon: markerIcon });
      const popupEl = document.createElement('div');
      popupEl.style.cssText = 'font-family: sans-serif; font-size: 12px; min-width: 220px;';
      popupEl.innerHTML = `
        <h4 style="margin:0 0 4px 0;color:${styleCfg.bg};">${title}</h4>
        <p style="margin:2px 0;"><b>Kategori DB:</b> ${styleCfg.label} (#${p.id})</p>
        <p style="margin:2px 0;"><b>Desa:</b> ${p.desa}</p>
        ${detailLine}
        <p style="margin:2px 0;"><b>Status:</b> <span class="badge-tag badge-info">${p.status_verifikasi}</span></p>
        <p style="margin:2px 0;color:#475569;">${p.catatan || ''}</p>
        <div style="display:flex;gap:6px;margin-top:8px;">
          <button type="button" class="popup-edit-btn" style="flex:1;padding:4px 8px;border:none;border-radius:4px;background:#0284c7;color:#fff;cursor:pointer;font-size:11px;font-weight:600;">Edit</button>
          <button type="button" class="popup-del-btn" style="flex:1;padding:4px 8px;border:none;border-radius:4px;background:#dc2626;color:#fff;cursor:pointer;font-size:11px;font-weight:600;">Hapus</button>
        </div>
      `;

      popupEl.querySelector('.popup-edit-btn').addEventListener('click', () => {
        if (onEditFn) onEditFn(typeKey, p);
      });
      popupEl.querySelector('.popup-del-btn').addEventListener('click', () => {
        if (onDeleteFn) onDeleteFn(typeKey, p);
      });

      marker.bindPopup(popupEl).addTo(grp);
    });
  },

  renderSpatialQueryHighlight({ bufferGeoJson = null, gridsGeoJson = null, polygonGeoJson = null, pointsGeoJson = null, centerLatLng = null } = {}) {
    this.initMainMap();
    const grp = this.layers.spatialQuery;
    grp.clearLayers();

    let combinedBounds = null;
    const expandBounds = (lyr) => {
      if (lyr && lyr.getBounds && lyr.getBounds().isValid()) {
        combinedBounds = combinedBounds ? combinedBounds.extend(lyr.getBounds()) : lyr.getBounds();
      }
    };

    if (polygonGeoJson) {
      const lyr = L.geoJSON(polygonGeoJson, {
        pane: 'paneSpatialQuery',
        style: { color: '#0284c7', weight: 2.5, fillColor: '#38bdf8', fillOpacity: 0.14 }
      }).addTo(grp);
      expandBounds(lyr);
    }

    if (bufferGeoJson) {
      const lyr = L.geoJSON(bufferGeoJson, {
        pane: 'paneSpatialQuery',
        style: { color: '#7c3aed', weight: 2.5, dashArray: '6, 4', fillColor: '#a855f7', fillOpacity: 0.14 }
      }).addTo(grp);
      expandBounds(lyr);
    }

    if (gridsGeoJson && gridsGeoJson.features && gridsGeoJson.features.length > 0) {
      const lyr = L.geoJSON(gridsGeoJson, {
        pane: 'paneSpatialQuery',
        style: (f) => ({
          color: '#0f172a',
          weight: 1.3,
          fillColor: f.properties.warna_hex || '#f59e0b',
          fillOpacity: 0.55
        }),
        onEachFeature: (f, l) => {
          const p = f.properties;
          l.bindTooltip(`Hasil Query Grid #${p.id_grid} (${p.kelas_prioritas}) | Irisan: ${p.luas_irisan_ha ?? '-'} ha`, { sticky: true });
        }
      }).addTo(grp);
      expandBounds(lyr);
    }

    if (pointsGeoJson && pointsGeoJson.features && pointsGeoJson.features.length > 0) {
      L.geoJSON(pointsGeoJson, {
        pane: 'paneDbPoints',
        pointToLayer: (f, latlng) => L.circleMarker(latlng, {
          radius: 8,
          color: '#ffffff',
          weight: 2,
          fillColor: '#9333ea',
          fillOpacity: 0.92
        }),
        onEachFeature: (f, l) => {
          const p = f.properties;
          l.bindPopup(`<b>Hasil Query Wilayah:</b><br>${p.judul}<br>Jenis: ${p.jenis_data}<br>Detail: ${p.detail_status}`);
        }
      }).addTo(grp);
    }

    if (centerLatLng) {
      L.circleMarker(centerLatLng, {
        pane: 'paneDbPoints',
        radius: 6,
        color: '#ffffff',
        weight: 2,
        fillColor: '#7c3aed',
        fillOpacity: 1
      }).bindTooltip('Titik Pusat Query Radius').addTo(grp);
    }

    if (combinedBounds && combinedBounds.isValid()) {
      this.map.flyToBounds(combinedBounds, { padding: [30, 30], maxZoom: 14 });
    }
  },

  clearSpatialQueryHighlight() {
    if (this.layers.spatialQuery) this.layers.spatialQuery.clearLayers();
  },

  async toggleLayer(layerKey, isVisible) {
    if (!this.layers[layerKey]) return;
    if (isVisible) {
      await this.ensureOptionalLayerLoaded(layerKey);
      this.map.addLayer(this.layers[layerKey]);
    } else {
      this.map.removeLayer(this.layers[layerKey]);
    }
  },

  switchBasemap(basemapName) {
    Object.values(this.basemaps).forEach(l => this.map.removeLayer(l));
    if (this.basemaps[basemapName]) {
      this.basemaps[basemapName].addTo(this.map);
    }
  },

  async applyMapPreset(presetName) {
    const presetConfig = {
      all: ['batasKec', 'batasDesa', 'mangroveEsa', 'kesehatanP2', 'transekEpr', 'prioritasAhp', 'sungaiMuara', 'poskoKth', 'dbMonitoring', 'dbPenanaman', 'dbAbrasi'],
      p2:  ['batasKec', 'batasDesa', 'kesehatanP2', 'sungaiMuara'],
      p3:  ['batasKec', 'batasDesa', 'transekEpr', 'sungaiMuara'],
      p4:  ['batasKec', 'batasDesa', 'prioritasAhp', 'poskoKth', 'sungaiMuara'],
      p5:  ['batasKec', 'p5Koroplet', 'sungaiMuara'],
      p6:  ['batasKec', 'batasDesa', 'p6SimbolKritis', 'sungaiMuara']
    };

    const activeList = presetConfig[presetName];
    if (!activeList) return;

    const checkboxes = document.querySelectorAll('.layer-checkbox[data-layer]');
    for (const cb of checkboxes) {
      const key = cb.getAttribute('data-layer');
      const shouldShow = activeList.includes(key);
      cb.checked = shouldShow;
      await this.toggleLayer(key, shouldShow);
    }

    if (presetName === 'p5' || presetName === 'p6') {
      this.resetView();
    } else if (presetName === 'p2' || presetName === 'p3' || presetName === 'p4') {
      this.zoomToMangrove();
    }
  },

  filterByVillage(villageName) {
    this.activeFilterVillage = villageName;
    this.renderDesaLayer();
    this.renderKesehatanP2Layer();
    this.renderP5KoropletLayer();
    this.renderP6SimbolKritisLayer();
    this.renderTransekLayer();
    this.renderPrioritasLayer();

    if (villageName === 'all') {
      this.resetView();
      return;
    }

    if (this.geojsonData.prioritas) {
      const matching = this.geojsonData.prioritas.features.filter(f => f.properties.desa === villageName);
      if (matching.length > 0) {
        const b = L.geoJSON({ type: 'FeatureCollection', features: matching }).getBounds();
        if (b.isValid()) {
          this.map.flyToBounds(b, { padding: [35, 35], maxZoom: 14 });
          return;
        }
      }
    }

    if (villageName === 'Mulyo Sari') this.map.flyTo([-5.510, 105.815], 13);
    else if (villageName === 'Purworejo') this.map.flyTo([-5.541, 105.814], 13);
    else if (villageName === 'Labuhan Ratu') this.map.flyTo([-5.578, 105.810], 13);
  },

  filterByPriority(priorityLevel) {
    this.activeFilterPriority = priorityLevel;
    this.renderPrioritasLayer();
  },

  resetFiltersAndView() {
    const vSel = document.getElementById('select-village-filter');
    const pSel = document.getElementById('select-priority-filter');
    if (vSel) vSel.value = 'all';
    if (pSel) pSel.value = 'all';
    this.activeFilterVillage = 'all';
    this.activeFilterPriority = 'all';
    this.clearSpatialQueryHighlight();
    this.renderDesaLayer();
    this.renderKesehatanP2Layer();
    this.renderP5KoropletLayer();
    this.renderP6SimbolKritisLayer();
    this.renderTransekLayer();
    this.renderPrioritasLayer();
    this.resetView();
  },

  resetView() {
    if (this.map && this.initialBounds) {
      this.map.flyToBounds(this.initialBounds, { padding: [15, 15] });
    }
  },

  zoomToMangrove() {
    if (this.map) {
      this.map.flyToBounds(this.mangroveBounds, { padding: [20, 20], maxZoom: 13 });
    }
  },

  setOpacity(val) {
    const opacity = parseFloat(val);
    [
      this.layers.prioritasAhp,
      this.layers.tutupanLahan,
      this.layers.mangroveEsa,
      this.layers.kesehatanP2,
      this.layers.p5Koroplet
    ].forEach(grp => {
      if (!grp) return;
      grp.eachLayer(l => {
        if (l.setStyle) l.setStyle({ fillOpacity: opacity });
      });
    });
  }
};
