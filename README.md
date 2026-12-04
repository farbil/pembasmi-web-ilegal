# Tool pembasmi judi

Dua tool dalam satu menu terminal:

- `tools2_carijudi` mengumpulkan kandidat domain (blocklist publik atau pencarian Bing).
- `tools_cekjudi` memeriksa satu atau banyak domain, lalu menilai indikasinya.

## Jalankan

```powershell
cd tool_pembasmi_judi
python menu.py
```

Kebutuhan: Python 3.10+. Untuk pemeriksaan, `httpx` dan `beautifulsoup4` (menu
menawarkan pemasangan otomatis). Render JavaScript memerlukan Chrome.

## Alur

1. **Cek domain**: tempel domain atau URL, satu per baris, baris kosong untuk selesai.
2. **Cek dari file**: satu domain per baris.
3. **Cari website, simpan ke TXT**: kata kunci dikirim ke Bing, hasil disimpan ke
   file TXT yang kamu tentukan (default `kandidat-YYYY-MM-DD.txt`).
4. **Perbarui blocklist**: unduh ulang daftar rujukan publik.
5. **Cari, simpan ke TXT, lalu cek**: pencarian disimpan dulu, lalu ditanya mau
   langsung diperiksa atau tidak.

Setelah pemeriksaan, ringkasan menampilkan jumlah per verdict dan 15 domain
dengan skor tertinggi. Hasil lengkap tersimpan sebagai CSV.

## Keputusan desain

- **Warna**: merah penanda terindikasi atau diblokir, kuning penanda perlu dicek
  manual, hijau penanda bersih, abu-abu untuk keterangan. Setiap warna selalu
  didampingi teks verdict, jadi informasi tidak bergantung pada warna saja.
- **Kontras**: semua warna memakai palet 256 dengan rasio minimal 4.5:1. Merah
  memakai dua varian karena tidak ada satu merah yang lolos di latar terang dan
  gelap sekaligus. Terminal gelap memakai merah terang, terminal terang memakai
  merah tua.
- **Tema**: deteksi otomatis lewat `COLORFGBG`. Bisa dipaksa dengan
  `set MENU_TEMA=terang` atau `set MENU_TEMA=gelap`.
- **Urutan menu**: dari yang paling sering dipakai (cek domain) ke yang paling
  jarang (perbarui blocklist). Alur lengkap ditaruh terakhir karena menggabungkan
  dua langkah.
- **Default**: workers 8 dan jeda 0.4 detik dipilih sebagai kompromi kecepatan dan
  kesopanan terhadap server target. Blocklist dipakai otomatis kalau file tersedia.
- **Lebar**: garis judul dan kolom tabel mengikuti lebar terminal, minimal 48
  karakter. Domain panjang dipotong dengan `...`.
- **State**: ada pesan untuk domain kosong, file tidak ditemukan, kandidat kosong,
  kegagalan pip, dan folder CSV yang belum ada.

## Batas

Skor adalah triase, bukan bukti. Situs dengan proteksi bot bisa gagal dibaca.
Keputusan hukum tetap di otoritas.
