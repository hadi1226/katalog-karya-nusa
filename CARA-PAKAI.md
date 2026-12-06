# Cara Pakai Katalog Karya Nusa Elektronik

## Isi folder

| File / folder | Gunanya |
|---|---|
| `index.html` | Halaman katalog. Tidak perlu diubah. |
| `produk.csv` | Daftar produk. Edit di Excel. |
| `foto/` | Tempat semua foto produk. |

## Mengubah harga, stok, dan produk (lewat Google Sheets) ⭐

Data katalog sekarang diambil dari Google Spreadsheet **"Katalog Karya Nusa"** (tab **Produk**)
di Google Drive akun toko. Cukup ubah isinya dari aplikasi Google Spreadsheet di HP:

- **Katalog** langsung memakai data terbaru setiap kali dibuka (beberapa detik setelah disimpan).
- **Halaman untuk Google** (`p/`, `k/`, `sitemap.xml`) dan cadangan `produk.csv` diperbarui otomatis
  oleh GitHub setiap 3 jam (lihat `.github/workflows/perbarui-dari-sheet.yml`). Bisa juga dijalankan
  segera: GitHub → tab **Actions** → *Perbarui katalog dari Google Sheets* → **Run workflow**.
- Spreadsheet harus tetap dibagikan **"Siapa saja yang memiliki link" sebagai Pelihat**.
  Jangan ubah nama kolom di baris pertama, dan jangan memindahkan tab **Produk**.
- Bila Google Sheets tidak bisa dibaca, katalog otomatis memakai `produk.csv` (data terakhir).
- Pengaman: bila jumlah produk di Sheets tiba-tiba turun lebih dari separuh, pembaruan otomatis
  dibatalkan (agar katalog tidak ikut kosong karena baris terhapus tidak sengaja).
- **Foto produk baru** tetap perlu diunggah ke folder `foto/` (kirim ke pengelola website).

ID spreadsheet tersimpan di `index.html` (`SHEET_ID`) dan `alat/buat-halaman.py` (`SHEET_ID`).

### Produk tambahan dari pengelola website (`produk-tambahan.csv`)

Produk yang ditambahkan pengelola website (tanpa mengubah Google Sheets) disimpan di `produk-tambahan.csv`
dengan kolom yang sama. Katalog dan halaman Google menggabungkannya otomatis: diletakkan di antara produk
sejenis sesuai harga. **Bila produk dengan nama yang sama juga ada di Google Sheets, data Sheets yang dipakai**
(tidak dobel) — jadi produk tambahan boleh dipindahkan ke Sheets kapan saja agar harganya bisa diubah dari HP.

## Menambah atau mengubah produk tanpa Google Sheets (cara lama)

1. Buka `produk.csv` di Excel.
2. Tambah satu baris di bawah produk terakhir. Isi kolomnya:

   | Kolom | Contoh | Catatan |
   |---|---|---|
   | nama | Kulkas 2 Pintu 300 Liter | Wajib. Baris tanpa nama dilewati. |
   | merek | LG | |
   | kategori | Kulkas | Tulis persis sama dengan produk lain di kategori itu. Kategori baru (misalnya "Dispenser") otomatis muncul sebagai tombol filter. |
   | jenis | Top Loading | Muncul sebagai tab setelah kategori dipilih (mis. 1/2 PK, 1 PK untuk AC; 2 Tabung, 1 Tabung Top, 1 Tabung Front untuk mesin cuci). Tulis persis sama untuk produk sejenis. Urutan tab mengikuti urutan baris. Boleh dikosongkan. |
   | harga | 4250000 | Angka saja, tanpa titik dan tanpa "Rp". Kosongkan untuk menampilkan "Hubungi kami". |
   | harga_normal | 4600000 | Untuk promo: isi harga sebelum diskon. Bila lebih besar dari `harga`, katalog menampilkan harga coret, label "-8%", dan "Hemat Rp …". Kosongkan bila tidak promo. |
   | foto | kulkas-lg-300.jpg | Nama file foto di folder `foto/`. |
   | keterangan | No frost - hemat listrik | Sebaiknya tanpa tanda koma. |
   | stok | 3 | Isi **0** untuk menampilkan label "Stok habis". |
   | spesifikasi | Ukuran: 1 PK \| Tipe: Inverter \| Daya listrik: 655 W | Tampil sebagai tabel saat produk diklik. Format `Nama: isi`, dipisah tanda **\|**. Boleh dikosongkan. |
   | kelebihan | Turbo Cool: Sejuk dalam 5 menit \| Wide Voltage: Stabil di 160–242 V | Tampil sebagai daftar kelebihan saat produk diklik. Format `Judul: penjelasan`, dipisah tanda **\|**. Boleh dikosongkan. |

