# MODUL PANDUAN DAN SIMULASI SIDANG AKADEMIK
## PENGUJIAN TUGAS AKHIR / SKRIPSI / UAP SISTEM INFORMASI GEOGRAFIS

**Judul Proyek:**  
*"Pemantauan Bulanan Kesehatan Mangrove dan Prioritas Lokasi Tanam untuk Kelompok Tani Hutan di Kecamatan Pasir Sakti, Kabupaten Lampung Timur Berbasis WebGIS"*

**Bidang Keilmuan:**  
Sistem Informasi Geografis (SIG), Penginderaan Jauh Satelit, Analisis Spasial Multikriteria, dan WebGIS.

**Auditor / Tim Penyusun:**  
Dosen Pembimbing & Penguji Akademik SIG & Penginderaan Jauh  
*Berdasarkan Verifikasi Data dan Audit Teknis Tahap 1 s.d. Tahap 4 (Desember 2026)*

---

## PETUNJUK PENGGUNAAN MODUL

1. Modul ini disusun khusus bagi mahasiswa untuk mempersiapkan diri menghadapi sidang sarjana/tugas akhir secara komprehensif, percaya diri, dan berintegritas ilmiah tinggi.
2. Setiap pertanyaan dirancang mencerminkan karakter pertanyaan kritis dosen penguji (aspek konseptual, matematis, metodologis, spasial, dan implementasi koding).
3. Jawaban yang disediakan diformulasikan dengan gaya bahasa lisan mahasiswa yang sopan, lugas, berbasis bukti (*evidence-based*), dan tidak bertele-tele (berkisar antara 3 hingga 6 kalimat).
4. Mahasiswa **DILARANG MENGARANG DATA**. Jika suatu aspek belum divalidasi lapangan (seperti survei GPS KTH atau delineasi garis pantai historis empiris), akuilah secara terbuka sebagai limitasi penelitian dan tunjukkan langkah mitigasi akademiknya.

---

## DAFTAR ISI

1. **Bagian A:** Pertanyaan Umum, Urgensi, dan Latar Belakang Wilayah Kajian (Pertanyaan 1 – 6)
2. **Bagian B:** Metodologi SIG, Penginderaan Jauh, dan Koreksi Radiometrik (Pertanyaan 7 – 13)
3. **Bagian C:** Analisis dan Dinamika Kesehatan Tajuk Mangrove (Pertanyaan 14 – 19)
4. **Bagian D:** Analisis Perubahan Garis Pantai (*Digital Shoreline Analysis System* / DSAS) (Pertanyaan 20 – 26)
5. **Bagian E:** Pemodelan Prioritas Rehabilitasi Mangrove KTH (*Analytical Hierarchy Process* / AHP) (Pertanyaan 27 – 35)
6. **Bagian F:** Arsitektur Perangkat Lunak dan Integrasi Dashboard WebGIS (Pertanyaan 36 – 40)
7. **Bagian G:** Pengujian Sistem, Integritas Data, dan Validasi Lapangan (Pertanyaan 41 – 45)
8. **Bagian Khusus:** 10 Pertanyaan Kritis & Menjebak Dosen Penguji (*Trap Questions*)
9. **Naskah Simulasi Presentasi Sidang (Durasi Total 8 Menit)**
10. **Lembar Ringkasan Hafalan Cepat (*One-Page Defense Cheat Sheet*)**

---

# BAGIAN A: PERTANYAAN UMUM DAN LATAR BELAKANG

### PERTANYAAN 01
**PERTANYAAN DOSEN:**  
"Mengapa Anda memilih Kecamatan Pasir Sakti di Kabupaten Lampung Timur sebagai lokus penelitian, bukan wilayah pesisir lain di Lampung?"

**JAWABAN YANG DISARANKAN:**  
"Terima kasih atas pertanyaannya, Bapak/Ibu Penguji. Kami memilih Kecamatan Pasir Sakti karena wilayah ini memiliki tipologi pesisir yang sangat dinamis dan menghadapi ancaman ganda yang mendesak. Di satu sisi, muara Sungai Way Sekampung di Desa Labuhan Ratu mengalami sedimentasi dan akresi yang pesat, sementara di sisi lain, pesisir Desa Mulyo Sari mengalami abrasi pantai yang parah hingga mengancam tambak masyarakat. Selain itu, Pasir Sakti memiliki inisiatif rehabilitasi aktif oleh kelompok masyarakat dan Kelompok Tani Hutan (KTH) binaan KPHL Gunung Balak, namun belum didukung oleh sistem pemantauan spasial yang objektif dan mudah diakses secara publik."

**POIN PENTING:**  
- Wilayah pesisir dinamis dengan ancaman ganda (akresi muara Way Sekampung vs abrasi tambak Mulyo Sari).
- Terdapat intervensi aktif Kelompok Tani Hutan (KTH) dan KPHL Gunung Balak.
- Ketiadaan sistem pendukung keputusan spasial yang objektif dan transparan.

**PERTANYAAN LANJUTAN:**  
"Berapa sebenarnya luas tutupan mangrove di Kecamatan Pasir Sakti yang Anda jadikan acuan?"

**JAWABAN LANJUTAN:**  
"Berdasarkan masker resmi ESA WorldCover 2021 resolusi 10 meter yang kami evaluasi, luas tutupan mangrove di Kecamatan Pasir Sakti adalah 111,68 hektar (atau 11.168 piksel). Luas ini kami bandingkan juga dengan data Global Mangrove Watch (GMW) v3 2020 yang mencatat 225,8 hektar, namun kami menetapkan ESA WorldCover 10 meter sebagai batas acuan karena resolusi spasialnya konsisten dengan sensor multispektral Sentinel-2."

---

### PERTANYAAN 02
**PERTANYAAN DOSEN:**  
"Apa permasalahan utama yang ingin Anda selesaikan melalui penelitian ini?"

**JAWABAN YANG DISARANKAN:**  
"Permasalahan utama yang kami selesaikan adalah penentuan lokasi penanaman mangrove selama ini masih sering bersifat seremonial, subjektif, dan tidak berbasis analisis kerentanan spasial. Akibatnya, bibit sering ditanam di lokasi yang tidak sesuai pasang surutnya atau langsung tersapu abrasi laut. Masalah kedua adalah pemantauan kesehatan mangrove pasca-tanam selama ini jarang dilakukan secara rutin karena kendala biaya survei lapangan. Melalui integrasi penginderaan jauh bulanan dan sistem pendukung keputusan AHP, penentuan prioritas lokasi tanam dan evaluasi kesehatan kanopi dapat dilakukan secara terukur dan berkelanjutan."

**POIN PENTING:**  
- Menghilangkan subjektivitas penentuan lokasi tanam rehabilitasi mangrove.
- Mengatasi tingginya biaya dan kendala aksesibilitas monitoring lapangan berkala.
- Memberikan rekomendasi berbasis bukti (*evidence-based planting priority*).

**PERTANYAAN LANJUTAN:**  
"Bagaimana sistem Anda menjamin bahwa bibit yang ditanam nantinya memiliki tingkat kelangsungan hidup (*survival rate*) yang tinggi?"

**JAWABAN LANJUTAN:**  
"Sistem kami menyaring lokasi melalui 6 parameter kelayakan ekologis sekaligus, yaitu tingkat kerapatan tajuk, laju abrasi pantai, jarak penahan gelombang, sedimentasi muara sungai, elevasi pasang surut dari Copernicus DEM, dan aksesibilitas jalan bagi regu tanam KTH. Dengan model multikriteria ini, zona Prioritas Tinggi diarahkan pada area yang secara fisik membutuhkan sabuk hijau tetapi tetap berada dalam koridor intertidal yang memungkinkan bibit *Rhizophora* bertahan hidup."

---

### PERTANYAAN 03
**PERTANYAAN DOSEN:**  
"Siapa pengguna akhir (*end-user*) dari aplikasi WebGIS yang Anda bangun ini?"

**JAWABAN YANG DISARANKAN:**  
"Pengguna utama sistem ini terbagi menjadi tiga pihak. Pertama adalah Kelompok Tani Hutan (KTH) di tingkat tapak, seperti KTH Muara Jaya di Labuhan Ratu, KTH Purworejo Asri, dan KTH Pesisir Mulyo, sebagai panduan lokasi penanaman dan estimasi kebutuhan bibit. Kedua adalah Kesatuan Pengelolaan Hutan Lindung (KPHL) Muara Sekampung dan Dinas Kehutanan Provinsi Lampung sebagai pengambil kebijakan alokasi anggaran bibit rehabilitasi. Ketiga adalah akademisi dan masyarakat umum yang membutuhkan transparansi data kondisi pesisir Lampung Timur."

**POIN PENTING:**  
- Kelompok Tani Hutan (KTH) lokal (pelaksana teknis penanaman).
- KPHL Muara Sekampung & Dinas Kehutanan (regulator dan penyedia bibit).
- Publik dan akademisi (transparansi data spasial pesisir).

**PERTANYAAN LANJUTAN:**  
"Apakah antarmuka WebGIS yang Anda buat tidak terlalu rumit untuk digunakan oleh anggota kelompok tani hutan?"

**JAWABAN LANJUTAN:**  
"Kami telah merancang antarmuka WebGIS SI-PPEM dengan prinsip kesederhanaan dan responsif. Pengguna dari KTH dapat langsung memanfaatkan kartu ringkasan visual, filter desa satu klik, serta simulator interaktif bobot AHP yang secara otomatis menghitung estimasi kebutuhan bibit tanpa perlu menguasai perangkat lunak SIG desktop."

---

### PERTANYAAN 04
**PERTANYAAN DOSEN:**  
"Mengapa luaran sistem Anda harus berbasis WebGIS, mengapa tidak cukup menyajikan peta cetak atau laporan PDF saja?"

**JAWABAN YANG DISARANKAN:**  
"Peta cetak dan laporan PDF bersifat statis dan informasinya cepat usang, padahal kondisi kesehatan mangrove dan dinamika garis pantai berubah setiap waktu. Dengan WebGIS, seluruh pemangku kepentingan dapat mengakses informasi spasial kapan saja melalui peramban web tanpa memerlukan instalasi perangkat lunak SIG berbayar. Selain itu, WebGIS memungkinkan interaktivitas, seperti penyaringan data per desa, simulasi skenario bobot AHP secara dinamis, serta keterhubungan langsung antara grafik statistik dan fitur spasial di peta."

**POIN PENTING:**  
- Aksesibilitas universal lintas platform tanpa lisensi software SIG desktop.
- Interaktivitas dinamis (filter per desa, klik fitur layer, simulator bobot).
- Sinkronisasi instan antara komponen statistik grafik dan visualisasi spasial.

