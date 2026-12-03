import csv
import os
from .models import Kos, KOLOM


class KosStorage:
    """Mengelola pembacaan & penulisan file CSV data kos."""

    def __init__(self, path):
        """path: lokasi file CSV, contoh 'data/kos.csv'."""
        self.path = path

    def buat_file_awal(self):
        """Buat file CSV baru berisi header saja (mode 'x').

        Mengembalikan True jika file baru dibuat, False jika sudah ada.
        """
        folder = os.path.dirname(self.path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        try:
            with open(self.path, "x", newline="", encoding="utf-8") as f:
                csv.DictWriter(f, fieldnames=KOLOM).writeheader()
            return True
        except FileExistsError:
            return False

    def muat(self):
        """Baca seluruh data dari CSV (mode 'r').

        Return: tuple (daftar_kos, jumlah_baris_rusak).
        - File hilang  -> dibuat ulang otomatis, hasil list kosong.
        - Baris rusak  -> dilewati dan dihitung, aplikasi tidak crash.
        """
        hasil, rusak = [], 0
        try:
            with open(self.path, "r", newline="", encoding="utf-8") as f:
                for baris in csv.DictReader(f):
                    try:
                        hasil.append(Kos.from_dict(baris))
                    except (ValueError, KeyError, TypeError):
                        rusak += 1  # baris corrupt: lewati saja
        except FileNotFoundError:
            self.buat_file_awal()
        except (csv.Error, UnicodeDecodeError):
            rusak += 1  # seluruh file tidak terbaca
        return hasil, rusak

    def simpan_semua(self, daftar_kos):
        """Tulis ulang seluruh data ke CSV (mode 'w')."""
        folder = os.path.dirname(self.path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(self.path, "w", newline="", encoding="utf-8") as f:
            penulis = csv.DictWriter(f, fieldnames=KOLOM)
            penulis.writeheader()
            for kos in daftar_kos:
                penulis.writerow(kos.to_dict())

    def tambah_baris(self, kos):
        """Tambahkan satu data di akhir file (mode 'a')."""
        self.buat_file_awal()  # pastikan file & header ada
        with open(self.path, "a", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=KOLOM).writerow(kos.to_dict())
