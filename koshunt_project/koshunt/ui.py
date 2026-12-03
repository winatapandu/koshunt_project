import tkinter as tk
from tkinter import ttk, messagebox
from .services import KosService
from .validasi import TIPE_VALID, STATUS_VALID

FASILITAS_PILIHAN = ["WiFi", "AC", "Kamar Mandi Dalam", "Kasur", "Lemari",
                     "Dapur Bersama", "Parkir Motor", "Listrik Termasuk"]

# Label kolom di tabel -> nama atribut pada objek Kos.
KOLOM_TABEL = {
    "ID": "id_kos", "Nama Kos": "nama","Alamat": "alamat", "Tipe": "tipe", "Harga/bulan": "harga",
    "Jarak (km)": "jarak_km", "Fasilitas": "fasilitas", "Status": "status",
}
LABEL_URUT = ["ID", "Nama Kos", "Tipe", "Harga/bulan", "Jarak (km)", "Status"]
SEMUA_BISA_DICARI = {
    "Semua": None, "Nama": "nama", "Alamat": "alamat",
    "Tipe": "tipe", "Fasilitas": "fasilitas",
}


def format_rupiah(angka):
    """Ubah 850000 menjadi 'Rp 850.000'."""
    return "Rp " + f"{int(angka):,}".replace(",", ".")