**PERTANYAAN LANJUTAN:**  
"Apakah WebGIS Anda membutuhkan koneksi internet berkecepatan tinggi untuk memuat data raster?"

**JAWABAN LANJUTAN:**  
"Tidak, Bapak/Ibu. Arsitektur data spasial WebGIS kami telah dioptimasi dengan memisahkan beban komputasi berat di server QGIS/Python menjadi format GeoJSON terkompresi dan tile peta yang ringan. Kami juga menyediakan layer tutupan lahan versi teroptimasi (*fast load*) sehingga dapat dibuka dengan lancar bahkan melalui jaringan seluler di kawasan pesisir."

---

### PERTANYAAN 05
**PERTANYAAN DOSEN:**  
"Apa kontribusi keilmuan dan kebaruan (*novelty*) dari proyek yang Anda kembangkan ini dibandingkan studi-studi terdahulu?"

**JAWABAN YANG DISARANKAN:**  
"Kebaruan proyek ini terletak pada integrasi hulu-ke-hilir antara pemantauan kesehatan tajuk multitemporal bulanan Sentinel-2, analisis dinamika garis pantai DSAS, dan sistem pendukung keputusan AHP berbasis grid sel 1 hektar yang seluruhnya disajikan dalam satu platform WebGIS interaktif. Kebaruan metodologis kedua adalah kami menerapkan audit kualitas radiometrik secara transparan, di mana citra bulanan diberi label status kualitas pengamatan dan kami secara tegas membedakan antara proksi kerapatan tajuk spektral dengan diagnosis biologis kematian pohon."

**POIN PENTING:**  
- Integrasi tiga domain: Monitoring NDVI bulanan, DSAS garis pantai, dan DSS AHP 1 hektar.
- Platform berbasis WebGIS terpadu (*end-to-end spatial pipeline*).
- Transparansi metodologis (klasifikasi kualitas citra dan disclaimer proksi kerapatan).

**PERTANYAAN LANJUTAN:**  
"Banyak penelitian menggunakan AHP, apa yang membedakan implementasi AHP Anda dengan penelitian lain?"

**JAWABAN LANJUTAN:**  
"Implementasi AHP kami beroperasi pada unit analisis mikro berupa grid sel reguler $100\text{ m} \times 100\text{ m}$ (1 hektar) sebanyak 964 grid, bukan agregasi poligon desa yang homogen. Hal ini memungkinkan alokasi bibit mangrove dihitung presisi per satuan tapak hektar dan disesuaikan dengan kapasitas pematang tambak atau silvofishery di lapangan."

---

### PERTANYAAN 06
**PERTANYAAN DOSEN:**  
"Mengapa Anda membatasi periode pemantauan bulanan hanya dari bulan Maret hingga September 2026?"

**JAWABAN YANG DISARANKAN:**  
"Periode Maret hingga September 2026 mewakili siklus transisi dari musim hujan ke puncak musim kemarau di pesisir timur Lampung. Rentang tujuh bulan ini sengaja kami pilih untuk mengevaluasi konsistensi pengamatan spektral sensor Sentinel-2 terhadap kendala dinamika tutupan awan monsun tropis. Puncaknya pada bulan September 2026, kondisi atmosfer sangat bersih dengan cakupan bebas awan mencapai 100%, sehingga kami tetapkan sebagai baseline referensi awal yang paling valid secara radiometrik."

**POIN PENTING:**  
- Mencakup variasi musiman peralihan hujan ke puncak kemarau pesisir tropis.
- Menguji ketahanan algoritma terhadap fluktuasi awan kumulus pesisir.
- Puncak kemarau September 2026 memberikan citra bebas awan 100% sebagai baseline.

---

# BAGIAN B: METODOLOGI SIG DAN PENGINDERAAN JAUH

### PERTANYAAN 07
**PERTANYAAN DOSEN:**  
"Mengapa Anda memilih citra satelit Sentinel-2 L2A dibandingkan citra Landsat-8/9 atau citra resolusi tinggi seperti PlanetScope?"

**JAWABAN YANG DISARANKAN:**  
"Sentinel-2 MSI Level-2A menawarkan kombinasi optimal antara resolusi spasial 10 meter pada saluran Red dan NIR, resolusi temporal 5 hari yang sangat penting untuk pemantauan bulanan, serta ketersediaan data terbuka (*open-access*) dari program Copernicus Eropa. Landsat memiliki resolusi 30 meter yang terlalu kasar untuk mendeteksi petak sabuk hijau mangrove sempit di tanggul tambak, sedangkan citra PlanetScope berbayar sehingga tidak berkelanjutan untuk diadopsi oleh KTH atau dinas daerah. Selain itu, produk Level-2A Sentinel-2 sudah terkalibrasi secara radiometrik (*Bottom-Of-Atmosphere Surface Reflectance*)."

**POIN PENTING:**  
- Resolusi spasial 10m (Band 4 Red & Band 8 NIR) ideal untuk kanopi mangrove pesisir.
- Resolusi temporal tinggi (5 hari revisit time) mendukung pemantauan berkala.
- Data terbuka dan gratis, menjamin keberlanjutan operasional sistem di daerah.

**PERTANYAAN LANJUTAN:**  
"Saluran (band) Sentinel-2 mana saja yang secara spesifik Anda gunakan dalam penelitian ini?"

**JAWABAN LANJUTAN:**  
"Saluran utama yang kami gunakan adalah Band 4 (Red, panjang gelombang sentral 665 nm) dan Band 8 (NIR tajam, panjang gelombang sentral 842 nm) untuk perhitungan indeks vegetasi NDVI dan SAVI pada resolusi 10 meter. Kami juga menggunakan lapisan Scene Classification Layer (SCL) pada resolusi 20 meter untuk penyaringan awan, bayangan awan, dan perairan."

---

### PERTANYAAN 08
**PERTANYAAN DOSEN:**  
"Mengapa Anda menggunakan NDVI sebagai indeks utama, dan mengapa tidak menggunakan SAVI yang dirancang khusus untuk meminimalkan pengaruh latar belakang tanah?"

**JAWABAN YANG DISARANKAN:**  
"NDVI kami gunakan sebagai indikator utama karena batas ambang kelas kesehatannya telah terstandarisasi secara luas dalam regulasi kehutanan dan literatur mangrove nasional, seperti Permenhut No. P.12/2012 serta studi Safe'i et al. (2020) dan Okta Mulya Sari (2023) di Lampung. Namun, kami juga mengaudit dan menguji SAVI dengan faktor koreksi $L = 0,5$. Hasil audit kami membuktikan bahwa pada kanopi mangrove rapat di Pasir Sakti, pola distribusi spasial SAVI berkorelasi linier kuat dengan NDVI ($r > 0,92$). Oleh karena itu, NDVI kami pertahankan untuk menjaga komparabilitas dengan standar baku nasional."

**POIN PENTING:**  
- NDVI memiliki standarisasi ambang resmi dalam regulasi kehutanan Indonesia.
- Korelasi spasial sangat tinggi antara NDVI dan SAVI ($r > 0,92$) pada kanopi mangrove.
- SAVI tetap diuji dan diverifikasi dalam audit teknis internal sebagai pembanding.

**PERTANYAAN LANJUTAN:**  
"Bagaimana formula matematis NDVI dan SAVI yang Anda terapkan dalam script Python?"

**JAWABAN LANJUTAN:**  
"Formula NDVI yang diterapkan adalah:
$$\text{NDVI} = \frac{\rho_{\text{NIR}} - \rho_{\text{Red}}}{\rho_{\text{NIR}} + \rho_{\text{Red}}}$$
Sedangkan formula SAVI yang dihitung adalah:
$$\text{SAVI} = \frac{\rho_{\text{NIR}} - \rho_{\text{Red}}}{\rho_{\text{NIR}} + \rho_{\text{Red}} + L} \times (1 + L)$$
dengan $L = 0,5$, di mana $\rho_{\text{NIR}}$ dan $\rho_{\text{Red}}$ adalah nilai reflektansi permukaan (*surface reflectance*) dari Sentinel-2 L2A."

---

### PERTANYAAN 09
**PERTANYAAN DOSEN:**  
"Jelaskan tahapan pra-pengolahan citra (*image pre-processing*) yang Anda lakukan sebelum menghitung NDVI!"

**JAWABAN YANG DISARANKAN:**  
"Tahapan pra-pengolahan citra diawali dengan pengunduhan data Sentinel-2 L2A terkoreksi atmosferik dari katalog STAC Earth Search. Selanjutnya, kami mengekstrak Band 4, Band 8, dan Scene Classification Layer (SCL). SCL digunakan untuk membangun masker piksel bersih (*clear pixels*), yaitu hanya mengambil kelas vegetasi dan tanah (SCL 4 dan 5) serta mengecualikan awan tebal, awan tipis cirrus, bayangan awan, dan perairan terbuka. Terakhir, citra dipotong (*clipping*) menggunakan poligon masker tutupan mangrove ESA WorldCover 2021 dan batas administrasi Kecamatan Pasir Sakti yang telah diselaraskan ke proyeksi EPSG:32748."

**POIN PENTING:**  
- Pengunduhan BOA Surface Reflectance via STAC API.
- Masking awan dan bayangan menggunakan Scene Classification Layer (SCL).
- Clipping spasial terpadu menggunakan batas mangrove dan batas administrasi (EPSG:32748).

**PERTANYAAN LANJUTAN:**  
"Apakah Anda menerapkan offset radiometrik Sentinel-2 Processing Baseline 04.00+?"

**JAWABAN LANJUTAN:**  
"Ya, pada produk Sentinel-2 L2A Processing Baseline 04.00 ke atas, terdapat penambahan offset radiometrik -1000 DN (atau -0,10 reflektansi) untuk mengatasi *dark target truncation*. Dalam skrip pemrosesan kami, nilai DN dikurangi 1000 sebelum dibagi skala 10.000, sehingga menghasilkan reflektansi permukaan yang valid."

---

### PERTANYAAN 10
**PERTANYAAN DOSEN:**  
"Apa fungsi Scene Classification Layer (SCL) dalam algoritma Sentinel-2 dan bagaimana Anda menggunakannya?"

**JAWABAN YANG DISARANKAN:**  
"Scene Classification Layer (SCL) adalah lapisan klasifikasi otomatis pada produk Sentinel-2 L2A yang memetakan jenis permukaan ke dalam 12 kelas, mulai dari awan, bayangan, air, tanah, hingga vegetasi. Kami menggunakan SCL sebagai filter otomatis untuk memastikan bahwa piksel yang masuk ke perhitungan statistik indeks vegetasi benar-benar bebas dari kontaminasi awan (SCL 8, 9, 10) dan bayangan awan (SCL 3). Dengan mengekstrak hanya kelas SCL 4 (*Vegetation*) dan SCL 5 (*Bare Soils*), kami mencegah nilai NDVI terdistorsi secara artifisial akibat pantulan kabut atmosfer."

