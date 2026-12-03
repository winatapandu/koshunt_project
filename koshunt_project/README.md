# KosHunt - Pencari & Pengelola Data Kos Sekitar Kampus

Aplikasi desktop Python (Tkinter) untuk mencari, memfilter, mengurutkan, dan
mengelola data kos-kosan. Data disimpan permanen di `data/kos.csv`.

## Cara Menjalankan
```
python main.py                                   # jalankan aplikasi
python -m unittest discover -s tests -t . -v     # jalankan unit test
```
Butuh Python 3.8+ (Tkinter sudah bawaan di Windows/macOS; di Linux: `sudo apt install python3-tk`).

## Struktur Project
```
koshunt_project/
├── main.py              # titik masuk aplikasi
├── data/kos.csv         # data permanen (15 data awal)
├── koshunt/             # package utama
│   ├── models.py        # class Kos
│   ├── validasi.py      # validasi input (raise ValueError)
│   ├── storage.py       # class KosStorage (CSV, with open)
│   ├── services.py      # class KosService, merge_sort, linear/binary search
│   └── ui.py            # class KosHuntApp & FormKos (Tkinter)
├── refactoring/versi_awal.py  # kode SEBELUM refactoring (bukti tabel E3)
└── tests/test_koshunt.py  # unittest (2 class, 13 fungsi uji)
```

## Pemetaan ke Ketentuan Tugas
| Ketentuan | Letak di Kode |
|---|---|
| A1 Antarmuka (menu, tombol) | `ui.py` -> `_buat_menu`, `_buat_toolbar` |
| A2 Tabular data | `ui.py` -> `_buat_tabel` (ttk.Treeview) + `data/kos.csv` |
| B1 Searching | `services.py` -> `linear_search` (kata kunci), `binary_search_id` (ID) |
| B2 Sorting | `services.py` -> `merge_sort` (+ klik judul kolom di tabel) |
| C File handling | `storage.py` -> `with open` mode `'x'`, `'r'`, `'w'`, `'a'` |
| D1 Class, `*args`, `**kwargs`, lambda | Class: `Kos`, `KosStorage`, `KosService`, `KosHuntApp`, `FormKos`; `*args`: `hitung_total`, `linear_search`; `**kwargs`: `validasi_kos`, `KosService.filter`, `tambah`; lambda: key sorting |
| D2 Modularitas | 5 modul di package `koshunt/` + `main.py` |
| D4 Dokumentasi | docstring & komentar di setiap class/fungsi |
| E1 Error handling | `try/except` di `storage.muat`; `raise ValueError` di `validasi.py`; `assert` di `KosService.urutkan` |
| E2 Unit testing | `tests/test_koshunt.py` |
| E3 Tabel refactoring | di bawah |

## Tabel Refactoring Kode
Kode versi awal (sebelum refactoring) tersimpan nyata di `refactoring/versi_awal.py`,
sedangkan versi perbaikannya ada di package `koshunt/`.
Jalankan `python refactoring/versi_awal.py` untuk membuktikan perbandingannya.

| No | Sebelum (`refactoring/versi_awal.py`) | Sesudah (`koshunt/`) | Manfaat / Bukti |
|---|---|---|---|
| 1 **(Sorting)** | `bubble_sort_harga` dan `bubble_sort_jarak`: Bubble Sort `O(n^2)`, satu fungsi per kolom (kode duplikat) | `merge_sort(data, key, reverse)` di `services.py`: `O(n log n)`, kolom dipilih lewat `lambda` | Pada 2000 data: Bubble Sort ±0,14 detik vs Merge Sort ±0,003 detik, hasil identik (diuji di `test_merge_sort_sama_hasilnya_dengan_bubble_sort_versi_awal`) |
| 2 **(Searching)** | `cari_nama` dan `cari_alamat`: loop `for`+`if` berulang per kolom | `linear_search(data, keyword, *fields)` memakai `*args` dan `any()`; cari ID memakai `binary_search_id` `O(log n)` | Satu fungsi untuk semua kolom, pencarian ID lebih efisien |
| 3 | `tambah_awal`: validasi digabung di fungsi tambah, gagal hanya `return False` tanpa alasan | `validasi_kos(**data)` di `validasi.py` dengan `raise ValueError` berpesan jelas | Aturan terpusat, UI bisa menampilkan alasan error, mudah diuji tanpa UI |
| 4 | `simpan_awal`: `open()` + `close()` manual, tanpa `try/except` | `KosStorage` memakai `with open` dan `try/except` (`FileNotFoundError`, `csv.Error`, baris corrupt dilewati) | File selalu tertutup, aplikasi tidak crash saat file hilang/rusak |
| 5 | String "Putra", "Penuh", dan nama kolom ditulis berulang (magic string) | Konstanta `TIPE_VALID`, `STATUS_VALID`, `KOLOM`, `KOLOM_URUT` | Mengurangi typo, perubahan cukup di satu tempat |
| 6 | Semua logika dalam satu file | Dipisah menjadi `models`, `validasi`, `storage`, `services`, `ui` | Kode rapi, mudah dites dan dipelihara |
