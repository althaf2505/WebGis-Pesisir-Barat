/**
 * SIG MANGROVE PASIR SAKTI - INTERACTIVE DSS AHP SIMULATOR
 * Simulasi responsif pembobotan kriteria AHP Saaty (MCE) pada 964 grid analisis 1 ha.
 * Tersinkronisasi dengan hasil Audit Tahap 4 (269 ha Tinggi / 676 ha Sedang / 19 ha Rendah; 2.697.508 bibit).
 */

const AhpSimulator = {
  map: null,
  gridLayer: null,
  gridData: null,
  isBound: false,
  isLoading: false,

  // Skenario Dasar Matriks Saaty (CR = 0.0065 <= 0.10) -> menghasilkan tepat 269 / 676 / 19 ha
  presets: {
    baseline: { label: 'Baseline Saaty (CR 0.0065)', pct: { k1: 28.78, k2: 28.78, k3: 17.04, k4: 9.78, k5: 9.78, k6: 5.85 } },
    abrasi:   { label: 'Fokus Proteksi Abrasi',     pct: { k1: 15.0,  k2: 40.0,  k3: 25.0,  k4: 10.0, k5: 5.0,  k6: 5.0 } },
    restorasi:{ label: 'Fokus Restorasi Kritis',    pct: { k1: 45.0,  k2: 20.0,  k3: 15.0,  k4: 10.0, k5: 5.0,  k6: 5.0 } },
    akses:    { label: 'Fokus Aksesibilitas KTH',   pct: { k1: 25.0,  k2: 20.0,  k3: 15.0,  k4: 10.0, k5: 5.0,  k6: 25.0 } }
  },

  weights: {
    k1: 0.287771, // Kondisi Kesehatan Tajuk NDVI (28.78%)
    k2: 0.287771, // Ancaman Laju Abrasi EPR (28.78%)
    k3: 0.170383, // Kedekatan Garis Pantai Terabrasi (17.04%)
    k4: 0.097790, // Kedekatan Alur Muara Way Sekampung (9.78%)
    k5: 0.097790, // Zonasi Elevasi Pasang Surut DEM (9.78%)
    k6: 0.058494  // Aksesibilitas Jaringan Jalan & KTH (5.85%)
  },

  init() {
    this.initSimulatorMap();
    if (!this.isBound) {
      this.bindControls();
      this.syncInputsFromPct(this.presets.baseline.pct);
      this.isBound = true;
    }
    if (!this.gridData && !this.isLoading) {
      this.loadGridData();
    } else if (this.gridData) {
      this.runSimulation();
    }
  },

  initSimulatorMap() {
    if (this.map) return;
    const simEl = document.getElementById('simulator-map');
    if (!simEl) return;

    this.map = L.map('simulator-map', {
      center: [-5.545, 105.812],
      zoom: 12,
      zoomControl: true
    });

    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/{z}/{y}/{x}', {
      attribution: '&copy; Esri, OpenStreetMap',
      maxZoom: 16
    }).addTo(this.map);

    L.control.scale({ imperial: false, position: 'bottomleft' }).addTo(this.map);
    this.gridLayer = L.layerGroup().addTo(this.map);
  },

  async loadGridData() {
    this.isLoading = true;
    try {
      const res = await fetch('data/prioritas_rehabilitasi_kth.geojson');
      this.gridData = await res.json();
      this.runSimulation();
      if (this.gridLayer.getLayers().length > 0 && this.map) {
        const bounds = L.geoJSON(this.gridData).getBounds();
        if (bounds.isValid()) this.map.fitBounds(bounds, { padding: [16, 16] });
      }
    } catch (err) {
      console.error('Gagal memuat data grid AHP simulator:', err);
    } finally {
      this.isLoading = false;
    }
  },

  bindControls() {
    const keys = ['k1', 'k2', 'k3', 'k4', 'k5', 'k6'];
    keys.forEach(k => {
      const el = document.getElementById(`slider-${k}`);
      if (el) {
        el.addEventListener('input', (e) => {
          this.onSliderChange(k, parseFloat(e.target.value));
        });
      }
    });

    const btnReset = document.getElementById('btn-reset-ahp');
    if (btnReset) {
      btnReset.addEventListener('click', () => this.applyPreset('baseline'));
    }

    const presetBtns = document.querySelectorAll('.scenario-chip[data-preset]');
    presetBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        const presetKey = btn.getAttribute('data-preset');
        this.applyPreset(presetKey);
      });
    });
  },

  syncInputsFromPct(pctMap) {
    let total = 0;
    Object.keys(pctMap).forEach(k => { total += pctMap[k]; });
    Object.keys(pctMap).forEach(k => {
      const pct = pctMap[k];
      this.weights[k] = total > 0 ? pct / total : 0;
      const el = document.getElementById(`slider-${k}`);
      if (el) el.value = pct;
      const valEl = document.getElementById(`val-${k}`);
      if (valEl) valEl.innerText = `${pct.toFixed(pct % 1 === 0 ? 0 : 2)}%`;
    });
  },

  applyPreset(presetKey) {
    const preset = this.presets[presetKey];
    if (!preset) return;
    this.syncInputsFromPct(preset.pct);

    document.querySelectorAll('.scenario-chip[data-preset]').forEach(btn => {
      btn.classList.toggle('active', btn.getAttribute('data-preset') === presetKey);
    });

    this.runSimulation();
  },

  onSliderChange(changedKey, newVal) {
    // Nonaktifkan highlight preset saat slider diubah manual
    document.querySelectorAll('.scenario-chip[data-preset]').forEach(btn => btn.classList.remove('active'));

    const keys = ['k1', 'k2', 'k3', 'k4', 'k5', 'k6'];
    const clampedNew = Math.max(0, Math.min(100, newVal));

    let sumOthers = 0;
    keys.forEach(k => {
      if (k !== changedKey) {
        sumOthers += (this.weights[k] || 0) * 100.0;
      }
    });

    const targetRemainder = Math.max(0, 100.0 - clampedNew);
    const updatedPct = {};
    updatedPct[changedKey] = clampedNew;

    if (sumOthers > 0.0001) {
      keys.forEach(k => {
        if (k !== changedKey) {
          const prevPct = (this.weights[k] || 0) * 100.0;
          updatedPct[k] = (prevPct / sumOthers) * targetRemainder;
        }
      });
    } else {
      const equalShare = targetRemainder / (keys.length - 1);
      keys.forEach(k => {
        if (k !== changedKey) updatedPct[k] = equalShare;
      });
    }

    // Sinkronkan slider DOM & badge agar selalu tepat total 100%
    keys.forEach(k => {
      const valPct = updatedPct[k];
      this.weights[k] = valPct / 100.0;
      const el = document.getElementById(`slider-${k}`);
      if (el && k !== changedKey) el.value = valPct.toFixed(1);
      const valEl = document.getElementById(`val-${k}`);
      if (valEl) valEl.innerText = `${valPct.toFixed(1)}%`;
    });

    this.runSimulation();
  },

  resetWeights() {
    this.applyPreset('baseline');
  },

  runSimulation() {
    if (!this.gridData || !this.map) return;

    const w = this.weights;
    let nTinggi = 0, nSedang = 0, nRendah = 0;
    let bibitTotal = 0;
    const perDesaTinggi = { 'Mulyo Sari': 0, 'Purworejo': 0, 'Labuhan Ratu': 0 };

    this.gridLayer.clearLayers();

    L.geoJSON(this.gridData, {
      style: (f) => {
        const p = f.properties;
        const score = (
          (p.skor_kesehatan ?? 0.5) * w.k1 +
          (p.skor_abrasi_epr ?? 0.5) * w.k2 +
          (p.skor_jarak_pantai ?? 0.5) * w.k3 +
          (p.skor_jarak_muara ?? 0.5) * w.k4 +
          (p.skor_elevasi ?? 0.5) * w.k5 +
          (p.skor_aksesibilitas ?? 0.5) * w.k6
        );

        let color = '#fef0d9';
        let stroke = '#bdbdbd';

        if (score >= 0.65) {
          color = '#d7301f';
          stroke = '#7f0000';
          nTinggi++;
          bibitTotal += 4444;
          if (perDesaTinggi[p.desa] !== undefined) perDesaTinggi[p.desa]++;
        } else if (score >= 0.40) {
          color = '#fdcc8a';
          stroke = '#e6550d';
          nSedang++;
          bibitTotal += 2222;
        } else {
          nRendah++;
        }

        return {
          color: stroke,
          fillColor: color,
          weight: 0.5,
          fillOpacity: 0.78
        };
      },
      onEachFeature: (f, l) => {
        const p = f.properties;
        const score = (
          (p.skor_kesehatan ?? 0.5) * w.k1 +
          (p.skor_abrasi_epr ?? 0.5) * w.k2 +
          (p.skor_jarak_pantai ?? 0.5) * w.k3 +
          (p.skor_jarak_muara ?? 0.5) * w.k4 +
          (p.skor_elevasi ?? 0.5) * w.k5 +
          (p.skor_aksesibilitas ?? 0.5) * w.k6
        );
        const kelas = score >= 0.65 ? 'Tinggi' : (score >= 0.40 ? 'Sedang' : 'Rendah');
        const bibit = score >= 0.65 ? 4444 : (score >= 0.40 ? 2222 : 0);

        l.bindTooltip(`Desa: ${p.desa} | Grid #${p.id_grid} | Skor: ${score.toFixed(4)} (${kelas})`, { sticky: true });
        l.bindPopup(`
          <div style="font-family: sans-serif; font-size: 12px; min-width: 210px;">
            <h4 style="margin: 0 0 4px 0; color: #0a3d62;">Simulasi Grid #${p.id_grid}</h4>
            <p style="margin: 2px 0;"><b>Desa:</b> ${p.desa}</p>
            <p style="margin: 2px 0;"><b>Skor Simulasi:</b> <b>${score.toFixed(4)}</b> (Baseline: ${p.skor_dss_ahp})</p>
            <p style="margin: 2px 0;"><b>Kelas:</b> <b>Prioritas ${kelas}</b></p>
            <p style="margin: 2px 0;"><b>Estimasi Bibit:</b> ${bibit.toLocaleString('id-ID')} btg/ha</p>
            <p style="margin: 4px 0 0 0; font-size: 10.5px; color: #64748b;">
              *Estimasi batas atas; tambak aktif menerapkan pola silvofishery pematang (20%-30%).
            </p>
          </div>
        `);
      }
    }).addTo(this.gridLayer);

    this.updateSummaryUI(nTinggi, nSedang, nRendah, bibitTotal, perDesaTinggi);
  },

  updateSummaryUI(nTinggi, nSedang, nRendah, bibitTotal, perDesaTinggi) {
    const elTinggi = document.getElementById('sim-luas-tinggi');
    const elSedang = document.getElementById('sim-luas-sedang');
    const elRendah = document.getElementById('sim-luas-rendah');
    const elBibit = document.getElementById('sim-total-bibit');
    const elDesa = document.getElementById('sim-desa-breakdown');

    if (elTinggi) elTinggi.innerText = `${nTinggi} ha`;
    if (elSedang) elSedang.innerText = `${nSedang} ha`;
    if (elRendah) elRendah.innerText = `${nRendah} ha`;
    if (elBibit) elBibit.innerText = `${bibitTotal.toLocaleString('id-ID')} bibit`;
    if (elDesa && perDesaTinggi) {
      elDesa.innerText = `Sebaran Tinggi — Mulyo Sari: ${perDesaTinggi['Mulyo Sari']} ha | Labuhan Ratu: ${perDesaTinggi['Labuhan Ratu']} ha | Purworejo: ${perDesaTinggi['Purworejo']} ha`;
    }
  }
};