**POIN PENTING:**  
- SCL menyediakan informasi klasifikasi permukaan bawaan dari prosesor Sen2Cor.
- Digunakan untuk menyeleksi piksel bebas awan dan bayangan awan.
- Mencegah distorsi nilai reflektansi akibat tutupan atmosfer tipis.

---

### PERTANYAAN 11
**PERTANYAAN DOSEN:**  
"Bagaimana pengaruh dinamika pasang surut air laut dan tutupan awan terhadap nilai NDVI bulanan di wilayah pesisir Pasir Sakti?"

**JAWABAN YANG DISARANKAN:**  
"Keduanya memberikan pengaruh yang sangat signifikan terhadap perilaku radiometrik di kawasan intertidal. Tutupan awan kumulus pesisir pada musim hujan menyebabkan cakupan data bebas awan turun drastis, seperti pada Mei 2026 yang hanya mencapai 14,82%, sehingga nilai rata-rata bulanan tidak dapat mewakili populasi kanopi secara utuh. Sedangkan pasang surut memengaruhi latar belakang spektral kanopi mangrove; saat satelit merekam pada kondisi pasang tinggi, air laut yang menggenangi lantai hutan menyerap gelombang inframerah dekat (NIR) secara kuat, sehingga NDVI piksel tersebut tampak menurun drastis meskipun kondisi tajuk mangrove secara fisik tidak mengalami kerusakan."

**POIN PENTING:**  
- Tutupan awan menurunkan ketersediaan piksel valid bulanan (14,82% – 83,66%).
- Pasang tinggi menyebabkan air menyerap spektrum NIR, memicu penurunan artifisial NDVI.
- Fluktuasi NDVI tidak selalu berarti kerusakan vegetasi permanen.

---

### PERTANYAAN 12
**PERTANYAAN DOSEN:**  
"Mengapa Anda menetapkan bulan September 2026 sebagai baseline pengamatan awal, bukan merata-ratakan seluruh bulan?"

**JAWABAN YANG DISARANKAN:**  
"Kami menetapkan September 2026 sebagai baseline referensi awal karena pada tanggal perekaman 18 September 2026, kondisi atmosfer sangat ideal dengan cakupan bebas awan mencapai 100,0% di seluruh kawasan mangrove Pasir Sakti. Berdasarkan audit radiometrik pada 11.168 piksel mangrove, sebanyak 89,09% (9.950 piksel) berada dalam rentang valid reflektansi permukaan dengan nilai median NDVI yang stabil sebesar 0,8597. Jika kami merata-ratakan seluruh bulan dari Maret hingga Agustus, nilai baseline akan terdistorsi oleh tingginya tutupan awan dan anomali spektral musim hujan."

**POIN PENTING:**  
- Cakupan bebas awan 100,0% sempurna pada akuisisi 18 September 2026.
- 89,09% piksel berada dalam rentang valid spektral dengan median stabil 0,8597.
- Menghindari perataan data (*averaging*) dengan bulan-bulan berkualitas buruk (Maret–Mei).

---

### PERTANYAAN 13
**PERTANYAAN DOSEN:**  
"Mengapa hasil klasifikasi NDVI tidak boleh langsung diklaim sebagai vonis kematian biologis pohon mangrove?"

**JAWABAN YANG DISARANKAN:**  
"Karena indeks vegetasi seperti NDVI yang ditangkap satelit merupakan proksi kerapatan tajuk spektral (*canopy density proxy*), bukan diagnosis patologis biologis pohon. Penurunan nilai NDVI pada suatu piksel 10 meter dapat disebabkan oleh gugurnya daun musiman (*defoliation*), genangan pasang surut saat satelit melintas, atau perubahan kelembaban daun, bukan berarti pohonnya telah mati. Diagnosis kematian pohon secara biologis memerlukan verifikasi lapangan langsung (*ground truthing*) untuk memeriksa kondisi kambium, perakaran nafas, dan patologi jaringan pohon."

**POIN PENTING:**  
- NDVI adalah proksi optik kehijauan tajuk (*canopy greenness proxy*), bukan patologi biologis.
- Nilai rendah dapat dipicu oleh fenologi daun atau genangan air pasang surut.
- Diagnosis kematian pohon wajib memerlukan pembuktian fisik di lapangan.

---

# BAGIAN C: ANALISIS KESEHATAN MANGROVE

### PERTANYAAN 14
**PERTANYAAN DOSEN:**  
"Sebutkan angka pasti hasil analisis kesehatan mangrove di Kecamatan Pasir Sakti pada bulan September 2026 beserta ambang batasnya!"

**JAWABAN YANG DISARANKAN:**  
"Pada baseline September 2026, total luasan tutupan mangrove yang dianalisis di Kecamatan Pasir Sakti adalah 111,68 hektar (11.168 piksel). Klasifikasi dibagi menjadi tiga kelas:
1. **Kategori Sehat (NDVI ≥ 0,55):** seluas **54,69 hektar** atau **48,97%** (sekitar 49,0%).
2. **Kategori Waspada (0,35 ≤ NDVI < 0,55):** seluas **0,98 hektar** atau **0,88%** (sekitar 0,9%).
3. **Kategori Kritis (NDVI < 0,35):** seluas **56,01 hektar** atau **50,15%** (sekitar 50,2%).
Seluruh angka ini telah diverifikasi konsistensinya antara raster, layer GPKG, GeoJSON, dan kartu statistik dashboard."

**POIN PENTING:**  
- Sehat: 54,69 ha (48,97% ~ 49,0%) dengan NDVI ≥ 0,55.
- Waspada: 0,98 ha (0,88% ~ 0,9%) dengan 0,35 ≤ NDVI < 0,55.
- Kritis: 56,01 ha (50,15% ~ 50,2%) dengan NDVI < 0,35.
- Total luasan: 111,68 ha (11.168 piksel 10 meter).

**PERTANYAAN LANJUTAN:**  
"Mengapa proporsi kelas kritis mencapai 50,2%, apakah separuh hutan mangrove di Pasir Sakti rusak parah?"

**JAWABAN LANJUTAN:**  
"Angka 50,2% (56,01 ha) pada kelas kritis sebagian besar terdistribusi di kawasan tambak pesisir dan sempadan pantai terbuka yang memiliki tajuk jarang atau sedang tergenang pasang tinggi saat satelit melintas. Selain itu, terdapat aturan degradasi tren bulanan dalam script kami, di mana piksel yang mengalami penurunan tajam $\Delta\text{NDVI} \le -0,15$ otomatis diturunkan ke kelas kritis sebagai sistem peringatan dini (*early warning*), sehingga angka ini mencerminkan area prioritas inspeksi lapangan, bukan kehancuran total hutan mangrove."

---

### PERTANYAAN 15
**PERTANYAAN DOSEN:**  
"Bagaimana algoritma Anda memproses penyesuaian kelas kesehatan berdasarkan tren penurunan bulanan?"

**JAWABAN YANG DISARANKAN:**  
"Dalam script `08_kesehatan_dan_indikator.py`, kami mengimplementasikan fungsi `classify_month()`. Mula-mula, piksel diklasifikasikan berdasarkan ambang statis NDVI. Namun, jika tersedia data bulan sebelumnya, sistem menghitung selisih $\Delta\text{NDVI} = \text{NDVI}_t - \text{NDVI}_{t-1}$. Jika piksel mengalami penurunan tajam melebihi ambang batas kritis $-0,15$, maka kelasnya diturunkan satu tingkat: dari Sehat menjadi Waspada, atau dari Waspada menjadi Kritis. Pendekatan ini berfungsi sebagai deteksi dini degradasi kanopi akibat penebangan atau abrasi."

**POIN PENTING:**  
- Mengombinasikan ambang batas statis NDVI dengan ambang dinamis selisih bulanan.
- Ambang penurunan tajam ditetapkan pada $\Delta\text{NDVI} \le -0,15$.
- Berfungsi sebagai sistem peringatan dini (*early warning system*) degradasi kanopi.

---

### PERTANYAAN 16
**PERTANYAAN DOSEN:**  
"Desa mana di Kecamatan Pasir Sakti yang memiliki persentase mangrove sehat tertinggi dan di mana lokasi mangrove kritis terkonsentrasi?"

**JAWABAN YANG DISARANKAN:**  
"Berdasarkan analisis per unit desa, Desa Labuhan Ratu memiliki persentase mangrove sehat tertinggi, yaitu mencapai 72,4% dari total mangrove di wilayahnya, didukung oleh kerapatan kanopi di sekitar kawasan restorasi muara Way Sekampung. Sebaliknya, konsentrasi mangrove kritis terluas berada di Desa Mulyo Sari dan Purworejo utara, di mana vegetasi mangrove berada di pematang tambak yang terfragmentasi dan terpapar langsung oleh hantaman gelombang laut."

**POIN PENTING:**  
- Persentase sehat tertinggi: Desa Labuhan Ratu (72,4%).
- Konsentrasi kritis tertinggi: Desa Mulyo Sari dan pesisir terbuka Purworejo.
- Berkolerasi langsung dengan keberadaan muara sedimentasi dan perlindungan pematang.

---

### PERTANYAAN 17
**PERTANYAAN DOSEN:**  
"Pada Peta P5 Anda menggunakan klasifikasi Natural Breaks 5 kelas yang dibekukan (*frozen breaks*). Apa maksudnya dan mengapa harus dibekukan?"

**JAWABAN YANG DISARANKAN:**  
"Maksud dari *frozen breaks* adalah interval kelas koroplet dihitung menggunakan algoritma Fisher-Jenks dari gabungan seluruh data bulan aktif pada awal pemodelan, kemudian batas angka kelas tersebut dikunci ke dalam file konfigurasi. Hal ini wajib dilakukan agar perbandingan visual antar-bulan pada peta P5 bersifat valid (*comparable*). Jika interval kelas dihitung ulang setiap bulan secara independen, maka warna hijau tua pada bulan Maret tidak akan memiliki arti persentase yang sama dengan warna hijau tua pada bulan September."

**POIN PENTING:**  
- Dihitung menggunakan algoritma Fisher-Jenks dari populasi seluruh bulan aktif.
- Batas kelas dikunci di `config.yaml` agar skala warna tetap konstan antar-waktu.
- Mencegah kesalahan interpretasi visual kartografis deret waktu (*time-series distortion*).

---

### PERTANYAAN 18
**PERTANYAAN DOSEN:**  
"Apa kelemahan utama dari metode penilaian kesehatan mangrove yang Anda gunakan saat ini?"

