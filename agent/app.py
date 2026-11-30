import customtkinter as ctk

ctk.set_appearance_mode("System")
app = ctk.CTk()
app.title("Bibliothèque")
app.geometry("500x430")

books = []
status_text = ctk.StringVar(value="")
stats_text = ctk.StringVar(value="")
disponibles_text = ctk.StringVar(value="Livres disponibles : 0 (0 %)")
indisponibles_text = ctk.StringVar(value="Livres non disponibles : 0 (0 %)")


def update_stats():
    total = len(books)
    disponibles = sum(1 for book in books if book[3])
    indisponibles = total - disponibles
    ratio_disponibles = disponibles / total if total else 0
    ratio_indisponibles = indisponibles / total if total else 0

    stats_text.set(f"Total des livres : {total}")
    disponibles_text.set(f"Livres disponibles : {disponibles} ({ratio_disponibles:.0%})")
    indisponibles_text.set(f"Livres non disponibles : {indisponibles} ({ratio_indisponibles:.0%})")
    progress_disponibles.set(ratio_disponibles)
    progress_indisponibles.set(ratio_indisponibles)


def add_book():
    t = title_entry.get().strip()
    a = author_entry.get().strip()
    i = isbn_entry.get().strip()
    if t and a and i:
        books.append((t, a, i, True))
        status_text.set("Ajouté !")
        update_stats()
        title_entry.delete(0, "end")
        author_entry.delete(0, "end")
        isbn_entry.delete(0, "end")

ctk.CTkLabel(app, text="Bibliothèque", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(16, 0))

tabview = ctk.CTkTabview(app)
tabview.pack(padx=16, pady=(8, 16), fill="both", expand=True)

add_tab = tabview.add("Ajout d'un livre")
stats_tab = tabview.add("Statistiques")

container = ctk.CTkFrame(add_tab, fg_color="white")
container.pack(padx=12, pady=12, fill="both", expand=True)

ctk.CTkButton(container, text="Ajouter un livre", command=add_book).pack(anchor="e", padx=12, pady=(12, 0))

ctk.CTkLabel(container, text="Titre du livre").pack(anchor="w", padx=12, pady=(12, 0))
title_entry = ctk.CTkEntry(container, placeholder_text="Ex : La Scouine")
title_entry.pack(padx=12, pady=(4, 0), fill="x")

ctk.CTkLabel(container, text="Auteur").pack(anchor="w", padx=12, pady=(10, 0))
author_entry = ctk.CTkEntry(container, placeholder_text="Ex : Albert Léberge")
author_entry.pack(padx=12, pady=(4, 0), fill="x")

ctk.CTkLabel(container, text="ISBN").pack(anchor="w", padx=12, pady=(10, 0))
isbn_entry = ctk.CTkEntry(container, placeholder_text="Ex : 978-2-1234-5678-9")
isbn_entry.pack(padx=12, pady=(4, 0), fill="x")

ctk.CTkLabel(container, textvariable=status_text).pack(anchor="w", padx=12, pady=(10, 0))

ctk.CTkLabel(stats_tab, textvariable=stats_text, justify="left", wraplength=440).pack(anchor="w", padx=16, pady=(16, 8))

ctk.CTkLabel(stats_tab, textvariable=disponibles_text).pack(anchor="w", padx=16, pady=(8, 0))
progress_disponibles = ctk.CTkProgressBar(stats_tab, progress_color="#2CC985")
progress_disponibles.set(0)
progress_disponibles.pack(fill="x", padx=16, pady=(4, 8))

ctk.CTkLabel(stats_tab, textvariable=indisponibles_text).pack(anchor="w", padx=16, pady=(8, 0))
progress_indisponibles = ctk.CTkProgressBar(stats_tab, progress_color="#F45B5B")
progress_indisponibles.set(0)
progress_indisponibles.pack(fill="x", padx=16, pady=(4, 16))

update_stats()

app.mainloop()