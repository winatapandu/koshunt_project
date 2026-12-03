import os
import tkinter as tk
from koshunt.storage import KosStorage   
from koshunt.services import KosService  
from koshunt.ui import KosHuntApp       
PATH_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "kos.csv")


def main():
    """Siapkan storage -> service -> UI, lalu jalankan event loop Tkinter."""
    service = KosService(KosStorage(PATH_DATA))
    service.muat()
    root = tk.Tk()
    app = KosHuntApp(root, service)
    app.peringatan_data_rusak()
    root.mainloop()


if __name__ == "__main__":
    main()