**JAWABAN YANG DISARANKAN:**  
"Kelemahan utamanya adalah ketiadaan data kalibrasi lapangan langsung (*ground truth biometric data*), seperti pengukuran *Leaf Area Index* (LAI) menggunakan instrumen Hemispherical Photography atau pengukuran kerapatan pohon per plot transek secara simultan saat satelit melintas. Oleh karena itu, peta P2 secara tegas kami beri status 'BELUM DIVALIDASI' dan ditujukan sebagai alat pandu awal (*screening tool*) untuk mengarahkan petugas survei ke lokasi-lokasi yang paling dicurigai mengalami penurunan tajuk."

**POIN PENTING:**  
- Belum tersedianya pengukuran biometrik lapangan langsung (LAI / kerapatan kanopi per plot).
- Peta P2 diposisikan secara jujur sebagai alat pemandu awal (*screening tool*).
- Menghindari klaim berlebihan atas validitas diagnosis tanpa data lapangan.

---

### PERTANYAAN 19
**PERTANYAAN DOSEN:**  
"Bagaimana cara membedakan antara penurunan NDVI akibat penebangan liar dengan penurunan akibat fenomena pasang air laut?"

**JAWABAN YANG DISARANKAN:**  
"Perbedaannya dapat diidentifikasi melalui pola temporal dan spasialnya. Penurunan NDVI akibat genangan pasang surut bersifat temporer dan serentak di sepanjang garis kontur intertidal rendah, serta nilainya akan kembali tinggi pada siklus surut bulan berikutnya. Sebaliknya, penurunan akibat penebangan liar atau konversi tambak bersifat permanen, berpola spasial geometris tegas sesuai petak tambak, dan tidak mengalami pemulihan nilai spektral pada bulan-bulan berikutnya kecuali dilakukan penanaman kembali."

**POIN PENTING:**  
- Pasang surut: Fluktuasi temporer, mengikuti kontur pantai intertidal rendah.
- Penebangan/konversi: Penurunan permanen, bentuk geometris petak tambak, tanpa *spectral recovery*.

---

# BAGIAN D: ANALISIS GARIS PANTAI DSAS

### PERTANYAAN 20
**PERTANYAAN DOSEN:**  
"Jelaskan apa itu metode DSAS, serta apa perbedaan antara metrik NSM dan EPR!"

**JAWABAN YANG DISARANKAN:**  
"DSAS atau *Digital Shoreline Analysis System* adalah metodologi standar yang dikembangkan oleh USGS untuk menghitung laju perubahan posisi garis pantai secara otomatis menggunakan transek tegak lurus dari garis dasar (*baseline*). Perbedaannya: **Net Shoreline Movement (NSM)** mengukur total pergeseran jarak fisik garis pantai dalam satuan meter antara posisi tertua dan terbaru:
$$\text{NSM} = D_{\text{terbaru}} - D_{\text{terlama}}$$
Sedangkan **End Point Rate (EPR)** mengukur laju rata-rata perubahan tahunan dengan membagi nilai NSM terhadap rentang waktu pengamatan:
$$\text{EPR} = \frac{\text{NSM}}{\Delta t}$$
Pada penelitian kami, rentang waktu pengamatan adalah $\Delta t = 5\text{ tahun}$ (periode 2021 hingga 2026)."

**POIN PENTING:**  
- DSAS: Standar USGS berbasis transek tegak lurus dari baseline pantai.
- NSM: Total jarak pergeseran garis pantai (meter).
- EPR: Laju tahunan pergeseran garis pantai (meter/tahun), yaitu $\text{NSM} / 5\text{ tahun}$.

**PERTANYAAN LANJUTAN:**  
"Berapa jumlah transek dan interval jarak yang Anda gunakan di pesisir Pasir Sakti?"

**JAWABAN LANJUTAN:**  
"Kami membangun 102 transek ortogonal sepanjang garis pantai pesisir timur Pasir Sakti sepanjang 10,24 kilometer dengan interval spasi 100 meter antar-transek dan panjang masing-masing transek 1.200 meter."

---

### PERTANYAAN 21
**PERTANYAAN DOSEN:**  
"Bagaimana hasil analisis garis pantai di Desa Labuhan Ratu dan Desa Mulyo Sari?"

**JAWABAN YANG DISARANKAN:**  
"Hasil analisis menunjukkan kontras dinamika pesisir yang nyata:
1. **Desa Labuhan Ratu (wilayah selatan muara):** Mengalami **AKRESI SEDIMEN PESAT** dengan nilai rata-rata EPR sebesar **$+3,59\text{ meter/tahun}$** pada 25 transek, atau penambahan daratan baru sekitar $+17,93\text{ meter}$ selama 5 tahun akibat pasokan sedimen Sungai Way Sekampung.
2. **Desa Mulyo Sari (wilayah utara):** Mengalami **ABRASI TINGGI** mendesak dengan nilai rata-rata EPR sebesar **$-3,23\text{ meter/tahun}$** pada 19 transek, dengan kemunduran garis pantai mencapai $-16,15\text{ meter}$ selama 5 tahun akibat pantai terbuka tanpa pelindung ombak."

**POIN PENTING:**  
- Labuhan Ratu: Akresi sedimen rata-rata $+3,59\text{ m/thn}$ (25 transek, total $+17,93\text{ m}$).
- Mulyo Sari: Abrasi tinggi rata-rata $-3,23\text{ m/thn}$ (19 transek, total kemunduran $-16,15\text{ m}$).
- Pola selaras dengan dinamika sedimentasi delta Way Sekampung dan hantaman gelombang.

---

### PERTANYAAN 22
**PERTANYAAN DOSEN:**  
"Mengapa terdapat 58 transek pada segmen tengah yang berstatus 'Belum Terverifikasi Lapangan' dengan nilai indikatif -0,50 m/tahun?"

**JAWABAN YANG DISARANKAN:**  
"58 transek tersebut berstatus belum terverifikasi karena adanya keterbatasan geometris pada dataset batas administrasi desa resmi BPS/BIG (HDX COD-AB). Poligon batas Desa Purworejo berhenti di pematang tambak darat dan memiliki celah jarak fisik sebesar 318 hingga 640 meter dari garis pantai acuan OSM, melebihi toleransi filter jarak spasial awal (150 meter). Nilai $-0,50\text{ m/tahun}$ adalah nilai dasar (*baseline fallback*) yang tidak kami manipulasi demi mempertahankan integritas data asli sebelum survei delineasi pasang surut definitif dilakukan."

**POIN PENTING:**  
- Batas administrasi desa BPS/BIG memiliki gap 318–640 m terhadap garis pantai OSM.
- Terjadi kegagalan asosiasi atribut spasial otomatis akibat jarak toleransi terlampaui.
- Nilai $-0,50\text{ m/thn}$ dipertahankan sebagai status indikatif tanpa rekayasa angka.

---

### PERTANYAAN 23
**PERTANYAAN DOSEN:**  
"Mengapa pada laporan dan layout P3 sebelumnya pernah tercantum angka -0,82 m/tahun untuk Desa Purworejo, dan mengapa angka tersebut tidak lagi digunakan?"

**JAWABAN YANG DISARANKAN:**  
"Angka $-0,82\text{ m/tahun}$ sebelumnya merupakan estimasi naratif draf awal yang merujuk pada pemodelan fungsi sinus lokal di script pembuat layout. Namun, pada audit Tahap 3 kami menemukan bahwa nilai tersebut tidak tercatat di dalam tabel atribut layer GPKG master, di mana 58 transek tersebut masih berlabel 'Luar Pasir Sakti' dengan nilai $-0,50\text{ m/tahun}$. Sesuai aturan etika penelitian pada Tahap 4, kami menolak memaksakan angka $-0,82\text{ m/tahun}$ ke dalam layer data tanpa adanya pengukuran empiris, dan memperbaiki teks layout P3 agar secara jujur menyatakan statusnya sebagai indikatif/belum terverifikasi."

**POIN PENTING:**  
- $-0,82\text{ m/thn}$ adalah draf teks model teoritis yang tidak tersimpan di atribut GPKG.
- Diperbaiki pada Tahap 4 demi menghilangkan inkonsistensi antara teks peta dan basis data.
- Menjunjung tinggi transparansi ilmiah tanpa memaksakan angka fiktif ke dalam layer spasial.

---

### PERTANYAAN 24
**PERTANYAAN DOSEN:**  
"Mengapa Anda tidak menggunakan buffer 500 meter saja secara otomatis agar seluruh 58 transek tersebut otomatis masuk ke Desa Purworejo?"

**JAWABAN YANG DISARANKAN:**  
"Kami tidak menerapkan buffer 500 meter otomatis karena secara spasial hal tersebut tidak valid dan menyesatkan. Berdasarkan audit rentang lintang $Y$ UTM, dari 58 transek tersebut, hanya 33 transek (ID 36 hingga 68) yang benar-benar berhadapan dengan koridor pesisir Purworejo. Sebanyak 25 transek lainnya berhadapan dengan koridor Desa Mulyo Sari di utara (12 transek), Desa Labuhan Ratu di selatan (6 transek), serta desa tetangga. Jika kami melakukan buffer 500 meter secara seragam, transek milik segmen desa lain akan secara keliru dipaksakan menjadi milik Purworejo."

**POIN PENTING:**  
- Buffer 500m seragam melanggar batas lintang koridor desa pesisir.
- Hanya 33 dari 58 transek yang secara fisik berhadapan dengan Purworejo.
- Menghindari kekeliruan penetapan wilayah kewenangan kelompok tani antardesa.

---

### PERTANYAAN 25
**PERTANYAAN DOSEN:**  
"Data apa yang secara riil Anda butuhkan jika ingin menghitung nilai EPR empiris murni di lapangan?"

**JAWABAN YANG DISARANKAN:**  
"Untuk menghitung EPR empiris murni tanpa pemodelan matematis, kami membutuhkan minimal dua layer vektor garis pantai historis bertanggal berbeda, misalnya garis pantai tahun 2021 dan tahun 2026, yang didelineasi dari citra satelit pada fase pasang surut astronomis yang sama (*water-level tidal coordination*) menggunakan indeks MNDWI. Pada repositori saat ini, yang tersedia hanyalah satu garis pantai acuan OSM, sehingga penghitungan pergeseran garis pantai empiris belum dapat dilakukan secara mandiri tanpa sumber garis pantai multitemporal tersebut."

**POIN PENTING:**  
- Dibutuhkan minimal 2 vektor garis pantai multitemporal (2021 dan 2026).
- Ekstraksi garis air harus terkoreksi fase pasang surut astronomis yang identik.
- Ketiadaan data historis 2021 diakui secara jujur sebagai limitasi input saat ini.

---

# BAGIAN E: ANALISIS PRIORITAS REHABILITASI MENGGUNAKAN AHP

