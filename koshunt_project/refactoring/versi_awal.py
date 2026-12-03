import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from koshunt.models import Kos  # noqa: E402
from koshunt.services import merge_sort  # noqa: E402


# --- Poin 1 (awal): satu fungsi sorting per kolom, memakai Bubble Sort O(n^2) ---
def bubble_sort_harga(data):
    """Urutkan menaik berdasarkan harga dengan Bubble Sort."""
    data = list(data)
    for i in range(len(data)):
        for j in range(len(data) - i - 1):
            if data[j].harga > data[j + 1].harga:
                data[j], data[j + 1] = data[j + 1], data[j]
    return data


def bubble_sort_jarak(data):
    """Duplikat hampir identik, hanya beda kolom (kode berulang)."""
    data = list(data)
    for i in range(len(data)):
        for j in range(len(data) - i - 1):
            if data[j].jarak_km > data[j + 1].jarak_km:
                data[j], data[j + 1] = data[j + 1], data[j]
    return data


# --- Poin 2 (awal): satu fungsi pencarian per kolom, loop berulang ---
def cari_nama(data, kata):
    hasil = []
    for k in data:
        if kata.lower() in k.nama.lower():
            hasil.append(k)
    return hasil


def cari_alamat(data, kata):
    hasil = []
    for k in data:
        if kata.lower() in k.alamat.lower():
            hasil.append(k)
    return hasil


# --- Poin 3 (awal): validasi dicampur di dalam fungsi tambah, tanpa raise ---
def tambah_awal(data, nama, harga):
    """Contoh gaya awal: validasi 'diam-diam' dengan return False (tanpa pesan)."""
    if nama == "" or int(harga) <= 0:
        return False
    data.append(Kos("K000", nama, "-", "Putra", int(harga), 0.0, "", "Tersedia"))
    return True


# --- Poin 4 (awal): file dibuka/ditutup manual, tanpa try/except ---
def simpan_awal(path, data):
    f = open(path, "w")
    f.write("id_kos,nama,harga\n")
    for k in data:
        f.write(f"{k.id_kos},{k.nama},{k.harga}\n")
    f.close()  # bila terjadi error sebelum baris ini, file tidak tertutup


if __name__ == "__main__":
    import random
    contoh = [Kos(f"K{i}", f"Kos {i}", "X", "Putra", random.randint(300000, 2000000), 1.0, "", "Tersedia")
              for i in range(2000)]
    t = time.perf_counter(); a = bubble_sort_harga(contoh); t_bubble = time.perf_counter() - t
    t = time.perf_counter(); b = merge_sort(contoh, key=lambda k: k.harga); t_merge = time.perf_counter() - t
    print(f"Hasil sama : {[k.harga for k in a] == [k.harga for k in b]}")
    print(f"Bubble Sort: {t_bubble:.4f} detik (2000 data)")
    print(f"Merge Sort : {t_merge:.4f} detik (2000 data)")