3. Simpan dengan **File → Save**. Kalau Excel bertanya soal format, pilih **Keep Current Format / Yes**.
   Jika memakai **Save As**, pilih jenis **CSV UTF-8 (Comma delimited) (*.csv)**.
4. Urutan baris di Excel = urutan tampil di katalog (bila pengunjung tidak memilih urutan harga).

Untuk menghapus produk, hapus barisnya. Untuk menandai stok habis, ubah stok jadi `0`.

## Menambah foto

1. Siapkan foto produk, sebaiknya **persegi (1:1)**, latar putih, lebar sekitar **600–800 piksel**.
   Ukuran file kecil (di bawah 150 KB) supaya cepat dibuka di HP. Foto dari kamera HP bisa diperkecil
   dulu, misalnya dengan situs squoosh.app.
2. Beri nama file **huruf kecil, tanpa spasi**, pakai tanda hubung. Contoh: `kulkas-lg-300.jpg`.
3. Taruh di folder `foto/`.
4. Tulis nama file yang **persis sama** (termasuk `.jpg` / `.png`) di kolom `foto` pada `produk.csv`.

Kalau fotonya belum ada atau namanya salah ketik, katalog otomatis menampilkan gambar "Foto belum tersedia".

### Contoh nama foto yang sudah dipakai

Semua foto AC sudah ada di folder `foto/`, dengan pola `ac-merek-model.jpg`, misalnya
`ac-gree-gwc-09f5s.jpg` atau `ac-midea-msft-05crn8.jpg`. Ikuti pola yang sama untuk produk baru,
misalnya `kompor-rinnai-ri-522c.jpg`.

## Melihat hasilnya di komputer

Kalau `index.html` dibuka dengan klik dua kali, browser melarang halaman membaca `produk.csv`.
Halaman akan menampilkan tombol **"Pilih file produk.csv"**. Klik tombol itu dan pilih file
`produk.csv` untuk melihat pratinjau. Foto tetap tampil dari folder `foto/`.

Supaya terbaca otomatis seperti di website sungguhan, jalankan perintah ini di dalam folder katalog:

```
python -m http.server 8080
```

lalu buka `http://localhost:8080` di browser.

## Menaruh katalog di internet

Unggah **seluruh isi folder** (`index.html`, `produk.csv`, dan folder `foto/`) ke hosting statis,
misalnya Netlify (cukup seret folder ke app.netlify.com/drop), GitHub Pages, atau hosting milik toko.
Setiap kali `produk.csv` atau foto berubah, unggah ulang file yang berubah itu.

## Mengganti nomor WhatsApp atau nama toko

Buka `index.html` dengan Notepad, cari bagian `Pengaturan toko`, lalu ubah `NOMOR_WA`
(format 62…, tanpa tanda + dan tanpa 0 di depan).

## Mengganti alamat, link Google Maps, atau jam buka

Masih di bagian `Pengaturan toko` pada `index.html`:

- `ALAMAT`: alamat yang tampil di kartu "Kunjungi toko kami".
- `LINK_MAPS`: link dari Google Maps (buka lokasi toko → **Bagikan** → **Salin link**), tempel di antara tanda kutip.
  Bila dikosongkan, tombol "Petunjuk arah" mencari alamat di Google Maps.
- `JAM_BUKA`: jam buka per hari, `0` = Minggu, `1` = Senin, … `6` = Sabtu. Tulis jam dengan titik, misalnya
  `["08.00", "18.00"]`. Untuk hari libur tulis `null`, misalnya `0: null`.

Status "Buka sekarang" / "Tutup" di bagian atas katalog dihitung otomatis dengan waktu Pontianak (WIB).

## Halaman untuk Google (daftar harga per produk & kategori)

Folder `p/` (satu halaman per produk), `k/` (satu halaman per kategori), `sitemap.xml`, dan `halaman.css`
dibuat otomatis dari `produk.csv` supaya katalog bisa ditemukan di pencarian Google, dan supaya link produk
yang dibagikan di WhatsApp menampilkan foto produknya. **Jangan diedit langsung.**

Setiap kali `produk.csv` berubah (harga, produk baru, dll.), buat ulang halamannya dengan perintah ini
di dalam folder katalog, lalu unggah semua file yang berubah:

```
python3 alat/buat-halaman.py
```