### PERTANYAAN 26
**PERTANYAAN DOSEN:**  
"Jelaskan prinsip kerja Analytical Hierarchy Process (AHP) dan mengapa Anda memilih metode ini untuk penentuan prioritas tanam!"

**JAWABAN YANG DISARANKAN:**  
"AHP yang dikembangkan oleh Thomas Saaty adalah metode pengambilan keputusan multikriteria (*Multi-Criteria Decision Making*) yang menyusun struktur hierarki keputusan dan menentukan bobot relatif setiap kriteria melalui perbandingan berpasangan (*pairwise comparison matrix*). Kami memilih AHP karena penentuan lokasi rehabilitasi mangrove melibatkan faktor ekologis, fisik oseanografi, dan operasional manusia yang memiliki tingkat kepentingan berbeda. AHP memiliki keunggulan pengujian konsistensi logis pengambil keputusan melalui Rasio Konsistensi (*Consistency Ratio* / CR), sehingga pembobotan tidak bersifat subjektif murni."

**POIN PENTING:**  
- AHP menyusun hierarki keputusan dan pembobotan berbasis matriks perbandingan berpasangan.
- Mengakomodasi kriteria majemuk: vegetasi, oseanografi pantai, topografi, dan manusia.
- Memiliki parameter uji keandalan logis matematis (*Consistency Ratio*).

---

### PERTANYAAN 27
**PERTANYAAN DOSEN:**  
"Sebutkan 6 kriteria spasial yang Anda gunakan dalam AHP beserta bobot hasil perhitungannya!"

**JAWABAN YANG DISARANKAN:**  
"Berdasarkan perhitungan Principal Eigenvector dari matriks Saaty $6 \times 6$, diperoleh 6 bobot kriteria prioritas:
1. **$K_1$ (Kondisi Kesehatan Tajuk NDVI):** **$28,78\%$** (prioritas pada kanopi kritis).
2. **$K_2$ (Ancaman Abrasi Garis Pantai EPR):** **$28,78\%$** (prioritas pada pantai tererosi aktif).
3. **$K_3$ (Kedekatan dengan Garis Pantai Terabrasi):** **$17,04\%$** (buffer sabuk hijau penahan ombak).
4. **$K_4$ (Kedekatan dengan Muara Way Sekampung):** **$9,78\%$** (kondisi hidrologi payau dan sedimen).
5. **$K_5$ (Elevasi Topografi Pasang Surut DEM):** **$9,78\%$** (zona intertidal 0–1,5 meter).
6. **$K_6$ (Aksesibilitas Jalan & Posko KTH):** **$5,85\%$** (kelayakan mobilisasi bibit regu tanam)."

**POIN PENTING:**  
- $K_1$ Kesehatan Tajuk ($28,78\%$) dan $K_2$ Abrasi EPR ($28,78\%$) sebagai pilar penentu utama.
- $K_3$ Jarak Pantai Terabrasi ($17,04\%$) sebagai penahan gelombang pertama.
- $K_4$ Muara ($9,78\%$), $K_5$ Elevasi DEM ($9,78\%$), dan $K_6$ Akses Jalan ($5,85\%$).

---

### PERTANYAAN 28
**PERTANYAAN DOSEN:**  
"Berapa nilai Consistency Ratio (CR) yang Anda peroleh dan bagaimana interpretasi matematisnya?"

**JAWABAN YANG DISARANKAN:**  
"Nilai Consistency Ratio (CR) yang kami peroleh adalah **$0,0065$**. Nilai ini diperoleh dari $\lambda_{\text{max}} = 6,0402$, Indeks Konsistensi $CI = \frac{6,0402 - 6}{5} = 0,0080$, dan Random Index ($RI$) Saaty untuk $n = 6$ sebesar $1,24$. Karena nilai $CR = 0,0065$ jauh lebih kecil dari ambang batas toleransi maksimum $0,10$ ($CR \le 10\%$), maka matriks perbandingan berpasangan kriteria yang kami susun dinyatakan **sangat konsisten dan valid secara matematis**."

**POIN PENTING:**  
- $\lambda_{\text{max}} = 6,0402$; $CI = 0,0080$; $RI = 1,24$.
- $CR = 0,0065$ (atau $0,65\%$).
- Terbukti konsisten karena memenuhi syarat mutlak Saaty ($CR \le 0,10$).

**PERTANYAAN LANJUTAN:**  
"Apakah jika nilai CR di bawah 0,10 secara otomatis membuktikan bahwa lokasi yang dipilih benar-benar cocok secara ekologis di lapangan?"

**JAWABAN LANJUTAN:**  
"Tidak secara otomatis, Bapak/Ibu. Nilai CR di bawah 0,10 membuktikan konsistensi logika matematis pengambil keputusan saat membandingkan kriteria, bukan validitas ekologis absolut di lapangan. Untuk memastikan kecocokan ekologis, kriteria input harus diuji sensitivitasnya terhadap dinamika salinitas, tipe substrat lumpur, dan verifikasi kelangsungan hidup bibit secara nyata."

---

### PERTANYAAN 29
**PERTANYAAN DOSEN:**  
"Sebutkan hasil pembagian zona prioritas rehabilitasi dan kebutuhan bibit di Kecamatan Pasir Sakti!"

**JAWABAN YANG DISARANKAN:**  
"Berdasarkan analisis *weighted overlay* terhadap 964 grid sel (964 hektar) di sabuk pesisir Pasir Sakti, diperoleh alokasi zona prioritas:
1. **Prioritas TINGGI (Skor ≥ 0,65):** seluas **269 hektar** (269 grid) dengan kebutuhan bibit **1.195.436 batang** (kerapatan penuh $4.444\text{ bibit/ha}$).
2. **Prioritas SEDANG (0,40 ≤ Skor < 0,65):** seluas **676 hektar** (676 grid) dengan kebutuhan bibit **1.502.072 batang** ($50\%$ pengkayaan = $2.222\text{ bibit/ha}$).
3. **Prioritas RENDAH (Skor < 0,40):** seluas **19 hektar** (19 grid) dengan alokasi **0 batang** (cukup proteksi alami).
Total estimasi kebutuhan bibit mencapai **2.697.508 batang**."

**POIN PENTING:**  
- Tinggi: 269 ha (1.195.436 bibit) – prioritas aksi tanam darurat (dominan di Mulyo Sari).
- Sedang: 676 ha (1.502.072 bibit) – zona pengkayaan kanopi dan pematang tambak.
- Rendah: 19 ha (0 bibit) – kawasan akresi atau kanopi sehat yang cukup diproteksi.
- Total: 964 ha dan 2.697.508 batang bibit.

---

### PERTANYAAN 30
**PERTANYAAN DOSEN:**  
"Apakah angka 2.697.508 batang bibit tersebut harus disediakan dan ditanam seluruhnya di lahan tambak Pasir Sakti?"

**JAWABAN YANG DISARANKAN:**  
"Tidak, Bapak/Ibu. Angka 2.697.508 batang adalah **estimasi batas atas (*upper bound*) berbasis luasan kotor** dengan asumsi penanaman monokultur penuh ($4.444\text{ bibit/ha}$ jarak tanam $1,5\text{ m} \times 1,5\text{ m}$). Di pesisir Pasir Sakti, sebagian besar lahan adalah tambak budidaya aktif. Pada tambak aktif, penanaman tidak boleh menutupi seluruh badan air budidaya, melainkan menerapkan sistem *silvofishery* (tumpang sari tambak-mangrove) yang hanya menanami pematang dan tanggul pelindung dengan kapasitas efektif 20% hingga 30% luasan (sekitar 800–1.200 bibit/ha). Catatan teknis ini telah kami cantumkan resmi pada dokumen dan WebGIS."

**POIN PENTING:**  
- Angka 2,69 juta bibit adalah estimasi teoritis luasan kotor (*upper bound*).
- Tambak aktif wajib menerapkan sistem *silvofishery* (tanggul pematang $20\%-30\%$ kapasitas).
- Rencana Kerja KTH harus menyesuaikan ketersediaan pematang nyata di lapangan.

---

# BAGIAN F: ARSITEKTUR DAN IMPLEMENTASI WEBGIS

### PERTANYAAN 31
**PERTANYAAN DOSEN:**  
"Jelaskan arsitektur teknologi yang Anda gunakan untuk membangun sistem WebGIS ini!"

**JAWABAN YANG DISARANKAN:**  
"Sistem WebGIS SI-PPEM dibangun dengan arsitektur *lightweight client-side* berbasis standar web modern:
1. **Frontend Peta:** Menggunakan library **Leaflet.js 1.9.4** untuk visualisasi spasial interaktif multi-layer yang responsif dan ringan.
2. **Frontend Analitik & Grafik:** Menggunakan **Chart.js 4.4.1** untuk merender grafik tren bulanan kesehatan dan dinamika pantai secara dinamis.
3. **Format Pertukaran Data Spasial:** Menggunakan format **GeoJSON standar (WGS 84 / EPSG:4326)** yang diekstrak langsung dari GeoPackage master.
4. **Penyimpanan Metrik Statistik:** Menggunakan file **`statistik_dashboard.json`** sebagai penyedia data terpusat (*single source of truth*) yang diikat secara asinkron (*AJAX fetch*) oleh `app.js`."

**POIN PENTING:**  
- Leaflet.js 1.9.4 untuk visualisasi peta interaktif.
- Chart.js 4.4.1 untuk dashboard analitik tren bulanan.
- GeoJSON (EPSG:4326) dan JSON terpusat untuk komunikasi data ringan tanpa backend server berat.

---

### PERTANYAAN 32
**PERTANYAAN DOSEN:**  
"Bagaimana Anda menangani perbedaan sistem referensi spasial antara QGIS (EPSG:32748) dan WebGIS Leaflet (EPSG:4326 / EPSG:3857)?"

**JAWABAN YANG DISARANKAN:**  
"Pada lingkungan pengolahan data master di QGIS dan script Python, kami menggunakan proyeksi **UTM Zone 48S (EPSG:32748)** karena merupakan sistem koordinat terproyeksi berbasis meter yang akurat untuk mengukur panjang transek pantai, luas grid 1 hektar, dan jarak buffer tanpa distorsi skala. Ketika mengekspor data ke WebGIS, skrip kami mentransformasikan koordinat layer vektor tersebut ke dalam sistem geografis derajat **WGS 84 (EPSG:4326)** dalam format GeoJSON. Leaflet secara otomatis mereproyeksikan data GeoJSON tersebut ke proyeksi layar Web Mercator (EPSG:3857) untuk disandingkan dengan peta dasar Esri dan OpenStreetMap."

