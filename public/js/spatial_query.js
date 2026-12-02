/**
 * MODUL QUERY & ANALISIS SPASIAL INTERAKTIF (POSTGIS)
 * 1. Analisis Radius Lokasi (ST_DWithin + ST_Buffer pada EPSG:32748)
 * 2. Analisis Prioritas per Desa (ST_Intersects + ST_Area pada EPSG:32748)
 * 3. Cari Data dalam Wilayah / Point-in-Polygon (ST_Covers / ST_Within)
 */

const SpatialQueryPanel = {
  villageChart: null,

  init() {
    this.bindEvents();
  },

  bindEvents() {
    const btnPickRadius = document.getElementById('btn-sq-pick-radius');
    if (btnPickRadius) {
      btnPickRadius.addEventListener('click', () => {
        MapEngine.enablePickMode('Klik titik pusat di peta untuk Analisis Radius PostGIS', (lat, lng) => {
          document.getElementById('sq-lat').value = lat.toFixed(6);
          document.getElementById('sq-lon').value = lng.toFixed(6);
          MapEngine.disablePickMode();
          this.runBufferQuery();
        });
        document.getElementById('main-map')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      });
    }

    const btnRunBuffer = document.getElementById('btn-sq-run-buffer');
    if (btnRunBuffer) {
      btnRunBuffer.addEventListener('click', () => this.runBufferQuery());
    }

    const btnRunVillage = document.getElementById('btn-sq-run-village');
    if (btnRunVillage) {
      btnRunVillage.addEventListener('click', () => this.runVillageSummaryQuery());
    }

    const btnRunPip = document.getElementById('btn-sq-run-pip');
    if (btnRunPip) {
      btnRunPip.addEventListener('click', () => this.runPointInPolygonQuery());
    }

    const btnClear = document.getElementById('btn-sq-clear-map');
    if (btnClear) {
      btnClear.addEventListener('click', () => {
        MapEngine.clearSpatialQueryHighlight();
        MapEngine.clearTempPickMarker();
      });
    }
  },

  setLoading(isLoading) {
    const el = document.getElementById('sq-loading');
    if (el) el.style.display = isLoading ? 'inline-flex' : 'none';
  },

  showResultError(msg) {
    const out = document.getElementById('sq-output-area');
    if (out) {
      out.innerHTML = `<div class="callout-warning" style="margin-top:0;"><i class="fa-solid fa-triangle-exclamation"></i> <b>Gagal Menjalankan Query PostGIS:</b> ${msg}</div>`;
    }
  },

  // 1. Query Radius / Buffer PostGIS
  async runBufferQuery() {
    const lat = document.getElementById('sq-lat')?.value;
    const lng = document.getElementById('sq-lon')?.value;
    const radius_m = document.getElementById('sq-radius-m')?.value || 1000;

    if (!lat || !lng) {
      this.showResultError('Tentukan koordinat titik pusat terlebih dahulu (klik peta atau isi Lat/Lng).');
      return;
    }

    this.setLoading(true);
    try {
      const qs = new URLSearchParams({ lat, lng, radius_m });
      const res = await fetch(window.APP_CONFIG.apiUrl(`/api/spatial/buffer?${qs.toString()}`));
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Gagal menjalankan query buffer');

      MapEngine.renderSpatialQueryHighlight({
        bufferGeoJson: data.buffer_geojson,
        gridsGeoJson: data.grids_geojson,
        centerLatLng: [Number(lat), Number(lng)]
      });

      const r = data.ringkasan;
      const out = document.getElementById('sq-output-area');
      if (out) {
        out.innerHTML = `
          <div class="callout-info" style="margin-top:0;">
            <b>Operasi PostGIS:</b> <code>${data.query_type}</code> | Pusat: <code>${lat}, ${lng}</code> | Radius: <b>${r.luas_zona_buffer_ha} ha</b> (${radius_m} m)
          </div>
          <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap:0.65rem; margin-top:0.75rem;">
            <div class="kpi-card" style="padding:0.75rem;"><div class="kpi-label">Grid Tinggi</div><div class="kpi-value" style="font-size:1.3rem; color:#d7301f;">${r.grid_tinggi}</div></div>
            <div class="kpi-card" style="padding:0.75rem;"><div class="kpi-label">Grid Sedang</div><div class="kpi-value" style="font-size:1.3rem; color:#d95f0e;">${r.grid_sedang}</div></div>
            <div class="kpi-card" style="padding:0.75rem;"><div class="kpi-label">Grid Rendah</div><div class="kpi-value" style="font-size:1.3rem; color:#64748b;">${r.grid_rendah}</div></div>
            <div class="kpi-card" style="padding:0.75rem;"><div class="kpi-label">Luas Irisan Grid</div><div class="kpi-value" style="font-size:1.3rem;">${r.total_luas_irisan_grid_ha} <span class="kpi-unit">ha</span></div></div>
            <div class="kpi-card" style="padding:0.75rem;"><div class="kpi-label">Monitoring / Tanam / Abrasi</div><div class="kpi-value" style="font-size:1.2rem; color:#0284c7;">${r.total_monitoring} / ${r.total_penanaman} / ${r.total_abrasi}</div></div>
            <div class="kpi-card" style="padding:0.75rem;"><div class="kpi-label">Estimasi Bibit Zona</div><div class="kpi-value" style="font-size:1.15rem; color:#008b70;">${Number(r.total_estimasi_bibit).toLocaleString('id-ID')}</div></div>
          </div>
          <p style="font-size:0.75rem; color:var(--text-muted); margin-top:0.6rem;">
            Total grid ditemukan: <b>${r.total_grid} grid</b> (luas penuh ${r.total_luas_penuh_grid_ha} ha), transek DSAS dalam radius: <b>${r.total_transek} transek</b> (rata-rata EPR: ${r.rata_rata_epr_m_thn} m/thn), titik KTH indikatif: <b>${r.total_kth_indikatif}</b>.
          </p>
        `;
      }
      document.getElementById('main-map')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    } catch (err) {
      this.showResultError(err.message);
    } finally {
      this.setLoading(false);
    }
  },

  // 2. Analisis Prioritas Rehabilitasi per Desa (PostGIS ST_Intersects + ST_Area)
  async runVillageSummaryQuery() {
    const desa = document.getElementById('sq-desa-select')?.value || 'all';
    this.setLoading(true);
    try {
      const res = await fetch(window.APP_CONFIG.apiUrl(`/api/spatial/village-summary?desa=${encodeURIComponent(desa)}`));
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Gagal menjalankan analisis desa');

      const out = document.getElementById('sq-output-area');
      if (desa === 'all') {
        const rows = data.rows || [];
        if (out) {
          out.innerHTML = `
            <div class="callout-info" style="margin-top:0; margin-bottom:0.75rem;">
              <b>Operasi PostGIS:</b> <code>${data.query_type}</code><br>${data.catatan_metodologi}
            </div>
            <div class="table-responsive">
              <table class="custom-table">
                <thead>
                  <tr>
                    <th>Desa</th><th>Luas Desa (ha)</th><th>Grid Unik</th><th>Tinggi (Irisan ha)</th><th>Sedang (Irisan ha)</th><th>Rendah (Irisan ha)</th><th>Estimasi Bibit</th><th>Mnt / Tanam / Abrasi</th>
                  </tr>
                </thead>
                <tbody>
                  ${rows.map(r => `
                    <tr>
                      <td><b>${r.desa}</b></td>
                      <td>${r.luas_desa_ha}</td>
                      <td><b>${r.total_grid_unik}</b></td>
                      <td>${r.grid_tinggi} (${r.luas_irisan_tinggi_ha} ha)</td>
                      <td>${r.grid_sedang} (${r.luas_irisan_sedang_ha} ha)</td>
                      <td>${r.grid_rendah} (${r.luas_irisan_rendah_ha} ha)</td>
                      <td>${Number(r.estimasi_bibit).toLocaleString('id-ID')}</td>
                      <td>${r.jumlah_monitoring} / ${r.jumlah_penanaman} / ${r.jumlah_abrasi}</td>
                    </tr>
                  `).join('')}
                </tbody>
              </table>
            </div>
            <div style="height:220px; margin-top:0.85rem;"><canvas id="chart-spatial-desa"></canvas></div>
          `;
          this.renderVillageChart(rows.filter(r => r.total_grid_unik > 0));
        }
      } else {
        MapEngine.renderSpatialQueryHighlight({
          polygonGeoJson: data.desa_geojson,
          gridsGeoJson: data.grids_geojson
        });
        const r = data.ringkasan;
        if (out) {
          out.innerHTML = `
            <div class="callout-info" style="margin-top:0; margin-bottom:0.75rem;">
              <b>Operasi PostGIS:</b> <code>${data.query_type}</code> — <b>Desa ${data.desa}</b> (${data.luas_desa_ha} ha)<br>${data.catatan_metodologi}
            </div>
            <div class="table-responsive">
              <table class="custom-table">
                <thead>
                  <tr><th>Kategori Prioritas</th><th>Jumlah Grid (ST_Intersects)</th><th>Luas Irisan Poligon Desa (ha)</th><th>Luas Penuh Grid (ha)</th></tr>
                </thead>
                <tbody>
                  <tr><td><span class="badge-tag badge-danger">Tinggi</span></td><td><b>${r.grid_tinggi}</b></td><td>${r.luas_irisan_tinggi_ha} ha</td><td>${r.luas_penuh_tinggi_ha} ha</td></tr>
                  <tr><td><span class="badge-tag badge-warning">Sedang</span></td><td><b>${r.grid_sedang}</b></td><td>${r.luas_irisan_sedang_ha} ha</td><td>${r.luas_penuh_sedang_ha} ha</td></tr>
                  <tr><td><span class="badge-tag badge-info">Rendah</span></td><td><b>${r.grid_rendah}</b></td><td>${r.luas_irisan_rendah_ha} ha</td><td>${r.luas_penuh_rendah_ha} ha</td></tr>
                </tbody>
              </table>
            </div>
            <p style="font-size:0.8rem; margin-top:0.65rem;">
              <b>Estimasi Bibit (Batas Atas):</b> ${Number(r.estimasi_bibit).toLocaleString('id-ID')} batang |
              <b>Titik di Dalam Poligon (ST_Within):</b> Monitoring ${r.jumlah_monitoring}, Penanaman ${r.jumlah_penanaman} (${Number(r.total_bibit_tertanam).toLocaleString('id-ID')} bibit), Abrasi ${r.jumlah_abrasi}.
            </p>
            <div style="height:210px; margin-top:0.65rem;"><canvas id="chart-spatial-desa"></canvas></div>
          `;
          this.renderVillageChart([{
            desa: data.desa,
            grid_tinggi: r.grid_tinggi,
            grid_sedang: r.grid_sedang,
            grid_rendah: r.grid_rendah
          }]);
        }
        document.getElementById('main-map')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    } catch (err) {
      this.showResultError(err.message);
    } finally {
      this.setLoading(false);
    }
  },

  // 3. Query Point-in-Polygon (Cari Data dalam Wilayah Desa)
  async runPointInPolygonQuery() {
    const desa = document.getElementById('sq-desa-select')?.value || '';
    if (!desa || desa === 'all') {
      this.showResultError('Pilih salah satu nama desa spesifik untuk menjalankan query Point-in-Polygon (ST_Covers).');
      return;
    }

    this.setLoading(true);
    try {
      const res = await fetch(window.APP_CONFIG.apiUrl(`/api/spatial/point-in-polygon?desa=${encodeURIComponent(desa)}`));
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Gagal menjalankan query Point-in-Polygon');

      MapEngine.renderSpatialQueryHighlight({
        polygonGeoJson: data.desa_geojson,
        pointsGeoJson: data.points_geojson
      });

      const out = document.getElementById('sq-output-area');
      const items = data.items || [];
      if (out) {
        out.innerHTML = `
          <div class="callout-info" style="margin-top:0; margin-bottom:0.75rem;">
            <b>Operasi PostGIS:</b> <code>${data.query_type}</code> — Wilayah: <b>Desa ${data.desa}</b> | Total Titik Ditemukan: <b>${data.total_titik}</b>
            (Monitoring: ${data.counts.monitoring}, Penanaman: ${data.counts.penanaman}, Abrasi: ${data.counts.abrasi}, KTH Indikatif: ${data.counts.kth_indikatif})
          </div>
          ${items.length === 0 ? `
            <div class="callout-warning">
              Tidak ada titik monitoring, penanaman, abrasi, maupun titik KTH indikatif yang jatuh secara geometris di dalam poligon darat <b>Desa ${data.desa}</b>.
              ${(desa === 'Purworejo' || desa === 'Mulyo Sari') ? '<br><i>Catatan Audit Spasial: Koordinat literatur KTH Purworejo Asri (-5.5840, 105.8142) dan KTH Pesisir Mulyo (-5.6020, 105.8170) secara geometris jatuh di luar batas Pasir Sakti (Kec. Sragi).</i>' : ''}
            </div>
          ` : `
            <div class="table-responsive">
              <table class="custom-table">
                <thead>
                  <tr><th>Jenis</th><th>Judul / Nama Lokasi</th><th>Desa Input</th><th>Detail</th><th>Status Verifikasi</th><th>Koordinat</th></tr>
                </thead>
                <tbody>
                  ${items.map(it => `
                    <tr>
                      <td><span class="badge-tag badge-info">${it.jenis_data}</span></td>
                      <td><b>${it.judul}</b></td>
                      <td>${it.desa_input}</td>
                      <td>${it.detail_status}</td>
                      <td><span class="badge-tag badge-warning">${it.status_verifikasi}</span></td>
                      <td><code>${Number(it.latitude).toFixed(5)}, ${Number(it.longitude).toFixed(5)}</code></td>
                    </tr>
                  `).join('')}
                </tbody>
              </table>
            </div>
          `}
        `;
      }
      document.getElementById('main-map')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    } catch (err) {
      this.showResultError(err.message);
    } finally {
      this.setLoading(false);
    }
  },

  renderVillageChart(rows) {
    const ctx = document.getElementById('chart-spatial-desa');
    if (!ctx || typeof Chart === 'undefined') return;
    if (this.villageChart) this.villageChart.destroy();

    this.villageChart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: rows.map(r => r.desa),
        datasets: [
          { label: 'Prioritas Tinggi (ha)', data: rows.map(r => r.grid_tinggi), backgroundColor: '#d7301f' },
          { label: 'Prioritas Sedang (ha)', data: rows.map(r => r.grid_sedang), backgroundColor: '#fdcc8a' },
          { label: 'Prioritas Rendah (ha)', data: rows.map(r => r.grid_rendah), backgroundColor: '#94a3b8' }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: { y: { beginAtZero: true, title: { display: true, text: 'Jumlah Grid (1 ha/grid)' } } }
      }
    });
  }
};
