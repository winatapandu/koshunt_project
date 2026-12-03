from .models import Kos
from .storage import KosStorage
from .validasi import validasi_kos

# Kolom yang boleh dipakai untuk pengurutan.
KOLOM_URUT = ("id_kos", "nama", "tipe", "harga", "jarak_km", "status")


# -- AGREGAT --
def hitung_total(*angka):
    """Jumlahkan sejumlah angka. Contoh: hitung_total(1, 2, 3) -> 6."""
    return sum(angka)


def hitung_rata_rata(*angka):
    """Rata-rata sejumlah angka; 0 jika tidak ada angka."""
    return hitung_total(*angka) / len(angka) if angka else 0


# -- SORTING --
def merge_sort(data, key=lambda x: x, reverse=False):
    """Urutkan list dengan algoritma Merge Sort (kompleksitas O(n log n)).

    Parameter:
        data    : list yang akan diurutkan (list asli tidak diubah)
        key     : fungsi (boleh lambda) pengambil nilai pembanding
        reverse : True untuk urutan menurun

    Merge Sort bersifat stabil: data bernilai sama tetap berurutan
    seperti semula.
    """
    if len(data) <= 1:
        return list(data)

    tengah = len(data) // 2
    kiri = merge_sort(data[:tengah], key, reverse)
    kanan = merge_sort(data[tengah:], key, reverse)

    hasil, i, j = [], 0, 0
    while i < len(kiri) and j < len(kanan):
        a, b = key(kiri[i]), key(kanan[j])
        ambil_kiri = a >= b if reverse else a <= b
        if ambil_kiri:
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


# -- SEARCHING --
def linear_search(data, keyword, *fields):
    """Cari keyword (tanpa peduli huruf besar/kecil) pada field tertentu.

    Menelusuri data satu per satu (Linear Search, O(n)). Cocok untuk
    pencarian sebagian kata (substring) pada banyak kolom.

    Parameter:
        fields : nama atribut yang dicari, contoh "nama", "alamat"
    """
    kata = keyword.strip().lower()
    if not kata:
        return list(data)
    return [
        item for item in data
        if any(kata in str(getattr(item, f)).lower() for f in fields)
    ]


def binary_search_id(data_terurut, id_kos):
    """Cari satu kos berdasarkan ID dengan Binary Search (O(log n)).

    SYARAT: data_terurut harus sudah diurutkan menaik berdasarkan id_kos.
    Mengembalikan objek Kos, atau None jika tidak ditemukan.
    """
    kiri, kanan = 0, len(data_terurut) - 1
    while kiri <= kanan:
        tengah = (kiri + kanan) // 2
        nilai = data_terurut[tengah].id_kos
        if nilai == id_kos:
            return data_terurut[tengah]
        if nilai < id_kos:
            kiri = tengah + 1
        else:
            kanan = tengah - 1
    return None


# -- SERVICE --
class KosService:
    """Pengelola data kos: CRUD, pencarian, pengurutan, filter, statistik."""

    def __init__(self, storage: KosStorage):
        self.storage = storage
        self.data = []          # daftar objek Kos di memori
        self.jumlah_rusak = 0   # baris CSV rusak saat pemuatan terakhir

    # --- muat data --
    def muat(self):
        """Muat data dari file CSV ke memori."""
        self.data, self.jumlah_rusak = self.storage.muat()

    # --- CRUD ---
    def _buat_id(self):
        """Buat ID baru berformat K001, K002, ... (angka terbesar + 1)."""
        angka = [int(k.id_kos[1:]) for k in self.data if k.id_kos[1:].isdigit()]
        return f"K{(max(angka) + 1 if angka else 1):03d}"

    def tambah(self, **data):
        """Validasi lalu tambah satu kos baru. Mengembalikan objek Kos."""
        bersih = validasi_kos(**data)
        kos = Kos(id_kos=self._buat_id(), **bersih)
        self.data.append(kos)
        self.storage.tambah_baris(kos)  # mode 'a'
        return kos

    def ubah(self, id_kos, **data):
        """Ubah data kos berdasarkan ID, lalu simpan ulang file."""
        kos = self.cari_id(id_kos)
        if kos is None:
            raise ValueError(f"Kos dengan ID {id_kos} tidak ditemukan.")
        bersih = validasi_kos(**data)
        for atribut, nilai in bersih.items():
            setattr(kos, atribut, nilai)
        self.storage.simpan_semua(self.data)  # mode 'w'
        return kos

    def hapus(self, id_kos):
        """Hapus kos berdasarkan ID, lalu simpan ulang file."""
        kos = self.cari_id(id_kos)
        if kos is None:
            raise ValueError(f"Kos dengan ID {id_kos} tidak ditemukan.")
        self.data.remove(kos)
        self.storage.simpan_semua(self.data)

    # --- pencarian ---
    def cari_id(self, id_kos):
        """Cari berdasarkan ID memakai Binary Search."""
        terurut = merge_sort(self.data, key=lambda k: k.id_kos)
        return binary_search_id(terurut, id_kos)

    def cari(self, keyword, field=None, data=None):
        """Cari keyword pada satu field, atau semua field teks bila None."""
        sumber = self.data if data is None else data
        fields = (field,) if field else ("nama", "alamat", "tipe", "fasilitas")
        return linear_search(sumber, keyword, *fields)

    # --- pengurutan ---
    def urutkan(self, kolom, menurun=False, data=None):
        """Urutkan data berdasarkan kolom memakai Merge Sort."""
        assert kolom in KOLOM_URUT, f"Kolom '{kolom}' tidak bisa diurutkan."
        sumber = self.data if data is None else data
        return merge_sort(sumber, key=lambda k: getattr(k, kolom), reverse=menurun)

    # --- filter ----
    def filter(self, data=None, **kriteria):
        """Saring data dengan kriteria opsional (**kwargs).

        Kriteria yang dikenali (semua opsional):
            harga_min, harga_max, jarak_max, tipe, status,
            fasilitas (teks dipisah koma; semua harus ada)
        """
        hasil = list(self.data if data is None else data)
        if kriteria.get("harga_min") is not None:
            hasil = [k for k in hasil if k.harga >= kriteria["harga_min"]]
        if kriteria.get("harga_max") is not None:
            hasil = [k for k in hasil if k.harga <= kriteria["harga_max"]]
        if kriteria.get("jarak_max") is not None:
            hasil = [k for k in hasil if k.jarak_km <= kriteria["jarak_max"]]
        if kriteria.get("tipe"):
            hasil = [k for k in hasil if k.tipe == kriteria["tipe"]]
        if kriteria.get("status"):
            hasil = [k for k in hasil if k.status == kriteria["status"]]
        if kriteria.get("fasilitas"):
            butuh = [f.strip().lower() for f in kriteria["fasilitas"].split(",") if f.strip()]
            hasil = [
                k for k in hasil
                if all(b in [x.lower() for x in k.daftar_fasilitas()] for b in butuh)
            ]
        return hasil

    # --- statistik ---
    def statistik(self, data=None):
        """Ringkasan data: jumlah, rata-rata harga, termurah, terdekat."""
        sumber = self.data if data is None else data
        if not sumber:
            return {"jumlah": 0, "rata_harga": 0, "termurah": None, "terdekat": None}
        return {
            "jumlah": len(sumber),
            "rata_harga": hitung_rata_rata(*[k.harga for k in sumber]),
            "termurah": min(sumber, key=lambda k: k.harga),
            "terdekat": min(sumber, key=lambda k: k.jarak_km),
        }