**POIN PENTING:**  
- Analisis spasial & metrik luas: EPSG:32748 (UTM 48S) untuk menjamin akurasi meter.
- Distribusi Web: EPSG:4326 (WGS 84 derajat geografis) sesuai standar format GeoJSON.
- Tampilan peramban: EPSG:3857 (Web Mercator) oleh library Leaflet.

---

### PERTANYAAN 33
**PERTANYAAN DOSEN:**  
"Jelaskan struktur menu dan fungsionalitas antarmuka aplikasi WebGIS SI-PPEM yang Anda buat!"

**JAWABAN YANG DISARANKAN:**  
"Aplikasi WebGIS SI-PPEM dirancang ke dalam 5 tab navigasi terpadu:
- **Tab 1 (Beranda):** Menyajikan ringkasan eksekutif wilayah kajian, kartu metrik baseline September 2026 ($89,09\%$ valid), dan grafik tren bulanan.
- **Tab 2 (Peta Interaktif):** Peta utama dengan kontrol multi-layer (tutupan mangrove, transek EPR, grid AHP, dan posko KTH).
- **Tab 3 (Simulasi AHP):** Modul interaktif di mana pengguna dapat menggeser *slider* bobot 6 kriteria untuk melihat perubahan skor prioritas secara *real-time*.
- **Tab 4 (Metrik Bulanan):** Analitik deret waktu kesehatan bulanan beserta catatan kualitas citra.
- **Tab 5 (KTH & Prioritas):** Profil kelompok tani hutan, rincian alokasi bibit per desa, dan katalog unduhan peta cetak 300 DPI."

**POIN PENTING:**  
- 5 Tab fungsional: Beranda, Peta Interaktif, Simulator AHP, Metrik Bulanan, dan Profil KTH.
- Integrasi analitik grafik, peta interaktif, dan simulator interaktif.
- Dilengkapi katalog unduh dokumen teknis dan peta cetak resolusi tinggi.

---

### PERTANYAAN 34
**PERTANYAAN DOSEN:**  
"Bagaimana mekanisme sinkronisasi data spasial GeoJSON dengan angka-angka pada grafik dan kartu dashboard?"

**JAWABAN YANG DISARANKAN:**  
"Sinkronisasi data dikelola secara terpusat melalui arsitektur berbasis API JSON internal pada file `webgis/data/statistik_dashboard.json`. Pada saat aplikasi dimuat, file `app.js` melakukan pemanggilan asinkron (*fetch*) terhadap data JSON tersebut untuk mengisi elemen innerHTML kartu metrik Beranda dan parameter grafik Chart.js di `charts.js`. Pada saat yang sama, layer GeoJSON yang dimuat di `map.js` membaca properti fitur yang sama (seperti `skor_dss_ahp` dan `kebutuhan_bibit`), sehingga angka yang muncul pada popup klik fitur peta persis sama dengan angka pada tabel dan kartu statistik dashboard."

**POIN PENTING:**  
- Arsitektur *single source of truth* melalui `statistik_dashboard.json`.
- Pengikatan data dinamis via `app.js` ke grafik Chart.js dan popup Leaflet.
- Menjamin tidak ada perbedaan angka antara statistik teks, tabel, dan peta.

---

# BAGIAN G: PENGUJIAN DAN KETERBATASAN PENELITIAN

### PERTANYAAN 35
**PERTANYAAN DOSEN:**  
"Pengujian sistem apa saja yang Anda lakukan untuk memastikan WebGIS dan data spasial bebas dari kesalahan (*error*)?"

**JAWABAN YANG DISARANKAN:**  
"Kami membangun skrip pengujian otomatis komprehensif pada `scripts/test_webgis_assets.py` yang mengevaluasi lima aspek kritis:
1. Validasi struktur sintaksis dan kelengkapan 7 bulan data pada `statistik_dashboard.json`.
2. Validasi integritas geometri dan keterbacaan 11 berkas GeoJSON di folder `webgis/data/`.
3. Verifikasi konsistensi label status indikatif posko KTH pada kode sumber JavaScript dan HTML.
4. Pengecekan keberadaan kotak peringatan metodologis (*warning box*) di antarmuka web.
5. Konfirmasi integritas raster di mana seluruh 7 file NDVI standardized terbukti lengkap dan utuh.
Seluruh 5 pengujian tersebut telah dijalankan dan lulus 100%."

**POIN PENTING:**  
- Pengujian otomatis terstruktur via `test_webgis_assets.py`.
- Meliputi validasi JSON, GeoJSON, label antarmuka, dan keberadaan aset peta.
- Lulus 100% pada seluruh modul uji sistem.

---

### PERTANYAAN 36
**PERTANYAAN DOSEN:**  
"Bagaimana Anda membuktikan bahwa selama proses perbaikan kartografi Anda tidak mengubah data raster secara diam-diam?"

**JAWABAN YANG DISARANKAN:**  
"Kami membuktikannya melalui pengujian integritas kriptografis hash SHA-256. Sebelum perbaikan Tahap 4 dilakukan, kami mencatat nilai *checksum* SHA-256 dari seluruh 20 berkas raster ke dalam file `backup_tahap4/raster_hashes_before.json`. Setelah perbaikan layout dan naskah selesai, skrip `verify_raster_hashes.py` membandingkan ulang seluruh nilai hash tersebut. Hasil pengujian membuktikan bahwa seluruh berkas raster memiliki nilai ukuran byte dan hash SHA-256 yang **100% identik**, sehingga terbukti secara matematis bahwa tidak ada satu byte pun piksel raster yang diubah."

**POIN PENTING:**  
- Verifikasi *checksum* SHA-256 pada 20 file raster sebelum dan sesudah perbaikan.
- Terbukti 100% identik hingga tingkat byte data.
- Menjamin transparansi dan kepatuhan mutlak terhadap batasan penugasan.

---

### PERTANYAAN 37
**PERTANYAAN DOSEN:**  
"Sebutkan tiga keterbatasan terbesar (*major limitations*) dari penelitian ini yang harus diketahui penguji!"

**JAWABAN YANG DISARANKAN:**  
"Tiga keterbatasan utama penelitian kami adalah:
1. **Ketiadaan Validasi Lapangan Biometrik:** Indeks NDVI belum dikalibrasi dengan pengukuran LAI atau ground truth kesehatan fisiologis pohon secara langsung.
2. **Ketiadaan Delineasi Garis Pantai Historis Empiris:** Analisis laju abrasi DSAS belum menggunakan dua vektor garis pantai empiris terkoreksi pasang surut, sehingga 58 transek segmen tengah berstatus indikatif/belum terverifikasi.
3. **Koordinat Posko KTH Masih Indikatif Literatur:** Posisi 3 KTH belum diukur langsung menggunakan GPS receiver geodetik di lapangan."

**POIN PENTING:**  
- Belum ada kalibrasi biometrik LAI lapangan untuk NDVI.
- Belum ada delineasi garis pantai satelit multitemporal empiris untuk DSAS.
- Koordinat KTH masih berupa estimasi literatur (*indicative markers*).

---

### PERTANYAAN 38
**PERTANYAAN DOSEN:**  
"Jika Anda diberikan kesempatan melanjutkan penelitian ini ke jenjang magister atau proyek implementasi riil, apa rencana pengembangan Anda?"

**JAWABAN YANG DISARANKAN:**  
"Rencana pengembangan prioritas kami terbagi menjadi tiga langkah:
1. **Survei Lapangan Terpadu:** Melakukan pengukuran GPS tracking koordinat batas KTH definitif serta pengukuran plot biomassa dan LAI mangrove menggunakan Hemispherical Photography.
2. **Penyusunan Garis Pantai Pasang Surut Empiris:** Mengunduh citra historis Landsat/Sentinel 2016, 2021, dan 2026, lalu mengekstrak garis air pada elevasi pasang surut astronomis terkoordinasi (Tidal Datum Coordination) untuk menghasilkan nilai EPR empiris murni.
3. **Peningkatan WebGIS:** Mengembangkan fitur pelaporan partisipatif masyarakat (*Citizen Science / WebGIS Crowdsourcing*) agar anggota KTH dapat mengunggah foto geotag penanaman bibit secara mandiri melalui telepon pintar."

**POIN PENTING:**  
- Survei GPS definitif KTH dan kalibrasi LAI lapangan.
- Ekstraksi garis pantai multitemporal empiris terkoreksi pasang surut.
- Fitur pelaporan partisipatif mobile (*Crowdsourced Mobile GIS*).

---

# BAGIAN KHUSUS: 10 PERTANYAAN JEBAKAN (*TRAP QUESTIONS*)

Bagian ini memuat pertanyaan paling kritis yang sering menjebak mahasiswa hingga menjadi defensif atau mengarang jawaban. Pelajari strategi jawabannya secara tenang, objektif, dan ilmiah.

---

### JEBAKAN 01
**PERTANYAAN PENGUJI:**  
*"Di peta Anda terdapat 56,01 hektar mangrove kritis (50,2%). Berarti separuh hutan mangrove Pasir Sakti sudah mati dan rusak total, benar begitu?"*

**STRATEGI & JAWABAN MAHASISWA:**  
*(Jangan mengiyakan! Pertahankan konsep canopy density proxy secara tenang)*  
"Kurang tepat jika disimpulkan pohonnya mati total, Bapak/Ibu. Nilai NDVI < 0,35 yang kami klasifikasikan sebagai 'Kritis' mencerminkan proksi kerapatan tajuk spektral (*canopy density proxy*), bukan kematian patologis pohon. Berdasarkan analisis geografis, area tersebut didominasi oleh mangrove jarang di pematang tambak yang daunnya terfragmentasi atau mengalami genangan air pasang surut saat satelit melintas, di mana air menyerap inframerah dekat. Klasifikasi kritis ini kami tetapkan sebagai penanda zona prioritas pemeriksaan lapangan dan pengayaan bibit, bukan vonis kepunahan tegakan."

---

### JEBAKAN 02
**PERTANYAAN PENGUJI:**  
*"Seluruh hasil analisis NDVI bulanan Anda dari Maret sampai September sudah tervalidasi di lapangan?"*

**STRATEGI & JAWABAN MAHASISWA:**  
*(Jawab jujur, jangan berdalih telah melakukan validasi jika belum)*  
"Belum tervalidasi secara fisik di lapangan, Bapak/Ibu. Kami menyatakan secara transparan di dalam dokumen laporan dan antarmuka WebGIS bahwa status data bulanan berstatus 'BELUM DIVALIDASI LAPANGAN'. Validasi yang telah kami lakukan pada tahap ini adalah validasi konsistensi radiometrik internal, penyaringan awan SCL, dan audit rentang nilai piksel di mana bulan September 2026 ditetapkan sebagai baseline awal yang paling stabil ($89,09\%$ valid). Kalibrasi biometrik pohon di lapangan menjadi agenda tindak lanjut penelitian kami."

