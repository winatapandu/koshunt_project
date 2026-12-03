"""Package KosHunt: aplikasi desktop pencarian & pengelolaan data kos-kosan.

Modul di dalam package:
    models.py   -> class Kos (representasi satu data kos)
    validasi.py -> aturan validasi input (raise ValueError)
    storage.py  -> class KosStorage (baca/tulis CSV dengan `with open`)
    services.py -> class KosService + algoritma sorting & searching
    ui.py       -> class KosHuntApp & FormKos (antarmuka Tkinter)
"""