class FormKos(tk.Toplevel):
    """Jendela dialog untuk menambah atau mengubah satu data kos."""

    def __init__(self, master, judul, on_simpan, data_awal=None):
        """
        master   : jendela induk
        judul    : judul dialog
        on_simpan: fungsi yang dipanggil dengan **data saat tombol Simpan ditekan
        data_awal: dict nilai awal (untuk mode ubah)
        """
        super().__init__(master)
        self.title(judul)
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()  # dialog modal
        self.on_simpan = on_simpan
        awal = data_awal or {}

        self.var = {}
        isian = [("Nama Kos", "nama"), ("Alamat", "alamat"),
                 ("Harga / bulan (Rp)", "harga"), ("Jarak ke kampus (km)", "jarak_km")]
        for baris, (label, kunci) in enumerate(isian):
            ttk.Label(self, text=label).grid(row=baris, column=0, sticky="w", padx=10, pady=4)
            v = tk.StringVar(value=str(awal.get(kunci, "")))
            ttk.Entry(self, textvariable=v, width=36).grid(row=baris, column=1, padx=10, pady=4)
            self.var[kunci] = v

        for baris, (label, kunci, pilihan, default) in enumerate(
                [("Tipe", "tipe", TIPE_VALID, "Putra"),
                 ("Status", "status", STATUS_VALID, "Tersedia")], start=4):
            ttk.Label(self, text=label).grid(row=baris, column=0, sticky="w", padx=10, pady=4)
            v = tk.StringVar(value=awal.get(kunci, default))
            ttk.Combobox(self, textvariable=v, values=pilihan, state="readonly",
                         width=33).grid(row=baris, column=1, padx=10, pady=4)
            self.var[kunci] = v

        ttk.Label(self, text="Fasilitas").grid(row=6, column=0, sticky="nw", padx=10, pady=4)
        kotak = ttk.Frame(self)
        kotak.grid(row=6, column=1, sticky="w", padx=10, pady=4)
        terpilih = [f.strip() for f in str(awal.get("fasilitas", "")).split(";")]
        self.var_fas = {}
        for n, nama in enumerate(FASILITAS_PILIHAN):
            v = tk.BooleanVar(value=nama in terpilih)
            ttk.Checkbutton(kotak, text=nama, variable=v).grid(row=n // 2, column=n % 2, sticky="w", padx=4)
            self.var_fas[nama] = v

        tombol = ttk.Frame(self)
        tombol.grid(row=7, column=0, columnspan=2, pady=10)
        ttk.Button(tombol, text="Simpan", command=self._simpan).pack(side="left", padx=5)
        ttk.Button(tombol, text="Batal", command=self.destroy).pack(side="left", padx=5)

    def _simpan(self):
        """Kumpulkan isian lalu kirim ke callback; tampilkan error bila tidak valid."""
        data = {k: v.get() for k, v in self.var.items()}
        data["fasilitas"] = ";".join(n for n, v in self.var_fas.items() if v.get())
        try:
            self.on_simpan(**data)
        except ValueError as galat:
            messagebox.showerror("Input tidak valid", str(galat), parent=self)
            return
        self.destroy()


class KosHuntApp:
    """Jendela utama KosHunt: tabel, pencarian, filter, pengurutan, CRUD."""

    def __init__(self, root, service: KosService):
        self.root = root
        self.service = service
        self.urut_label = tk.StringVar(value="Harga/bulan")
        self.urut_menurun = tk.BooleanVar(value=False)

        root.title("KosHunt - Pencari Kos Sekitar Kampus")
        root.geometry("1100x600")
        self._buat_menu()
        self._buat_toolbar()
        self._buat_tabel()
        self._buat_statusbar()
        self._segarkan()

    # ------------------------------------------------------------ pembuat UI
    def _buat_menu(self):
        """Menu bar: File, Data, Bantuan."""
        bar = tk.Menu(self.root)
        file_ = tk.Menu(bar, tearoff=0)
        file_.add_command(label="Muat Ulang Data", command=self._muat_ulang)
        file_.add_separator()
        file_.add_command(label="Keluar", command=self.root.destroy)
        bar.add_cascade(label="File", menu=file_)

        data = tk.Menu(bar, tearoff=0)
        data.add_command(label="Tambah Kos", command=self._tambah)
        data.add_command(label="Ubah Kos Terpilih", command=self._ubah)
        data.add_command(label="Hapus Kos Terpilih", command=self._hapus)
        bar.add_cascade(label="Data", menu=data)

        bantu = tk.Menu(bar, tearoff=0)
        bantu.add_command(label="Tentang", command=lambda: messagebox.showinfo(
            "Tentang KosHunt", "KosHunt v1.0\nAplikasi pencarian & pengelolaan data kos."))
        bar.add_cascade(label="Bantuan", menu=bantu)
        self.root.config(menu=bar)

    def _buat_toolbar(self):
        """Baris pencarian, filter, pengurutan, dan tombol aksi."""
        atas = ttk.LabelFrame(self.root, text="Pencarian & Filter")
        atas.pack(fill="x", padx=10, pady=(10, 4))

        # Pencarian kata kunci
        ttk.Label(atas, text="Cari:").grid(row=0, column=0, padx=4, pady=4)
        self.kata = tk.StringVar()
        entri = ttk.Entry(atas, textvariable=self.kata, width=25)
        entri.grid(row=0, column=1, padx=4)
        entri.bind("<Return>", lambda e: self._segarkan())
        ttk.Label(atas, text="di kolom:").grid(row=0, column=2, padx=4)
        self.kolom_cari = tk.StringVar(value="Semua")
        ttk.Combobox(atas, textvariable=self.kolom_cari, values=list(SEMUA_BISA_DICARI),
                     state="readonly", width=10).grid(row=0, column=3, padx=4)
        ttk.Button(atas, text="Cari", command=self._segarkan).grid(row=0, column=4, padx=4)

        # Filter
        ttk.Label(atas, text="Harga maks:").grid(row=1, column=0, padx=4, pady=4)
        self.harga_maks = tk.StringVar()
        ttk.Entry(atas, textvariable=self.harga_maks, width=12).grid(row=1, column=1, sticky="w", padx=4)
        ttk.Label(atas, text="Jarak maks (km):").grid(row=1, column=2, padx=4)
        self.jarak_maks = tk.StringVar()
        ttk.Entry(atas, textvariable=self.jarak_maks, width=8).grid(row=1, column=3, sticky="w", padx=4)
        ttk.Label(atas, text="Tipe:").grid(row=1, column=5, padx=4)
        self.f_tipe = tk.StringVar()
        ttk.Combobox(atas, textvariable=self.f_tipe, values=("",) + TIPE_VALID,
                     state="readonly", width=8).grid(row=1, column=6, padx=4)
        ttk.Label(atas, text="Status:").grid(row=1, column=7, padx=4)
        self.f_status = tk.StringVar()
        ttk.Combobox(atas, textvariable=self.f_status, values=("",) + STATUS_VALID,
                     state="readonly", width=9).grid(row=1, column=8, padx=4)
        ttk.Button(atas, text="Terapkan", command=self._segarkan).grid(row=1, column=9, padx=4)
        ttk.Button(atas, text="Reset", command=self._reset).grid(row=1, column=10, padx=4)

        # Pengurutan
        ttk.Label(atas, text="Urutkan:").grid(row=2, column=0, padx=4, pady=4)
        ttk.Combobox(atas, textvariable=self.urut_label, values=LABEL_URUT,
                     state="readonly", width=12).grid(row=2, column=1, sticky="w", padx=4)
        ttk.Checkbutton(atas, text="Menurun", variable=self.urut_menurun,
                        command=self._segarkan).grid(row=2, column=2, padx=4)
        ttk.Button(atas, text="Urutkan", command=self._segarkan).grid(row=2, column=3, padx=4)

        # Tombol aksi CRUD
        aksi = ttk.Frame(self.root)
        aksi.pack(fill="x", padx=10, pady=4)
        ttk.Button(aksi, text="+ Tambah", command=self._tambah).pack(side="left", padx=2)
        ttk.Button(aksi, text="Ubah", command=self._ubah).pack(side="left", padx=2)
        ttk.Button(aksi, text="Hapus", command=self._hapus).pack(side="left", padx=2)

    def _buat_tabel(self):
        """Tabel data (Treeview) dengan scrollbar."""
        bingkai = ttk.Frame(self.root)
        bingkai.pack(fill="both", expand=True, padx=10, pady=4)
        self.tabel = ttk.Treeview(bingkai, columns=list(KOLOM_TABEL.values()),
                                  show="headings", selectmode="browse")
        lebar = {"id_kos": 60, "nama": 180, "alamat": 130,"tipe": 70, "harga": 110,
                 "jarak_km": 80, "fasilitas": 300, "status": 80}
        for label, atribut in KOLOM_TABEL.items():
            # Klik judul kolom = urutkan berdasarkan kolom tersebut.
            self.tabel.heading(atribut, text=label,
                               command=lambda l=label: self._klik_header(l))
            self.tabel.column(atribut, width=lebar[atribut], anchor="w")
        gulung = ttk.Scrollbar(bingkai, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=gulung.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        gulung.pack(side="right", fill="y")
        self.tabel.bind("<Double-1>", lambda e: self._ubah())

    def _buat_statusbar(self):
        """Label ringkasan statistik di bagian bawah."""
        self.info = tk.StringVar()
        ttk.Label(self.root, textvariable=self.info, relief="sunken",
                  anchor="w").pack(fill="x", side="bottom")

    # ---------------------------------------------------------- logika tampil
    def _baca_angka(self, teks, nama, ubah=float):
        """Konversi isian filter ke angka; None jika kosong. Raise ValueError bila salah."""
        teks = teks.strip()
        if not teks:
            return None
        try:
            return ubah(teks.replace(",", "."))
        except ValueError:
            raise ValueError(f"Filter '{nama}' harus berupa angka.")

    def _segarkan(self):
        """Terapkan filter -> pencarian -> pengurutan, lalu gambar ulang tabel."""
        try:
            kriteria = dict(
                harga_max=self._baca_angka(self.harga_maks.get(), "Harga maks", int),
                jarak_max=self._baca_angka(self.jarak_maks.get(), "Jarak maks"),
                tipe=self.f_tipe.get(),
                status=self.f_status.get(),
            )
        except ValueError as galat:
            messagebox.showwarning("Filter tidak valid", str(galat))
            return

        hasil = self.service.filter(**kriteria)
        hasil = self.service.cari(self.kata.get(),
                                  SEMUA_BISA_DICARI[self.kolom_cari.get()], data=hasil)
        hasil = self.service.urutkan(KOLOM_TABEL[self.urut_label.get()],
                                     self.urut_menurun.get(), data=hasil)
        self._isi_tabel(hasil)

    def _isi_tabel(self, daftar):
        """Kosongkan tabel lalu isi dengan daftar kos, dan perbarui statistik."""
        self.tabel.delete(*self.tabel.get_children())
        for k in daftar:
            self.tabel.insert("", "end", iid=k.id_kos, values=(
                k.id_kos, k.nama, k.alamat, k.tipe, format_rupiah(k.harga),
                f"{k.jarak_km:g}", k.fasilitas.replace(";", ", "), k.status))
        st = self.service.statistik(daftar)
        if st["jumlah"]:
            self.info.set(
                f" Menampilkan {st['jumlah']} dari {len(self.service.data)} kos"
                f"  |  Rata-rata harga: {format_rupiah(st['rata_harga'])}"
                f"  |  Termurah: {st['termurah'].nama} ({format_rupiah(st['termurah'].harga)})"
                f"  |  Terdekat: {st['terdekat'].nama} ({st['terdekat'].jarak_km:g} km)")
        else:
            self.info.set(" Tidak ada data yang cocok.")

    def _klik_header(self, label):
        """Klik judul kolom: urutkan; klik lagi pada kolom sama membalik arah."""
        if label not in LABEL_URUT:
            return
        if self.urut_label.get() == label:
            self.urut_menurun.set(not self.urut_menurun.get())
        else:
            self.urut_label.set(label)
            self.urut_menurun.set(False)
        self._segarkan()

    def _reset(self):
        """Kosongkan semua pencarian & filter."""
        for v in (self.kata, self.harga_maks, self.jarak_maks, self.f_tipe, self.f_status):
            v.set("")
        self.kolom_cari.set("Semua")
        self._segarkan()

    def _muat_ulang(self):
        """Baca ulang file CSV dan tampilkan peringatan jika ada baris rusak."""
        self.service.muat()
        self._segarkan()
        self.peringatan_data_rusak()

    def peringatan_data_rusak(self):
        """Beri tahu pengguna bila ada baris CSV yang dilewati karena rusak."""
        if self.service.jumlah_rusak:
            messagebox.showwarning(
                "Data rusak",
                f"{self.service.jumlah_rusak} baris data rusak dan dilewati.")

    # ------------------------------------------------------------------- CRUD
    def _id_terpilih(self):
        """ID baris yang dipilih di tabel, atau None (dengan pesan) bila belum memilih."""
        pilih = self.tabel.selection()
        if not pilih:
            messagebox.showinfo("Pilih data", "Pilih satu baris kos terlebih dahulu.")
            return None
        return pilih[0]

    def _tambah(self):
        """Buka dialog tambah kos."""
        FormKos(self.root, "Tambah Kos", on_simpan=self._simpan_baru)

    def _simpan_baru(self, **data):
        self.service.tambah(**data)
        self._segarkan()

    def _ubah(self):
        """Buka dialog ubah untuk kos terpilih."""
        id_kos = self._id_terpilih()
        if id_kos is None:
            return
        kos = self.service.cari_id(id_kos)
        FormKos(self.root, f"Ubah Kos {id_kos}",
                on_simpan=lambda **d: self._simpan_ubah(id_kos, **d),
                data_awal=kos.to_dict())

    def _simpan_ubah(self, id_kos, **data):
        self.service.ubah(id_kos, **data)
        self._segarkan()

    def _hapus(self):
        """Hapus kos terpilih setelah konfirmasi."""
        id_kos = self._id_terpilih()
        if id_kos is None:
            return
        if messagebox.askyesno("Konfirmasi", f"Hapus kos {id_kos}?"):
            self.service.hapus(id_kos)
            self._segarkan()