---

### JEBAKAN 03
**PERTANYAAN PENGUJI:**  
*"Mengapa hanya September 2026 yang Anda jadikan baseline? Bukankah itu berarti Anda memilih-milih data (*cherry-picking*) yang bagus saja?"*

**STRATEGI & JAWABAN MAHASISWA:**  
*(Jelaskan prinsip radiometrik penginderaan jauh, tolak tuduhan cherry-picking)*  
"Penetapan September 2026 bukan *cherry-picking*, melainkan kepatuhan terhadap kaidah radiometrik penginderaan jauh satelit optik. Pada pemantauan wilayah pesisir tropis basah, citra bulan Maret hingga Mei 2026 mengalami kontaminasi tutupan awan kumulus berat, dengan cakupan bebas awan hanya $14,8\% - 21,2\%$. Memaksakan data yang tertutup awan sebagai baseline justru merupakan kesalahan ilmiah yang fatal. Bulan September 2026 memiliki cakupan bebas awan 100,0% dengan 89,09% piksel berada dalam rentang spektral alami, sehingga menjadikannya satu-satunya scene yang memenuhi syarat kualitas sebagai baseline referensi awal."

---

### JEBAKAN 04
**PERTANYAAN PENGUJI:**  
*"Apakah nilai EPR -0,50 m/tahun pada 58 transek tengah itu benar-benar hasil pengukuran nyata pergeseran pantai di lapangan?"*

**STRATEGI & JAWABAN MAHASISWA:**  
*(Jawab jujur, jelaskan status indikatif)*  
"Bukan merupakan pengukuran pergeseran fisik empiris di lapangan, Bapak/Ibu. Nilai $-0,50\text{ m/tahun}$ adalah nilai dasar (*baseline fallback*) yang dihasilkan oleh algoritma ketika terjadi ketidaksesuaian jarak batas administrasi desa COD-AB terhadap garis pantai OSM. Sesuai etika ilmiah pada Tahap 4, kami secara tegas menolak mengarang angka baru atau memaksakan nilai perkiraan, dan memilih mencatatnya secara transparan di peta P3 dan WebGIS sebagai transek berstatus 'Belum Terverifikasi Lapangan'."

---

### JEBAKAN 05
**PERTANYAAN PENGUJI:**  
*"Mengapa 58 transek tersebut tidak langsung saja Anda anggap sebagai milik Desa Purworejo, kan lokasinya berada di tengah-tengah?"*

**STRATEGI & JAWABAN MAHASISWA:**  
*(Tunjukkan bukti spasial lintang koordinat)*  
"Kami tidak dapat langsung menganggapnya milik Desa Purworejo karena secara analisis koordinat spasial hal tersebut keliru. Dari 58 transek tersebut, hanya 33 transek (ID 36 hingga 68) yang berhadapan langsung dengan bentang lintang Desa Purworejo. Sebanyak 25 transek lainnya secara geografis berada pada koridor lintang Desa Mulyo Sari di utara dan Desa Labuhan Ratu di selatan. Jika kami mengklaim semuanya milik Purworejo, batas kewenangan pengelolaan kelompok tani antardesa akan menjadi tumpang tindih dan keliru."

---

### JEBAKAN 06
**PERTANYAAN PENGUJI:**  
*"Rasio Konsistensi (CR) AHP Anda sangat bagus, 0,0065. Apakah itu membuktikan bahwa pembobotan kriteria Anda 100% benar dan tidak ada subjektivitas?"*

**STRATEGI & JAWABAN MAHASISWA:**  
*(Bedakan konsistensi matematis dengan kebenaran ekologis)*  
"Nilai $CR = 0,0065$ membuktikan bahwa matriks perbandingan berpasangan yang kami susun konsisten secara logika matematis menurut teori Saaty ($CR \le 0,10$), namun tidak menghilangkan subjektivitas pakar secara mutlak. Bobot kriteria yang kami tetapkan mencerminkan preferensi perlindungan pesisir di Pasir Sakti yang menempatkan ancaman abrasi dan degradasi tajuk sebagai pilar utama ($28,78\%$). Untuk menguji kekokohan model, kami telah melakukan analisis sensitivitas pada empat skenario bobot berbeda, dan hasilnya Desa Mulyo Sari secara konsisten selalu terpilih sebagai zona prioritas tinggi utama."

---

### JEBAKAN 07
**PERTANYAAN PENGUJI:**  
*"Apakah 2.697.508 bibit itu benar-benar harus dibeli dan ditanam oleh pemerintah daerah di Pasir Sakti?"*

**STRATEGI & JAWABAN MAHASISWA:**  
*(Jelaskan konsep estimasi luasan brutto vs silvofishery)*  
"Tidak, Bapak/Ibu. Angka 2,69 juta bibit adalah estimasi teoritis kapasitas ruang kotor berdasarkan rumus standar kehutanan ($4.444\text{ bibit/ha}$). Di lapangan nyata, sebagian besar lahan tambak di Pasir Sakti merupakan tambak budidaya aktif. Penanaman pada tambak aktif hanya dilakukan pada tanggul atau pematang (*silvofishery*) dengan daya tampung efektif 20% hingga 30% dari luas total (sekitar 800–1.200 bibit/ha). Angka estimasi kami berfungsi sebagai batas atas alokasi anggaran, yang wajib disesuaikan dengan ketersediaan pematang nyata saat penyusunan Rencana Kerja Tahunan (RKT) KTH."

---

### JEBAKAN 08
**PERTANYAAN PENGUJI:**  
*"Titik posko KTH di peta WebGIS Anda akurat tidak? Jangan-jangan itu titik fiktif yang Anda pasang sembarangan?"*

**STRATEGI & JAWABAN MAHASISWA:**  
*(Tunjukkan rujukan literatur dan badge disclaimer)*  
"Titik posko KTH tersebut bukan titik fiktif tanpa dasar, melainkan titik indikatif yang kami peroleh dari literatur ilmiah terdahulu, yaitu penelitian Safe'i et al. (2020), Kusuma et al. (2022), dan Angelina et al. (2025) mengenai aktivitas KPHL Muara Sekampung di Desa Labuhan Ratu, Purworejo, dan Mulyo Sari. Namun, kami secara jujur menyatakan pada antarmuka peta dan popup marker bahwa status koordinat tersebut adalah 'Indikatif Berdasarkan Literatur — Menunggu Verifikasi GPS Lapangan'."

---

### JEBAKAN 09
**PERTANYAAN PENGUJI:**  
*"Apa kelemahan paling fatal dari penelitian skripsi/tugas akhir Anda ini?"*

**STRATEGI & JAWABAN MAHASISWA:**  
*(Jawab dengan rendah hati, ilmiah, dan solutif)*  
"Kelemahan paling mendasar dari penelitian kami adalah ketergantungan pada data penginderaan jauh optik pasif yang sangat rentan terhadap gangguan awan tropis dan pasang surut, serta belum tersedianya data kalibrasi biometrik pohon langsung di lapangan. Kami menyadari sepenuhnya bahwa WebGIS ini berada pada tataran sistem pemantauan dan pendukung keputusan berbasis data makro, sehingga rekomendasinya harus selalu dipadukan dengan verifikasi lapangan sebelum tindakan penanaman fisik dieksekusi."

---

### JEBAKAN 10
**PERTANYAAN PENGUJI:**  
*"Jika hasil AHP Anda menunjukkan suatu lokasi berstatus Prioritas Tinggi, tetapi pemilik tambak menolak lahannya ditanami mangrove, sistem Anda bisa apa?"*

**STRATEGI & JAWABAN MAHASISWA:**  
*(Tunjukkan pemahaman aspek sosial-kelembagaan)*  
"Sistem kami adalah Decision Support System (DSS) yang memberikan rekomendasi biofisik dan kerentanan lingkungan, bukan instrumen eksekusi hukum. Jika terjadi penolakan pemilik tambak, data WebGIS ini justru dapat digunakan oleh penyuluh kehutanan KPHL sebagai media edukasi spasial untuk memperlihatkan laju abrasi pantai di depan tambaknya. Selain itu, sistem memfasilitasi pendekatan *silvofishery*, di mana mangrove ditanam di pematang tanpa mengganggu produktivitas tambak ikan/udang pemilik lahan."

---

# BAGIAN H: NASKAH SIMULASI PRESENTASI SIDANG (TOTAL 8 MENIT)

Gunakan naskah ini sebagai panduan latihan membaca presentasi di depan dewan penguji. Naskah telah ditakar sesuai durasi waktu ideal sidang akademik.

---

### 1. Pembukaan Sidang (Durasi: ~1 Menit)
> *"Selamat pagi/siang, Yang Terhormat Bapak/Ibu Ketua Dewan Penguji, Bapak/Ibu Sekretaris, serta Bapak/Ibu Dosen Penguji dan Pembimbing.*  
> 
> *Puji syukur ke hadirat Tuhan Yang Maha Esa, perkenankan saya pada hari ini mempresentasikan tugas akhir saya yang berjudul:*  
> **'Pemantauan Bulanan Kesehatan Mangrove dan Prioritas Lokasi Tanam untuk Kelompok Tani Hutan di Kecamatan Pasir Sakti, Kabupaten Lampung Timur Berbasis WebGIS.'**  
> 
> *Penelitian ini dilatarbelakangi oleh pentingnya ekosistem mangrove di pesisir Pasir Sakti sebagai sabuk hijau pelindung dari ancaman abrasi laut, serta kebutuhan akan sistem informasi spasial yang mampu memantau kesehatan kanopi secara berkala dan memandu prioritas penanaman bibit bagi Kelompok Tani Hutan secara objektif."*

---

### 2. Permasalahan Penelitian (Durasi: ~1 Menit)
> *"Bapak/Ibu Dewan Penguji,*  
> *Pesisir Kecamatan Pasir Sakti menghadapi permasalahan dinamika pesisir yang sangat kontras. Di bagian selatan, muara Way Sekampung mengalami sedimentasi pesat, sementara di bagian utara, pesisir Desa Mulyo Sari mengalami abrasi aktif yang mengikis tambak masyarakat.*  
> 
> *Permasalahan utama yang kami temukan adalah program rehabilitasi mangrove selama ini sering mengalami kegagalan karena penentuan lokasi tanam masih bersifat subjektif dan tidak berbasis analisis kerentanan tapak. Selain itu, monitoring berkala pasca-tanam sulit dilakukan oleh instansi terkait karena mahalnya biaya survei lapangan. Oleh karena itu, dibutuhkan sebuah platform terintegrasi berbasis WebGIS yang mampu memantau dinamika tajuk bulanan dan menetapkan prioritas lokasi tanam berbasis sains spasial."*

---

