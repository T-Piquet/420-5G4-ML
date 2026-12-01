import sys
from pathlib import Path

import customtkinter as ctk
import bibliotheque_core as core


class LibraryApp(ctk.CTk):
    def __init__(self, library: core.Library):
        super().__init__()
        self.library = library

        ctk.set_appearance_mode("system")
        self.title("Ma bibliothèque")
        self.geometry("920x600")

        ctk.CTkLabel(self, text="Ma bibliothèque",
                     font=ctk.CTkFont(size=24, weight="bold")).pack(pady=(16, 8))

        search_frame = ctk.CTkFrame(self, fg_color="transparent")
        search_frame.pack(fill="x", padx=20, pady=(0, 8))

        self.search_mode = ctk.CTkSegmentedButton(
            search_frame, values=["Titre", "Auteur"],
            command=self.on_mode_change)
        self.search_mode.set("Titre")
        self.search_mode.pack(side="left", padx=(0, 8))

        self.search = ctk.CTkEntry(search_frame, placeholder_text="Rechercher un titre…")
        self.search.pack(side="left", fill="x", expand=True)
        self.search.bind("<KeyRelease>", self.on_search)

        self.rows = ctk.CTkScrollableFrame(self, label_text="Livres")
        self.rows.pack(fill="both", expand=True, padx=20, pady=10)
        for col, weight in enumerate((3, 2, 2, 2)):
            self.rows.grid_columnconfigure(col, weight=weight)

        self.refresh(self.library.all_books())

    def refresh(self, books):
        for w in self.rows.winfo_children():
            w.destroy()

        for col, text in enumerate(("Titre", "Auteur", "ISBN", "Disponibilité")):
            ctk.CTkLabel(self.rows, text=text,
                         font=ctk.CTkFont(weight="bold")).grid(
                row=0, column=col, sticky="w", padx=8, pady=4)

        for r, book in enumerate(books, start=1):
            ctk.CTkLabel(self.rows, text=book.title, anchor="w").grid(
                row=r, column=0, sticky="w", padx=8)
            ctk.CTkLabel(self.rows, text=book.author, anchor="w").grid(
                row=r, column=1, sticky="w", padx=8)
            ctk.CTkLabel(self.rows, text=book.isbn, anchor="w").grid(
                row=r, column=2, sticky="w", padx=8)

            if book.available:
                label, color = "Disponible", "#2fa572"
            else:
                label, color = f"Emprunté ({book.borrower_id})", "#d9534f"
            ctk.CTkLabel(self.rows, text=label, text_color=color).grid(
                row=r, column=3, sticky="w", padx=8)

    def on_mode_change(self, mode):
        self.search.configure(placeholder_text=f"Rechercher un {mode.lower()}…")
        self.on_search(None)

    def on_search(self, _event):
        q = self.search.get().strip()
        if not q:
            books = self.library.all_books()
        elif self.search_mode.get() == "Auteur":
            books = self.library.search_by_author(q)
        else:
            books = self.library.search_by_title(q)
        self.refresh(books)


def main():
    data_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data")
    lib = core.Library()
    fm = core.FileManager(str(data_dir / "books.txt"), str(data_dir / "users.txt"))
    fm.load_library_data(lib)

    app = LibraryApp(lib)
    app.mainloop()


if __name__ == "__main__":
    main()
