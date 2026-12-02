/**
 * MODUL CRUD WEBGIS: DATA MONITORING & TANAM LAPANGAN (SUPABASE POSTGIS)
 * Mendukung operasi Create, Read/Search, Update (atribut & lokasi peta), Delete dengan konfirmasi,
 * serta autentikasi Operator KTH / Supabase Auth untuk seluruh operasi tulis.
 */

const CrudPanel = {
  activeType: 'monitoring',
  editingId: null,
  recordsCache: { monitoring: [], penanaman: [], abrasi: [] },
  authToken: sessionStorage.getItem('sipem_auth_token') || '',
  authUser: sessionStorage.getItem('sipem_auth_user') || '',
  dbConnected: false,

  init() {
    this.bindEvents();
    this.updateAuthUI();
    this.toggleTypeFields();
    this.checkHealthAndLoadAll();
  },

  showToast(message, type = 'info') {
    const box = document.getElementById('crud-toast');
    if (!box) return;
    box.className = `crud-toast show toast-${type}`;
    box.innerHTML = `<i class="fa-solid ${type === 'success' ? 'fa-circle-check' : (type === 'error' ? 'fa-circle-exclamation' : 'fa-circle-info')}"></i> <span>${message}</span>`;
    clearTimeout(this._toastTimer);
    this._toastTimer = setTimeout(() => box.classList.remove('show'), 4500);
  },

  async checkHealthAndLoadAll() {
    const statusEl = document.getElementById('db-connection-badge');
    const offlineAlert = document.getElementById('db-offline-alert');
    try {
      const res = await fetch(window.APP_CONFIG.apiUrl('/api/health'));
      const data = await res.json();
      this.dbConnected = Boolean(data.db_connected && data.postgis_ready);

      if (statusEl) {
        if (this.dbConnected) {
          statusEl.className = 'badge-tag badge-success';
          statusEl.innerHTML = `<i class="fa-solid fa-database"></i> PostGIS Terhubung (${data.postgis_version || 'Aktif'})`;
        } else {
          statusEl.className = 'badge-tag badge-warning';
          statusEl.innerHTML = `<i class="fa-solid fa-plug-circle-exclamation"></i> DB Belum Dikonfigurasi`;
        }
      }
      if (offlineAlert) {
        offlineAlert.style.display = this.dbConnected ? 'none' : 'block';
        if (!this.dbConnected && data.message) {
          const msgEl = offlineAlert.querySelector('.db-alert-msg');
          if (msgEl) msgEl.innerText = data.message;
        }
      }

      if (this.dbConnected) {
        await this.loadAllTypes();
      } else {
        this.renderTable();
      }
    } catch (err) {
      this.dbConnected = false;
      if (statusEl) {
        statusEl.className = 'badge-tag badge-danger';
        statusEl.innerHTML = '<i class="fa-solid fa-triangle-exclamation"></i> API Backend Offline';
      }
      if (offlineAlert) offlineAlert.style.display = 'block';
      this.renderTable();
    }
  },

  async loadAllTypes() {
    await Promise.all([
      this.fetchType('monitoring'),
      this.fetchType('penanaman'),
      this.fetchType('abrasi')
    ]);
    this.renderTable();
  },

  async fetchType(typeKey, { desa = 'all', q = '' } = {}) {
    if (!this.dbConnected) return;
    const params = new URLSearchParams();
    if (desa && desa !== 'all') params.set('desa', desa);
    if (q && q.trim()) params.set('q', q.trim());

    try {
      const res = await fetch(window.APP_CONFIG.apiUrl(`/api/${typeKey}?${params.toString()}`));
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Gagal memuat data');
      this.recordsCache[typeKey] = data.items || [];
      if (MapEngine.map && data.geojson) {
        MapEngine.renderDbFeatureLayer(
          typeKey,
          data.geojson,
          (tk, item) => this.startEdit(tk, item),
          (tk, item) => this.confirmDelete(tk, item)
        );
      }
    } catch (err) {
      console.error(`Gagal fetch /api/${typeKey}:`, err);
    }
  },

  bindEvents() {
    // Subtab switcher antara CRUD & Query Spasial di Tab 2
    document.querySelectorAll('.workspace-tab-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.workspace-tab-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const target = btn.getAttribute('data-wtab');
        document.querySelectorAll('.workspace-pane').forEach(p => { p.style.display = 'none'; });
        const pane = document.getElementById(target);
        if (pane) pane.style.display = 'block';
      });
    });

    const typeSel = document.getElementById('crud-type-select');
    if (typeSel) {
      typeSel.addEventListener('change', (e) => {
        this.activeType = e.target.value;
        this.cancelEdit();
        this.toggleTypeFields();
        this.renderTable();
      });
    }

    const btnPickMap = document.getElementById('btn-crud-pick-map');
    if (btnPickMap) {
      btnPickMap.addEventListener('click', () => {
        MapEngine.enablePickMode('Klik lokasi di peta untuk mengisi koordinat form CRUD', (lat, lng) => {
          const latEl = document.getElementById('crud-lat');
          const lonEl = document.getElementById('crud-lon');
          if (latEl) latEl.value = lat.toFixed(6);
          if (lonEl) lonEl.value = lng.toFixed(6);
          MapEngine.disablePickMode();
          this.showToast(`Koordinat terpilih (${lat.toFixed(5)}, ${lng.toFixed(5)}). Lengkapi atribut lalu Simpan.`, 'info');
        });
        document.getElementById('main-map')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      });
    }

    const btnCancelPick = document.getElementById('btn-cancel-pick');
    if (btnCancelPick) {
      btnCancelPick.addEventListener('click', () => {
        MapEngine.disablePickMode();
      });
    }

    const form = document.getElementById('crud-form');
    if (form) {
      form.addEventListener('submit', (e) => this.handleSubmit(e));
    }

    const btnCancelEdit = document.getElementById('btn-crud-cancel-edit');
    if (btnCancelEdit) {
      btnCancelEdit.addEventListener('click', () => this.cancelEdit());
    }

    const filterDesa = document.getElementById('crud-filter-desa');
    const searchInput = document.getElementById('crud-search-input');
    const btnSearch = document.getElementById('btn-crud-search');
    if (filterDesa) {
      filterDesa.addEventListener('change', () => this.reloadActiveFilter());
    }
    if (btnSearch) {
      btnSearch.addEventListener('click', () => this.reloadActiveFilter());
    }
    if (searchInput) {
      searchInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
          e.preventDefault();
          this.reloadActiveFilter();
        }
      });
    }

    // Auth Login & Logout
    const btnAuthOpen = document.getElementById('btn-auth-toggle');
    const authModal = document.getElementById('auth-modal');
    const authClose = document.getElementById('btn-auth-close');
    const authForm = document.getElementById('auth-login-form');

    if (btnAuthOpen) {
      btnAuthOpen.addEventListener('click', () => {
        if (this.authToken) {
          this.logout();
        } else if (authModal) {
          authModal.classList.add('open');
        }
      });
    }
    if (authClose && authModal) {
      authClose.addEventListener('click', () => authModal.classList.remove('open'));
    }
    if (authForm) {
      authForm.addEventListener('submit', (e) => this.handleLogin(e));
    }
  },

  async reloadActiveFilter() {
    const desa = document.getElementById('crud-filter-desa')?.value || 'all';
    const q = document.getElementById('crud-search-input')?.value || '';
    await this.fetchType(this.activeType, { desa, q });
    this.renderTable();
  },

  toggleTypeFields() {
    const t = this.activeType;
    document.querySelectorAll('.crud-type-fields').forEach(el => {
      el.style.display = el.getAttribute('data-for') === t ? 'grid' : 'none';
    });
    const titleLabel = document.getElementById('crud-title-label');
    if (titleLabel) {
      titleLabel.innerText = t === 'penanaman' ? 'Nama Kegiatan Penanaman *' : 'Nama Lokasi Pengamatan *';
    }
    const dateLabel = document.getElementById('crud-date-label');
    if (dateLabel) {
      dateLabel.innerText = t === 'penanaman' ? 'Tanggal Tanam *' : (t === 'abrasi' ? 'Tanggal Pengamatan *' : 'Tanggal Monitoring *');
    }
  },

  updateAuthUI() {
    const badge = document.getElementById('auth-status-badge');
    const btn = document.getElementById('btn-auth-toggle');
    if (!badge || !btn) return;

    if (this.authToken) {
      badge.className = 'badge-tag badge-success';
      badge.innerHTML = `<i class="fa-solid fa-unlock"></i> Mode Tulis Aktif (${this.authUser || 'Operator'})`;
      btn.innerHTML = '<i class="fa-solid fa-right-from-bracket"></i> Keluar Sesi';
      btn.className = 'btn-action btn-outline';
    } else {
      badge.className = 'badge-tag badge-warning';
      badge.innerHTML = '<i class="fa-solid fa-lock"></i> Read-Only (Login untuk Tambah/Ubah/Hapus)';
      btn.innerHTML = '<i class="fa-solid fa-key"></i> Login Operator';
      btn.className = 'btn-action btn-primary';
    }
  },

  async handleLogin(e) {
    e.preventDefault();
    const opName = document.getElementById('auth-operator-name')?.value || 'Operator KTH';
    const code = document.getElementById('auth-access-code')?.value || '';
    const jwtInput = document.getElementById('auth-supabase-jwt')?.value.trim() || '';

    // Mode 1: Pengguna menempelkan Supabase Auth JWT langsung
    if (jwtInput) {
      try {
        const check = await fetch(window.APP_CONFIG.apiUrl('/api/auth/status'), {
          headers: { Authorization: `Bearer ${jwtInput}` }
        });
        const data = await check.json();
        if (!check.ok) throw new Error(data.error || 'Token Supabase tidak valid');
        this.authToken = jwtInput;
        this.authUser = data.user?.email || opName;
      } catch (err) {
        this.showToast(err.message, 'error');
        return;
      }
    } else {
      // Mode 2: Login Kode Akses Operator Server
      try {
        const resp = await fetch(window.APP_CONFIG.apiUrl('/api/auth/login'), {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ operator_name: opName, access_code: code })
        });
        const data = await resp.json();
        if (!resp.ok) throw new Error(data.error || 'Login gagal');
        this.authToken = data.token;
        this.authUser = data.user?.name || opName;
      } catch (err) {
        this.showToast(err.message, 'error');
        return;
      }
    }

    sessionStorage.setItem('sipem_auth_token', this.authToken);
    sessionStorage.setItem('sipem_auth_user', this.authUser);
    this.updateAuthUI();
    document.getElementById('auth-modal')?.classList.remove('open');
    this.showToast(`Autentikasi berhasil sebagai ${this.authUser}. Operasi tulis CRUD aktif.`, 'success');
  },

  logout() {
    this.authToken = '';
    this.authUser = '';
    sessionStorage.removeItem('sipem_auth_token');
    sessionStorage.removeItem('sipem_auth_user');
    this.updateAuthUI();
    this.showToast('Sesi operator ditutup. Mode kembali Read-Only.', 'info');
  },

  buildPayloadFromForm() {
    const t = this.activeType;
    const baseTitle = document.getElementById('crud-nama')?.value.trim() || '';
    const desa = document.getElementById('crud-desa')?.value || '';
    const tanggal = document.getElementById('crud-tanggal')?.value || '';
    const lat = document.getElementById('crud-lat')?.value || '';
    const lon = document.getElementById('crud-lon')?.value || '';
    const status_verifikasi = document.getElementById('crud-status-verif')?.value || 'perlu_verifikasi_lapangan';
    const catatan = document.getElementById('crud-catatan')?.value.trim() || '';

    if (t === 'monitoring') {
      return {
        nama_lokasi: baseTitle,
        desa,
        tanggal_monitoring: tanggal,
        kondisi_mangrove: document.getElementById('crud-kondisi-mangrove')?.value,
        nilai_ndvi: document.getElementById('crud-nilai-ndvi')?.value || null,
        status_verifikasi,
        catatan,
        latitude: lat,
        longitude: lon
      };
    }
    if (t === 'penanaman') {
      return {
        nama_kegiatan: baseTitle,
        desa,
        tanggal_tanam: tanggal,
        jenis_mangrove: document.getElementById('crud-jenis-mangrove')?.value.trim(),
        jumlah_bibit: Number(document.getElementById('crud-jumlah-bibit')?.value || 0),
        kondisi_penanaman: document.getElementById('crud-kondisi-penanaman')?.value,
        status_verifikasi,
        catatan,
        latitude: lat,
        longitude: lon
      };
    }
    return {
      nama_lokasi: baseTitle,
      desa,
      tanggal_pengamatan: tanggal,
      jenis_perubahan: document.getElementById('crud-jenis-perubahan')?.value,
      tingkat_perubahan: document.getElementById('crud-tingkat-perubahan')?.value,
      status_verifikasi,
      catatan,
      latitude: lat,
      longitude: lon
    };
  },

  async handleSubmit(e) {
    e.preventDefault();
    if (!this.authToken) {
      document.getElementById('auth-modal')?.classList.add('open');
      this.showToast('Silakan login sebagai Operator KTH terlebih dahulu untuk menyimpan perubahan.', 'error');
      return;
    }

    const payload = this.buildPayloadFromForm();
    const isEdit = Boolean(this.editingId);
    const url = isEdit
      ? window.APP_CONFIG.apiUrl(`/api/${this.activeType}/${this.editingId}`)
      : window.APP_CONFIG.apiUrl(`/api/${this.activeType}`);

    const btnSave = document.getElementById('btn-crud-submit');
    if (btnSave) btnSave.disabled = true;

    try {
      const resp = await fetch(url, {
        method: isEdit ? 'PUT' : 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${this.authToken}`
        },
        body: JSON.stringify(payload)
      });
      const data = await resp.json();
      if (!resp.ok) throw new Error(data.error || 'Gagal menyimpan data ke database');

      MapEngine.clearTempPickMarker();
      this.cancelEdit();
      await this.fetchType(this.activeType);
      this.renderTable();
      this.showToast(
        `${data.message} (Deteksi wilayah PostGIS: ${data.spatial_detected_desa || '-'})`,
        'success'
      );
    } catch (err) {
      this.showToast(err.message, 'error');
    } finally {
      if (btnSave) btnSave.disabled = false;
    }
  },

  startEdit(typeKey, item) {
    this.activeType = typeKey;
    const typeSel = document.getElementById('crud-type-select');
    if (typeSel) typeSel.value = typeKey;
    this.toggleTypeFields();

    this.editingId = item.id;
    document.getElementById('crud-nama').value = item.nama_lokasi || item.nama_kegiatan || '';
    document.getElementById('crud-desa').value = item.desa || 'Mulyo Sari';
    document.getElementById('crud-tanggal').value = item.tanggal_monitoring || item.tanggal_tanam || item.tanggal_pengamatan || '';
    document.getElementById('crud-lat').value = Number(item.latitude).toFixed(6);
    document.getElementById('crud-lon').value = Number(item.longitude).toFixed(6);
    document.getElementById('crud-status-verif').value = item.status_verifikasi || 'perlu_verifikasi_lapangan';
    document.getElementById('crud-catatan').value = item.catatan || '';

    if (typeKey === 'monitoring') {
      document.getElementById('crud-kondisi-mangrove').value = item.kondisi_mangrove || 'Sehat';
      document.getElementById('crud-nilai-ndvi').value = item.nilai_ndvi ?? '';
    } else if (typeKey === 'penanaman') {
      document.getElementById('crud-jenis-mangrove').value = item.jenis_mangrove || 'Rhizophora apiculata';
      document.getElementById('crud-jumlah-bibit').value = item.jumlah_bibit || 0;
      document.getElementById('crud-kondisi-penanaman').value = item.kondisi_penanaman || 'Baru Tanam';
    } else {
      document.getElementById('crud-jenis-perubahan').value = item.jenis_perubahan || 'Abrasi';
      document.getElementById('crud-tingkat-perubahan').value = item.tingkat_perubahan || 'Sedang';
    }

    const submitBtn = document.getElementById('btn-crud-submit');
    const cancelBtn = document.getElementById('btn-crud-cancel-edit');
    const modeLabel = document.getElementById('crud-form-mode');
    if (submitBtn) submitBtn.innerHTML = '<i class="fa-solid fa-floppy-disk"></i> Simpan Perubahan (PUT)';
    if (cancelBtn) cancelBtn.style.display = 'inline-flex';
    if (modeLabel) modeLabel.innerText = `Mode Edit: ${typeKey.toUpperCase()} #${item.id}`;

    MapEngine.setTempPickMarker(Number(item.latitude), Number(item.longitude), `Edit #${item.id}`);
    document.getElementById('crud-form')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
  },

  cancelEdit() {
    this.editingId = null;
    document.getElementById('crud-form')?.reset();
    const submitBtn = document.getElementById('btn-crud-submit');
    const cancelBtn = document.getElementById('btn-crud-cancel-edit');
    const modeLabel = document.getElementById('crud-form-mode');
    if (submitBtn) submitBtn.innerHTML = '<i class="fa-solid fa-plus"></i> Simpan ke PostGIS (POST)';
    if (cancelBtn) cancelBtn.style.display = 'none';
    if (modeLabel) modeLabel.innerText = 'Tambah Data Baru ke PostGIS';
    MapEngine.clearTempPickMarker();
  },

  async confirmDelete(typeKey, item) {
    if (!this.authToken) {
      document.getElementById('auth-modal')?.classList.add('open');
      this.showToast('Login Operator diperlukan untuk menghapus data dari database.', 'error');
      return;
    }

    const nama = item.nama_lokasi || item.nama_kegiatan || `#${item.id}`;
    const ok = window.confirm(`Konfirmasi Hapus Permanen:\nYakin ingin menghapus data ${typeKey} "${nama}" (ID #${item.id}) dari PostgreSQL/PostGIS?\nData referensi penelitian tidak akan tersentuh.`);
    if (!ok) return;

    try {
      const resp = await fetch(window.APP_CONFIG.apiUrl(`/api/${typeKey}/${item.id}`), {
        method: 'DELETE',
        headers: { Authorization: `Bearer ${this.authToken}` }
      });
      const data = await resp.json();
      if (!resp.ok) throw new Error(data.error || 'Gagal menghapus data');
      await this.fetchType(typeKey);
      this.renderTable();
      this.showToast(data.message, 'success');
    } catch (err) {
      this.showToast(err.message, 'error');
    }
  },

  renderTable() {
    const tbody = document.getElementById('crud-table-body');
    if (!tbody) return;
    const rows = this.recordsCache[this.activeType] || [];

    if (!this.dbConnected) {
      tbody.innerHTML = `
        <tr>
          <td colspan="7" style="text-align:center; padding: 1.5rem; color: var(--text-muted);">
            <i class="fa-solid fa-database" style="font-size:1.3rem; display:block; margin-bottom:0.4rem;"></i>
            Database PostgreSQL/PostGIS belum terhubung. Atur <code>DATABASE_URL</code> di <code>.env</code> lalu jalankan <code>npm run db:import</code> untuk mengaktifkan penyimpanan persisten.
          </td>
        </tr>`;
      return;
    }

    if (rows.length === 0) {
      tbody.innerHTML = `
        <tr>
          <td colspan="7" style="text-align:center; padding: 1.5rem; color: var(--text-muted);">
            <i class="fa-regular fa-folder-open" style="font-size:1.3rem; display:block; margin-bottom:0.4rem;"></i>
            Belum ada data lapangan tersimpan untuk kategori <b>${this.activeType}</b>. Gunakan formulir di sebelah kiri dan klik peta untuk menambah data baru.
          </td>
        </tr>`;
      return;
    }

    tbody.innerHTML = rows.map(r => {
      const title = r.nama_lokasi || r.nama_kegiatan || '-';
      const tanggal = r.tanggal_monitoring || r.tanggal_tanam || r.tanggal_pengamatan || '-';
      const ringkasan = this.activeType === 'monitoring'
        ? `${r.kondisi_mangrove}${r.nilai_ndvi !== null && r.nilai_ndvi !== undefined ? ` (NDVI ${r.nilai_ndvi})` : ''}`
        : (this.activeType === 'penanaman'
          ? `${r.jenis_mangrove} (${Number(r.jumlah_bibit).toLocaleString('id-ID')} btg)`
          : `${r.jenis_perubahan} — ${r.tingkat_perubahan}`);
      return `
        <tr>
          <td><code>#${r.id}</code></td>
          <td><b>${title}</b></td>
          <td>${r.desa}</td>
          <td>${ringkasan}</td>
          <td>${tanggal}</td>
          <td><code>${Number(r.latitude).toFixed(5)}, ${Number(r.longitude).toFixed(5)}</code></td>
          <td>
            <div style="display:flex; gap:0.3rem;">
              <button type="button" class="btn-action btn-outline" style="padding:0.25rem 0.45rem;" onclick="CrudPanel.zoomTo(${r.latitude}, ${r.longitude})" title="Lihat di Peta"><i class="fa-solid fa-crosshairs"></i></button>
              <button type="button" class="btn-action btn-outline" style="padding:0.25rem 0.45rem;" onclick='CrudPanel.editById("${this.activeType}", ${r.id})' title="Edit"><i class="fa-solid fa-pen"></i></button>
              <button type="button" class="btn-action btn-outline" style="padding:0.25rem 0.45rem; color:#dc2626;" onclick='CrudPanel.deleteById("${this.activeType}", ${r.id})' title="Hapus"><i class="fa-solid fa-trash"></i></button>
            </div>
          </td>
        </tr>`;
    }).join('');
  },

  zoomTo(lat, lng) {
    if (MapEngine.map) {
      MapEngine.map.flyTo([lat, lng], 15);
      document.getElementById('main-map')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  },

  editById(typeKey, id) {
    const item = (this.recordsCache[typeKey] || []).find(r => r.id === id);
    if (item) this.startEdit(typeKey, item);
  },

  deleteById(typeKey, id) {
    const item = (this.recordsCache[typeKey] || []).find(r => r.id === id);
    if (item) this.confirmDelete(typeKey, item);
  }
};