### 3. Metodologi Penelitian (Durasi: ~2 Menit)
> *"Untuk menjawab tantangan tersebut, metodologi penelitian kami mengintegrasikan tiga pilar utama:*  
> 
> *Pertama, **Pemantauan Kesehatan Tajuk Mangrove Bulanan** menggunakan citra Sentinel-2 L2A resolusi 10 meter periode Maret hingga September 2026. Kami menerapkan masker awan Scene Classification Layer (SCL) serta algoritma degradasi tren bulanan untuk mengklasifikasikan kesehatan tajuk ke dalam kategori Sehat, Waspada, dan Kritis di dalam masker mangrove ESA WorldCover 2021.*  
> 
> *Kedua, **Analisis Dinamika Garis Pantai** menggunakan metode Digital Shoreline Analysis System (DSAS) standar USGS, dengan mengukur Net Shoreline Movement (NSM) dan End Point Rate (EPR) pada 102 transek ortogonal sepanjang 10,24 km garis pantai.*  
> 
> *Ketiga, **Sistem Pendukung Keputusan AHP Saaty** berbasis unit grid sel 1 hektar sebanyak 964 grid, yang mengombinasikan 6 kriteria spasial: kesehatan tajuk, laju abrasi pantai, jarak ke garis pantai terabrasi, kedekatan muara, elevasi pasang surut DEM, dan aksesibilitas jalan bagi KTH.*  
> 
> *Seluruh pemrosesan spasial ini dikemas ke dalam antarmuka WebGIS interaktif menggunakan Leaflet.js, Chart.js, dan standar pertukaran GeoJSON."*

---

### 4. Hasil-Hasil Utama Penelitian (Durasi: ~2 Menit)
> *"Bapak/Ibu Penguji, perkenankan saya menyampaikan temuan-temuan kunci dari penelitian ini:*  
> 
> *1. **Baseline Kesehatan Mangrove September 2026:** Dari total 111,68 hektar mangrove Pasir Sakti, terpetakan kategori Sehat seluas 54,69 hektar (49,0%), Waspada 0,98 hektar (0,9%), dan Kritis 56,01 hektar (50,2%). Kategori kritis ini mencerminkan kerapatan tajuk yang jarang di pematang tambak yang membutuhkan tindakan rehabilitasi.*  
> 
> *2. **Dinamika Garis Pantai DSAS:** Desa Labuhan Ratu terbukti mengalami akresi sedimen pesat rata-rata +3,59 meter/tahun pada 25 transek. Sebaliknya, Desa Mulyo Sari mengalami abrasi aktif rata-rata -3,23 meter/tahun pada 19 transek dengan kemunduran daratan hingga 16,15 meter.*  
> 
> *3. **Pemodelan Keputusan AHP:** Matriks perbandingan berpasangan Saaty yang kami susun terbukti sangat konsisten dengan nilai Consistency Ratio (CR) sebesar 0,0065, jauh di bawah ambang toleransi 0,10. Dari 964 grid sel terkaji, dialokasikan:*  
> *- **Prioritas TINGGI:** 269 hektar dengan kebutuhan bibit 1.195.436 batang, terkonsentrasi di pesisir terabrasi Mulyo Sari.*  
> *- **Prioritas SEDANG:** 676 hektar dengan kebutuhan bibit 1.502.072 batang.*  
> *- **Prioritas RENDAH:** 19 hektar yang cukup diproteksi secara alami.*  
> *Total kebutuhan bibit diestimasi sebesar 2.697.508 batang."*

---

### 5. Demonstrasi Sistem WebGIS SI-PPEM (Durasi: ~1 Menit)
> *"Seluruh luaran spasial tersebut telah terintegrasi penuh ke dalam sistem WebGIS SI-PPEM yang terdiri dari 5 tab navigasi utama.*  
> *Pada Tab Peta Interaktif, pengguna dapat menampilkan layer kesehatan tajuk, transek abrasi, dan grid prioritas AHP secara simultan.*  
> *Pada Tab Simulator AHP, pengguna dapat menguji sensitivitas bobot kriteria secara real-time.*  
> *Seluruh data metrik dashboard terhubung secara asinkron dengan file JSON terpusat, sehingga angka pada kartu dashboard, grafik analitik, dan popup peta terjamin sinkron 100%."*

---

### 6. Keterbatasan Penelitian (Durasi: ~1 Menit)
> *"Dengan kerendahan hati, kami juga menyampaikan tiga keterbatasan penelitian ini:*  
> *Pertama, nilai NDVI yang disajikan merupakan proksi kerapatan tajuk spektral dan belum divalidasi dengan pengukuran biometrik patologi biologis pohon secara langsung.*  
> *Kedua, sebanyak 58 transek garis pantai segmen tengah berstatus belum terverifikasi lapangan akibat batas poligon administrasi darat berjarak 300–600 meter dari garis pantai acuan.*  
> *Ketiga, angka kebutuhan bibit merupakan estimasi batas atas luasan kotor yang di lapangan wajib disesuaikan dengan kapasitas pematang sistem silvofishery tambak aktif."*

---

### 7. Penutup Sidang (Durasi: ~30 Detik)
> *"Sebagai kesimpulan, sistem pemantauan dan WebGIS SI-PPEM ini telah terbukti secara ilmiah mampu memetakan kerentanan kanopi mangrove dan memberikan arahan prioritas rehabilitasi berbasis bukti yang siap dimanfaatkan oleh KPHL dan Kelompok Tani Hutan di Kecamatan Pasir Sakti.*  
> 
> *Demikian presentasi dari saya. Segala masukan, koreksi, dan arahan dari Bapak/Ibu Dewan Penguji sangat kami harapkan guna penyempurnaan karya ilmiah ini. Terima kasih."*

---

# BAGIAN I: LEMBAR RINGKASAN HAFALAN CEPAT (*ONE-PAGE DEFENSE CHEAT SHEET*)

Gunakan lembar ringkasan ini tepat sebelum melangkah masuk ke ruang ujian sidang.

```
===================================================================================================
               LEMBAR HAFALAN CEPAT (CHEAT SHEET) UJIAN SIDANG SKRIPSI / TUGAS AKHIR
===================================================================================================

1. IDENTITAS PENELITIAN
   - Judul        : Pemantauan Bulanan Kesehatan Mangrove dan Prioritas Lokasi Tanam untuk
                    Kelompok Tani Hutan di Kecamatan Pasir Sakti, Lampung Timur Berbasis WebGIS.
   - Lokasi       : Kecamatan Pasir Sakti, Kabupaten Lampung Timur, Provinsi Lampung (8 Desa).
   - Mitra KTH    : KTH Muara Jaya (Labuhan Ratu), KTH Purworejo Asri, KTH Pesisir Mulyo.
   - Periode Data : Maret – September 2026 (7 Bulan Sentinel-2 L2A).
   - Proyeksi Peta: EPSG:32748 (UTM Zone 48S meter) untuk analisis; EPSG:4326/3857 untuk WebGIS.

2. PARAMETER KESEHATAN MANGROVE (BASELINE SEPTEMBER 2026)
   - Luas Total   : 111,68 ha (11.168 piksel 10x10 meter dari masker ESA WorldCover 2021).
   - Kategori     :
     * SEHAT   (NDVI >= 0,55)     : 54,69 ha (48,97% ~ 49,0%) -> Dominan di Labuhan Ratu (72,4%).
     * WASPADA (0,35 <= NDVI < 0,55): 0,98 ha (0,88% ~ 0,9%).
     * KRITIS  (NDVI < 0,35)      : 56,01 ha (50,15% ~ 50,2%) -> Proksi tajuk jarang / genangan air.
   - Catatan Kunci: NDVI = Proksi kerapatan tajuk spektral (canopy density proxy), BUKAN pohon mati!

3. DINAMIKA GARIS PANTAI (DSAS EPR 2021–2026)
   - Panjang Pantai: 10,24 km (102 transek ortogonal @ 100 meter, panjang 1.200 meter).
   - Labuhan Ratu : +3,59 m/tahun (25 transek) -> AKRESI SEDIMEN pesat (delta Way Sekampung).
   - Mulyo Sari   : -3,23 m/tahun (19 transek) -> ABRASI TINGGI mendesak (mundur 16,15 m / 5 thn).
   - Segmen Tengah: 58 transek (nilai indikatif -0,50 m/thn) -> Status BELUM TERVERIFIKASI
                    (Gap batas administrasi darat 300–600 meter dari garis pantai OSM).

4. PRIORITAS REHABILITASI (DSS AHP SAATY)
   - Grid Analisis: 964 grid sel reguler ukuran 100m x 100m (1,00 ha/grid).
   - Consistency  : CR = 0,0065 <= 0,10 (SANGAT KONSISTEN & VALID SECARA MATEMATIS).
   - Bobot 6 Kriteria:
     * K1 Kesehatan Tajuk NDVI  : 28,78%    * K4 Jarak Muara Sekampung : 9,78%
     * K2 Ancaman Abrasi EPR    : 28,78%    * K5 Elevasi DEM Pasang Surut: 9,78%
     * K3 Jarak Pantai Terabrasi: 17,04%    * K6 Aksesibilitas Jalan KTH: 5,85%
   - Alokasi Prioritas & Kebutuhan Bibit (4.444 bibit/ha):
     * TINGGI (Skor >= 0,65) : 269 ha (Bibit: 1.195.436 batang) -> Dominan di pesisir Mulyo Sari.
     * SEDANG (0,40 s.d 0,65): 676 ha (Bibit: 1.502.072 batang) -> Pematang Purworejo & Labuhan Ratu.
     * RENDAH (Skor < 0,40)  : 19 ha  (Bibit: 0 batang / proteksi alami).
     * TOTAL KEBUTUHAN       : 964 ha dan 2.697.508 batang bibit (ESTIMASI BATAS ATAS).
   - Catatan Kunci: Pada tambak aktif berlaku SILVOFISHERY (kapasitas tanggul 20%–30% luas).

5. ARSITEKTUR WEBGIS & UJI KUALITAS
   - Framework    : Leaflet.js 1.9.4, Chart.js 4.4.1, HTML5/CSS/Vanilla JS, GeoJSON.
   - Peta Cetak   : 7 Layout A4 Landscape diekspor pada resolusi 300 DPI murni (3507 x 2480 px).
   - Integritas   : Hash SHA-256 seluruh 20 raster terbukti 100% identik (Zero Modification).
   - Uji Sistem   : 5/5 pengujian pada test_webgis_assets.py lulus 100%.
===================================================================================================
```

---
*Modul panduan ini disusun sebagai instrumen resmi persiapan sidang akademik proyek SIG Mangrove Pasir Sakti. Kuasai materi ini dengan baik, jawablah setiap pertanyaan dengan tenang, ilmiah, dan berintegritas tinggi.*
