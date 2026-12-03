TIPE_VALID = ("Putra", "Putri", "Campur")
STATUS_VALID = ("Tersedia", "Penuh")
FIELD_WAJIB = ("nama", "alamat", "tipe", "harga", "jarak_km")


def validasi_kos(**data):
    """Validasi & bersihkan data kos. Mengembalikan dict yang sudah rapi.

    Menggunakan **kwargs sehingga bisa dipanggil langsung dengan
    nama field, misalnya: validasi_kos(nama="Kos A", harga="800000", ...).

    Aturan:
        - field wajib tidak boleh kosong
        - harga harus bilangan bulat > 0
        - jarak_km harus angka >= 0
        - tipe harus salah satu dari TIPE_VALID
        - status harus salah satu dari STATUS_VALID (default "Tersedia")
    """
    # 1) Field wajib harus terisi.
    for field in FIELD_WAJIB:
        if str(data.get(field, "")).strip() == "":
            raise ValueError(f"Field '{field}' wajib diisi.")

    # 2) Harga: bilangan bulat positif.
    try:
        harga = int(str(data["harga"]).strip())
    except ValueError:
        raise ValueError("Harga harus berupa angka bulat, contoh: 850000.")
    if harga <= 0:
        raise ValueError("Harga harus lebih besar dari 0.")

    # 3) Jarak: angka tidak negatif (koma desimal diterima).
    try:
        jarak = float(str(data["jarak_km"]).strip().replace(",", "."))
    except ValueError:
        raise ValueError("Jarak harus berupa angka, contoh: 1.5")
    if jarak < 0:
        raise ValueError("Jarak tidak boleh negatif.")

    # 4) Tipe & status harus dari pilihan yang tersedia.
    tipe = str(data["tipe"]).strip().capitalize()
    if tipe not in TIPE_VALID:
        raise ValueError(f"Tipe harus salah satu dari: {', '.join(TIPE_VALID)}.")

    status = str(data.get("status", "Tersedia")).strip().capitalize() or "Tersedia"
    if status not in STATUS_VALID:
        raise ValueError(f"Status harus salah satu dari: {', '.join(STATUS_VALID)}.")

    return {
        "nama": str(data["nama"]).strip(),
        "alamat": str(data["alamat"]).strip(),
        "tipe": tipe,
        "harga": harga,
        "jarak_km": jarak,
        "fasilitas": str(data.get("fasilitas", "")).strip(),
        "status": status,
    }
