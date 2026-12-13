# Program SPK ARAS — Pemilihan Laptop Mahasiswa Informatika

Sistem pendukung keputusan berbasis web menggunakan **Streamlit** dan metode
**Additive Ratio Assessment (ARAS)**. Studi kasus: pemilihan laptop untuk
mahasiswa Informatika untuk coding dasar–menengah, budget maksimal Rp10 juta.
Pool kandidat dari video DKID "Rekomendasi Laptop 7-10 Jutaan PALING Worth It
2026!" (https://youtu.be/EsQm09-UwW0); standar kebutuhan coding mengikuti
video DKID coding lama. Data awal adalah snapshot resmi 13 Desember 2026
(`../LIST LAPTOP & SPESIFIKASI.txt`).

## Cara menjalankan

Prasyarat: Python 3.9 atau lebih baru.

```bash
# masuk ke folder ini, lalu buat dan aktifkan virtual environment
python -m venv .venv

# Windows (PowerShell/CMD):
.venv\Scripts\activate

# Linux/macOS:
source .venv/bin/activate

# pasang dependensi
pip install -r requirements.txt

# jalankan aplikasi
streamlit run app.py
```

Aplikasi akan terbuka di browser (biasanya `http://localhost:8501`).
Untuk menghentikan, tekan `Ctrl+C` di terminal.

## Halaman aplikasi

Program disusun ringkas menjadi **3 menu utama** di sidebar:

1. **Dashboard & Hasil** — ringkasan studi kasus, jumlah alternatif/kriteria, total bobot, peringkat pemenang beserta alasan keunggulannya, tabel urutan `Si`/`Ki`, dan grafik utility degree (`Ki`).
2. **Data Laptop & Kriteria** — terbagi menjadi 2 tab:
   - **Data Laptop & Penilaian**: tabel matriks yang bisa diedit langsung (termasuk harga), form **Tambah Laptop Baru**, hapus laptop, dan tombol reset ke snapshot resmi 13 Desember 2026. Satuan: Harga (Rp), Core (core), Thread (thread), RAM (GB), Storage (GB), Baterai (Wh).
   - **Kriteria & Bobot**: ubah kriteria, sifat Benefit/Cost, dan bobot (total wajib 100%). Bobot final kelompok: Harga (Cost) 25%, Core (Benefit) 10%, Thread (Benefit) 10%, RAM (Benefit) 20%, Storage (Benefit) 15%, Baterai (Benefit) 20%.
3. **Perhitungan ARAS** — matriks X, alternatif optimal A0, normalisasi, matriks terbobot, serta nilai Si, S0, dan Ki.

## Rumus ARAS yang dipakai

1. A0: Benefit = nilai terbesar; Cost = nilai terkecil pada setiap kriteria.
2. Normalisasi: Benefit = nilai / A0; Cost = A0 / nilai.
3. Nilai terbobot = nilai normalisasi × bobot kriteria.
4. Si = jumlah nilai terbobot tiap alternatif; S0 = jumlah untuk A0.
5. Ki = Si / S0. Ki terbesar adalah peringkat 1.

Implementasi rumus ada di `aras.py` (fungsi `hitung_aras`) dan dapat diuji
terpisah dari Streamlit.

## Catatan data

Data awal di program adalah **snapshot resmi 13 Desember 2026** (sumber per
sel dan konflik sumbernya dicatat di `../LIST LAPTOP & SPESIFIKASI.txt`).

**Data bersifat dinamis dan persisten.** Laptop baru dapat ditambahkan
beserta harga dan speknya dari menu **Data Laptop & Kriteria** (tab *Data Laptop & Penilaian*), nilai/bobot dapat diubah, dan laptop dapat dihapus — semua perubahan
**tersimpan otomatis ke `data_spk.json`** di folder program ini dan termuat
kembali saat program dijalankan berikutnya. Tombol reset pada menu yang sama
mengembalikan data ke snapshot 6 laptop 13 Desember 2026. File
`data_spk.json` adalah data berjalan program (bukan dokumen laporan);
untuk keperluan laporan final, ekspor nilai matriksnya ke perhitungan
manual seperti sebelumnya.

- spek (core, thread, RAM, storage, baterai Wh) dari halaman spek resmi brand untuk
  SKU persis yang dievaluasi; harga (C1) dari listing
  retailer/marketplace pada tanggal akses yang sama — harga marketplace
  volatile dan beberapa listing berstatus sold out (tetap mencantumkan harga);
- hasil program dari matriks ini sama dengan perhitungan manual di
  `../Hasil-Hitungan-Manual-ARAS.txt` (peringkat 1: Advan Workplus Heritage (8/512),
  Ki=0,844523; peringkat 2: Axioo Hype 5 AMD X6, Ki=0,822901 — sensitif
  terhadap harga snapshot dan prioritas bobot RAM/baterai, lihat catatan di file
  hitungan manual);
- Koreksi dari video: Advan Heritage resmi Ryzen 5 7535HS (bukan Ryzen 7),
  Acer resmi Aspire Go 14 AG14-72P-571C (bukan "Swift 3");
- ambil screenshot tiap halaman program untuk bagian Hasil dan Pembahasan,
  laporan, dan bahan presentasi.

## Struktur folder

```text
Program_SPK_ARAS_Laptop/
├── app.py             # aplikasi Streamlit (3 menu utama)
├── aras.py            # fungsi perhitungan ARAS murni
├── requirements.txt   # dependensi Python
├── data_spk.json      # data berjalan (kriteria, alternatif, matriks, spek)
└── README.md          # panduan ini
```
