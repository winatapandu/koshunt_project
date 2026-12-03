from dataclasses import dataclass, asdict

# Urutan kolom di file CSV sekaligus di tabel. Dipakai bersama oleh storage & UI.
KOLOM = ["id_kos", "nama", "alamat", "tipe", "harga", "jarak_km", "fasilitas", "status"]


@dataclass
class Kos:
    """Satu data kos-kosan.

    Atribut:
        id_kos   : kode unik, contoh "K001"
        nama     : nama kos
        alamat   : alamat singkat / daerah
        tipe     : "Putra", "Putri", atau "Campur"
        harga    : harga sewa per bulan (rupiah, bilangan bulat)
        jarak_km : jarak ke kampus (kilometer, boleh desimal)
        fasilitas: daftar fasilitas dipisah titik koma, contoh "WiFi;AC"
        status   : "Tersedia" atau "Penuh"
    """

    id_kos: str
    nama: str
    alamat: str
    tipe: str
    harga: int
    jarak_km: float
    fasilitas: str
    status: str = "Tersedia"

    def to_dict(self):
        """Ubah objek Kos menjadi dictionary (dipakai saat menulis CSV)."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        """Buat objek Kos dari dictionary (dipakai saat membaca CSV).

        Melempar ValueError / KeyError bila data tidak lengkap atau
        angka tidak bisa dikonversi; ditangani oleh KosStorage.
        """
        return cls(
            id_kos=str(data["id_kos"]).strip(),
            nama=str(data["nama"]).strip(),
            alamat=str(data["alamat"]).strip(),
            tipe=str(data["tipe"]).strip(),
            harga=int(data["harga"]),
            jarak_km=float(data["jarak_km"]),
            fasilitas=str(data.get("fasilitas", "")).strip(),
            status=str(data.get("status", "Tersedia")).strip() or "Tersedia",
        )

    def daftar_fasilitas(self):
        """Kembalikan fasilitas sebagai list, contoh ['WiFi', 'AC']."""
        return [f.strip() for f in self.fasilitas.split(";") if f.strip()]
