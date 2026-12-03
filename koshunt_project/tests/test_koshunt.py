import os
import tempfile
import unittest
from koshunt.models import Kos
from koshunt.storage import KosStorage
from koshunt.services import (KosService, merge_sort, linear_search,
                              binary_search_id, hitung_total, hitung_rata_rata)
from koshunt.validasi import validasi_kos


def kos_contoh(id_kos, nama, harga, jarak, tipe="Putra", fasilitas="WiFi", status="Tersedia"):
    """Helper pembuat objek Kos untuk pengujian."""
    return Kos(id_kos, nama, "Rajabasa", tipe, harga, jarak, fasilitas, status)


class TestPengolahanData(unittest.TestCase):
    """Menguji service, sorting, searching, validasi, dan storage."""

    def setUp(self):
        """Siapkan folder sementara + service berisi 4 data contoh."""
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "kos_uji.csv")
        self.service = KosService(KosStorage(self.path))
        self.service.data = [
            kos_contoh("K001", "Kos Mawar", 700000, 1.0, "Putri", "WiFi;AC"),
            kos_contoh("K002", "Kos Bang Jali", 450000, 2.5, "Putra", "Kasur"),
            kos_contoh("K003", "Kos Cendana", 900000, 0.5, "Campur", "WiFi;AC;Kasur", "Penuh"),
            kos_contoh("K004", "Kos Anggrek", 600000, 1.8, "Putri", "WiFi"),
        ]

    def tearDown(self):
        self.folder.cleanup()

    # --- sorting ---
    def test_merge_sort_harga_menaik_dan_menurun(self):
        naik = [k.harga for k in self.service.urutkan("harga")]
        turun = [k.harga for k in self.service.urutkan("harga", menurun=True)]
        self.assertEqual(naik, [450000, 600000, 700000, 900000])
        self.assertEqual(turun, [900000, 700000, 600000, 450000])

    def test_merge_sort_stabil_dan_tidak_mengubah_list_asli(self):
        data = [(1, "a"), (0, "b"), (1, "c"), (0, "d")]
        hasil = merge_sort(data, key=lambda x: x[0])
        self.assertEqual(hasil, [(0, "b"), (0, "d"), (1, "a"), (1, "c")])
        self.assertEqual(data[0], (1, "a"))  # list asli utuh

    def test_merge_sort_sama_hasilnya_dengan_bubble_sort_versi_awal(self):
        """Bukti refactoring: hasil Merge Sort identik dengan Bubble Sort versi awal."""
        import sys
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "refactoring"))
        from versi_awal import bubble_sort_harga
        awal = [k.id_kos for k in bubble_sort_harga(self.service.data)]
        baru = [k.id_kos for k in self.service.urutkan("harga")]
        self.assertEqual(awal, baru)

    # --- searching ---
    def test_linear_search_tidak_peduli_huruf_besar_kecil(self):
        hasil = self.service.cari("MAWAR", "nama")
        self.assertEqual([k.id_kos for k in hasil], ["K001"])

    def test_cari_semua_kolom_dan_keyword_kosong(self):
        self.assertEqual(len(self.service.cari("kasur")), 2)       # fasilitas
        self.assertEqual(len(self.service.cari("")), 4)            # kosong = semua
        self.assertEqual(self.service.cari("tidak-ada"), [])

    def test_binary_search_id(self):
        terurut = merge_sort(self.service.data, key=lambda k: k.id_kos)
        self.assertEqual(binary_search_id(terurut, "K003").nama, "Kos Cendana")
        self.assertIsNone(binary_search_id(terurut, "K999"))

    # --- filter & agregat ---
    def test_filter_kwargs(self):
        hasil = self.service.filter(harga_max=700000, tipe="Putri")
        self.assertEqual(sorted(k.id_kos for k in hasil), ["K001", "K004"])
        hasil = self.service.filter(fasilitas="wifi, ac")
        self.assertEqual(sorted(k.id_kos for k in hasil), ["K001", "K003"])

    def test_agregat_args_dan_statistik(self):
        self.assertEqual(hitung_total(1, 2, 3), 6)
        self.assertEqual(hitung_rata_rata(), 0)
        st = self.service.statistik()
        self.assertEqual(st["jumlah"], 4)
        self.assertEqual(st["termurah"].nama, "Kos Bang Jali")
        self.assertEqual(st["terdekat"].nama, "Kos Cendana")

    # --- validasi ---
    def test_validasi_menolak_input_salah(self):
        dasar = dict(nama="Kos A", alamat="X", tipe="Putra", harga="500000", jarak_km="1")
        self.assertEqual(validasi_kos(**dasar)["harga"], 500000)
        with self.assertRaises(ValueError):
            validasi_kos(**{**dasar, "harga": "-100"})     # harga negatif
        with self.assertRaises(ValueError):
            validasi_kos(**{**dasar, "nama": "  "})        # wajib diisi
        with self.assertRaises(ValueError):
            validasi_kos(**{**dasar, "tipe": "Alien"})     # tipe tidak dikenal

    # --- file handling ---
    def test_simpan_dan_muat_ulang_data_permanen(self):
        self.service.storage.simpan_semua(self.service.data)
        baru = KosService(KosStorage(self.path))
        baru.muat()
        self.assertEqual(len(baru.data), 4)
        self.assertEqual(baru.data[2].fasilitas, "WiFi;AC;Kasur")

    def test_file_hilang_tidak_crash(self):
        baru = KosService(KosStorage(os.path.join(self.folder.name, "belum_ada.csv")))
        baru.muat()                       # FileNotFoundError ditangani
        self.assertEqual(baru.data, [])
        self.assertTrue(os.path.exists(baru.storage.path))  # dibuat otomatis

    def test_baris_corrupt_dilewati(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("id_kos,nama,alamat,tipe,harga,jarak_km,fasilitas,status\n")
            f.write("K001,Kos A,Rajabasa,Putra,500000,1.0,WiFi,Tersedia\n")
            f.write("K002,Kos B,Rajabasa,Putra,bukan-angka,1.0,WiFi,Tersedia\n")
        baru = KosService(KosStorage(self.path))
        baru.muat()
        self.assertEqual(len(baru.data), 1)
        self.assertEqual(baru.jumlah_rusak, 1)


class TestCrudService(unittest.TestCase):
    """Menguji tambah / ubah / hapus lewat KosService."""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.service = KosService(KosStorage(os.path.join(self.folder.name, "k.csv")))
        self.service.muat()

    def tearDown(self):
        self.folder.cleanup()

    def test_tambah_ubah_hapus(self):
        kos = self.service.tambah(nama="Kos Baru", alamat="Gedong Meneng", tipe="Putri",
                                  harga="600000", jarak_km="0.9", fasilitas="WiFi")
        self.assertEqual(kos.id_kos, "K001")
        self.service.ubah("K001", nama="Kos Baru 2", alamat="Gedong Meneng", tipe="Putri",
                          harga="650000", jarak_km="0.9", fasilitas="WiFi;AC")
        self.assertEqual(self.service.cari_id("K001").harga, 650000)
        self.service.hapus("K001")
        self.assertIsNone(self.service.cari_id("K001"))
        with self.assertRaises(ValueError):
            self.service.hapus("K001")  # sudah tidak ada


if __name__ == "__main__":
    unittest.main()
