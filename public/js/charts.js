/**
 * SIG MANGROVE PASIR SAKTI - CHARTS ENGINE (Chart.js)
 * Visualisasi data ilmiah tutupan lahan, tren kesehatan NDVI, P5/P6 desa, dan dinamika pantai.
 */

const ChartsEngine = {
  charts: {},

  initAll(stats) {
    if (!stats) return;
    this.renderLandCoverDoughnut(stats.tutupan_lahan);
    this.renderNdviTrend(stats.tren_kesehatan_bulanan);
    this.renderCoastlineEpr(stats.dinamika_garis_pantai);
    this.renderMangroveComparison(stats.ringkasan_umum);
    this.renderDesaHealthBar(stats.desa_statistik);
  },

  // 1. Doughnut Chart Tutupan Lahan Pasir Sakti
  renderLandCoverDoughnut(data) {
    const ctx = document.getElementById('chart-tutupan-lahan');
    if (!ctx || !data) return;

    if (this.charts.tutupan) this.charts.tutupan.destroy();

    const labels = data.map(d => d.nama_id);
    const values = data.map(d => d.luas_ha);
    const colors = [
      '#006400', // Hutan Darat
      '#ffbb22', // Semak
      '#ffff4c', // Rumput
      '#f096ff', // Pertanian
      '#fa0000', // Permukiman
      '#b4b4b4', // Terbuka
      '#0064c8', // Air/Tambak
      '#0096a0', // Rawa
      '#00cf75'  // Mangrove
    ];

    this.charts.tutupan = new Chart(ctx, {
      type: 'doughnut',
      data: {
        labels: labels,
        datasets: [{
          data: values,
          backgroundColor: colors,
          borderWidth: 2,
          borderColor: '#ffffff'
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'right',
            labels: {
              boxWidth: 12,
              font: { family: 'Plus Jakarta Sans', size: 11 },
              padding: 10
            }
          },
          tooltip: {
            callbacks: {
              label: function(item) {
                const val = item.raw || 0;
                const total = item.dataset.data.reduce((a, b) => a + b, 0);
                const pct = ((val / total) * 100).toFixed(2);
                return ` ${item.label}: ${val.toLocaleString('id-ID')} ha (${pct}%)`;
              }
            }
          }
        },
        cutout: '62%'
      }
    });
  },

  // 2. Multi-line Chart Tren NDVI Bulanan Maret - September 2026
  renderNdviTrend(data) {
    const ctx = document.getElementById('chart-ndvi-bulanan');
    if (!ctx || !data) return;

    if (this.charts.ndvi) this.charts.ndvi.destroy();

    const bulanLabels = {
      '2026-03': 'Maret (Rendah)',
      '2026-04': 'April (Rendah)',
      '2026-05': 'Mei (Rendah)',
      '2026-06': 'Juni (Terbatas)',
      '2026-07': 'Juli (Terbatas)',
      '2026-08': 'Agustus (Terbatas)',
      '2026-09': 'September (Baseline)'
    };

    const labels = data.map(d => bulanLabels[d.periode] || d.periode);
    const sehat = data.map(d => d.luas_sehat_ha);
    const waspada = data.map(d => d.luas_waspada_ha);
    const kritis = data.map(d => d.luas_kritis_ha);

    this.charts.ndvi = new Chart(ctx, {
      type: 'line',
      data: {
        labels: labels,
        datasets: [
          {
            label: 'Kanopi Rapat / Sehat (NDVI >= 0.55)',
            data: sehat,
            borderColor: '#008b70',
            backgroundColor: 'rgba(0, 139, 112, 0.12)',
            fill: true,
            tension: 0.35,
            borderWidth: 2.5,
            pointBackgroundColor: '#008b70',
            pointRadius: 4
          },
          {
            label: 'Waspada (0.35 <= NDVI < 0.55)',
            data: waspada,
            borderColor: '#f39c12',
            backgroundColor: 'transparent',
            tension: 0.35,
            borderWidth: 2,
            borderDash: [4, 4],
            pointBackgroundColor: '#f39c12',
            pointRadius: 4
          },
          {
            label: 'Kritis / Jarang (NDVI < 0.35)',
            data: kritis,
            borderColor: '#e74c3c',
            backgroundColor: 'transparent',
            tension: 0.35,
            borderWidth: 2,
            pointBackgroundColor: '#e74c3c',
            pointRadius: 4
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: 'index', intersect: false },
        scales: {
          y: {
            beginAtZero: true,
            title: { display: true, text: 'Luas Teramati (Hektar)', font: { size: 11, weight: 'bold' } },
            grid: { color: '#f1f5f9' }
          },
          x: {
            grid: { display: false }
          }
        },
        plugins: {
          legend: {
            position: 'top',
            labels: { boxWidth: 14, font: { size: 11, family: 'Plus Jakarta Sans' } }
          },
          tooltip: {
            callbacks: {
              afterTitle: function(items) {
                const idx = items[0].dataIndex;
                const item = data[idx];
                if (item) {
                  return `Cakupan Bebas Awan: ${item.cakupan_bebas_awan_pct}%\nStatus Kualitas: ${item.status_kualitas}`;
                }
                return '';
              }
            }
          }
        }
      }
    });
  },

  // 3. Bar Chart Laju Perubahan Garis Pantai (EPR) — Sinkron Tahap 4 (Utara ke Selatan)
  renderCoastlineEpr(data) {
    const ctx = document.getElementById('chart-coastline-epr');
    if (!ctx || !data || !data.rata_rata_epr_desa) return;

    if (this.charts.epr) this.charts.epr.destroy();

    const desaNames = [
      'Mulyo Sari (Utara)',
      'Segmen Tengah (Indikatif)',
      'Labuhan Ratu (Selatan)'
    ];
    const eprValues = [
      data.rata_rata_epr_desa['Mulyo Sari'] ?? -3.23,
      data.rata_rata_epr_desa['Luar Pasir Sakti'] ?? -0.50,
      data.rata_rata_epr_desa['Labuhan Ratu'] ?? 3.59
    ];

    const bgColors = ['#b2182b', '#f39c12', '#2166ac'];
    const notes = [
      '19 Transek | Abrasi Aktif (-3,23 m/thn)',
      '58 Transek | Status Belum Terverifikasi Lapangan',
      '25 Transek | Akresi Muara Way Sekampung (+3,59 m/thn)'
    ];

    this.charts.epr = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: desaNames,
        datasets: [{
          label: 'Laju Rata-Rata EPR (m/tahun)',
          data: eprValues,
          backgroundColor: bgColors,
          borderRadius: 6,
          borderWidth: 1,
          borderColor: '#ffffff'
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: function(c) {
                const val = c.raw;
                return ` EPR: ${val > 0 ? '+' : ''}${val.toFixed(2)} m/thn`;
              },
              afterLabel: function(c) {
                return ` ${notes[c.dataIndex] || ''}`;
              }
            }
          }
        },
        scales: {
          y: {
            title: { display: true, text: 'Pergeseran Garis Pantai (m/tahun)', font: { size: 11, weight: 'bold' } },
            grid: { color: '#e2e8f0' }
          },
          x: {
            grid: { display: false }
          }
        }
      }
    });
  },

  // 4. Bar Chart Perbandingan Multi-Sensor Mangrove ESA vs GMW
  renderMangroveComparison(umum) {
    const ctx = document.getElementById('chart-mangrove-compare');
    if (!ctx || !umum) return;

    if (this.charts.compare) this.charts.compare.destroy();

    this.charts.compare = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: ['ESA WorldCover 2021 (10m)', 'Global Mangrove Watch 2020 (25m)'],
        datasets: [{
          label: 'Luas Terdeteksi (Hektar)',
          data: [umum.luas_mangrove_esa_ha || 111.82, umum.luas_mangrove_gmw_ha || 225.85],
          backgroundColor: ['#00a884', '#1e6091'],
          borderRadius: 6
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              afterLabel: function(c) {
                if (c.dataIndex === 0) return 'Kanopi pohon mangrove berkayu padat (grid raster 111,68 ha)';
                return 'Termasuk vegetasi semak & pematang tambak';
              }
            }
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            title: { display: true, text: 'Luas Mangrove (ha)', font: { size: 11, weight: 'bold' } },
            grid: { color: '#f1f5f9' }
          }
        }
      }
    });
  },

  // 5. Bar Chart P5 (% Mangrove Sehat) & P6 (Luas Kritis ha) per Desa Pesisir
  renderDesaHealthBar(desaList) {
    const ctx = document.getElementById('chart-desa-health');
    if (!ctx || !desaList) return;

    if (this.charts.desaHealth) this.charts.desaHealth.destroy();

    const order = ['Mulyo Sari', 'Purworejo', 'Labuhan Ratu'];
    const posLabel = {
      'Mulyo Sari': 'Mulyo Sari (Utara)',
      'Purworejo': 'Purworejo (Tengah)',
      'Labuhan Ratu': 'Labuhan Ratu (Selatan)'
    };

    const pesisir = order
      .map(name => desaList.find(d => d.adm4_name === name))
      .filter(Boolean);

    const labels = pesisir.map(d => posLabel[d.adm4_name] || d.adm4_name);
    const pctSehat = pesisir.map(d => d.pct_mangrove_sehat);
    const luasKritis = pesisir.map(d => d.luas_kritis_ha);

    this.charts.desaHealth = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: labels,
        datasets: [
          {
            label: 'P5: % Mangrove Sehat',
            data: pctSehat,
            backgroundColor: '#1a9850',
            borderRadius: 5,
            yAxisID: 'y'
          },
          {
            label: 'P6: Luas Kritis (ha)',
            data: luasKritis,
            backgroundColor: '#d95f0e',
            borderRadius: 5,
            yAxisID: 'y1'
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: 'index', intersect: false },
        plugins: {
          legend: {
            position: 'top',
            labels: { boxWidth: 12, font: { size: 11, family: 'Plus Jakarta Sans' } }
          },
          tooltip: {
            callbacks: {
              afterBody: function(items) {
                const idx = items[0]?.dataIndex;
                const d = pesisir[idx];
                if (!d) return '';
                return `Total Masker: ${d.luas_masker_mangrove_ha} ha | Sehat: ${d.luas_sehat_ha} ha`;
              }
            }
          }
        },
        scales: {
          y: {
            type: 'linear',
            position: 'left',
            min: 0,
            max: 100,
            title: { display: true, text: '% Mangrove Sehat (P5)', font: { size: 11, weight: 'bold' } },
            grid: { color: '#f1f5f9' }
          },
          y1: {
            type: 'linear',
            position: 'right',
            min: 0,
            max: 30,
            grid: { drawOnChartArea: false },
            title: { display: true, text: 'Luas Kritis (ha) (P6)', font: { size: 11, weight: 'bold' } }
          },
          x: {
            grid: { display: false }
          }
        }
      }
    });
  }
};
