import sys
from pathlib import Path

import customtkinter as ctk

ROOT = Path(__file__).resolve().parents[1]
MODULE_DIR = ROOT / "build" / "python"
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

import bibliotheque


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Bibliothèque")
        self.geometry("800x520")

        self.stats = ctk.CTkLabel(self, text="Chargez les données.")
        self.stats.pack(padx=16, pady=(16, 8), anchor="w")

        self.load_button = ctk.CTkButton(self, text="Charger", command=self.load_data)
        self.load_button.pack(padx=16, pady=8, anchor="w")

        self.output = ctk.CTkTextbox(self, wrap="none")
        self.output.pack(fill="both", expand=True, padx=16, pady=(0, 16))

    def load_data(self):
        data_dir = ROOT / "data"
        library = bibliotheque.Library()
        manager = bibliotheque.FileManager(
            str(data_dir / "books.txt"),
            str(data_dir / "users.txt"),
        )
        manager.load_library_data(library)

        self.stats.configure(
            text=(
                f"Livres : {library.get_total_books()} | "
                f"Disponibles : {library.get_available_book_count()} | "
                f"Empruntés : {library.get_checked_out_book_count()}"
            )
        )

        self.output.delete("1.0", "end")
        lines = bibliotheque.book_lines(library)
        if lines:
            self.output.insert("1.0", "\n\n".join(lines))
        else:
            self.output.insert("1.0", "Aucun livre chargé.")


if __name__ == "__main__":
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")
    App().mainloop()
