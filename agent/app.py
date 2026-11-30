import customtkinter as ctk
import tkinter as tk

ctk.set_appearance_mode("System")
app = ctk.CTk()
app.title("Bibliothèque")
app.geometry("500x430")

books = []
users = []
status_text = ctk.StringVar(value="")
user_status_text = ctk.StringVar(value="")
stats_text = ctk.StringVar(value="")
disponibles_text = ctk.StringVar(value="Livres disponibles : 0 (0 %)")
indisponibles_text = ctk.StringVar(value="Livres non disponibles : 0 (0 %)")
search_criteria = ctk.StringVar(value="Titre")
availability_filter = ctk.StringVar(value="Tous")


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


def show_search_message(message):
    for widget in search_results_frame.winfo_children():
        widget.destroy()
    ctk.CTkLabel(search_results_frame, text=message, justify="left", wraplength=440).pack(anchor="w")


def search_books():
    query = search_entry.get().strip().lower()
    if query:
        index = 0 if search_criteria.get() == "Titre" else 1
        resultats = [book for book in books if query in book[index].lower()]
        message = "Aucun livre trouvé."
    else:
        resultats = books
        message = "Aucun livre ajouté."

    if availability_filter.get() == "Disponibles":
        resultats = [book for book in resultats if book[3]]
        message = "Aucun livre disponible."

    if not resultats:
        show_search_message(message)
        return

    for widget in search_results_frame.winfo_children():
        widget.destroy()

    for book in resultats:
        row = ctk.CTkFrame(search_results_frame, fg_color="transparent")
        row.pack(fill="x", pady=2)
        if book[3]:
            ctk.CTkLabel(row, text="●", text_color="#2CC985", width=12).pack(side="left", padx=(0, 6))
        else:
            ctk.CTkLabel(row, text="●", text_color="#F45B5B", width=12).pack(side="left", padx=(0, 6))
        ctk.CTkLabel(row, text=f"{book[0]} — {book[1]}", justify="left", wraplength=300).pack(side="left", fill="x", expand=True)
        ctk.CTkButton(
            row,
            text="Emprunter" if book[3] else "Emprunté",
            state="normal" if book[3] else "disabled",
            command=lambda isbn=book[2]: borrow_book(isbn),
        ).pack(side="right", padx=(8, 0))


def add_book():
    t = title_entry.get().strip()
    a = author_entry.get().strip()
    i = isbn_entry.get().strip()
    if t and a and i:
        books.append((t, a, i, True, ""))
        status_text.set("Ajouté !")
        update_stats()
        search_books()
        title_entry.delete(0, "end")
        author_entry.delete(0, "end")
        isbn_entry.delete(0, "end")


def update_users():
    for widget in users_frame.winfo_children():
        widget.destroy()
    if not users:
        ctk.CTkLabel(users_frame, text="Aucun utilisateur ajouté.", justify="left").pack(anchor="w")
        return
    for user in users:
        ctk.CTkLabel(users_frame, text=f"{user[0]} — {user[1]}", justify="left", wraplength=400).pack(anchor="w", pady=2)


def generate_user_id():
    numeros = [int(user[1][3:]) for user in users if user[1].startswith("USR") and user[1][3:].isdigit()]
    return f"USR{max(numeros, default=0) + 1:03d}"


def add_user():
    nom = name_entry.get().strip()
    if not nom:
        user_status_text.set("Nom requis.")
        return
    identifiant = generate_user_id()
    users.append((nom, identifiant))
    user_status_text.set(f"Ajouté ! ID : {identifiant}")
    name_entry.delete(0, "end")
    update_users()


def return_book():
    dialog = ctk.CTkInputDialog(text="ISBN du livre à retourner :", title="Retourner un livre")
    isbn = dialog.get_input()
    if not isbn:
        return

    isbn = isbn.strip()
    for index, book in enumerate(books):
        if book[2] == isbn:
            if book[3]:
                tk.messagebox.showinfo("Retour de livre", "Ce livre est déjà disponible.")
                return
            books[index] = (book[0], book[1], book[2], True, "")
            update_stats()
            search_books()
            tk.messagebox.showinfo("Retour de livre", "Livre retourné avec succès !")
            return

    tk.messagebox.showerror("Retour de livre", "Livre introuvable.")


def borrow_book(isbn):
    book = next((book for book in books if book[2] == isbn), None)
    if not book:
        tk.messagebox.showerror("Emprunt de livre", "Livre introuvable.")
        return
    if not book[3]:
        tk.messagebox.showinfo("Emprunt de livre", "Ce livre est déjà emprunté.")
        return

    dialog = ctk.CTkInputDialog(text="3 derniers chiffres de l'ID utilisateur (ex : 001) :", title="Emprunter un livre")
    saisie = dialog.get_input()
    if not saisie:
        return

    saisie = saisie.strip().upper()
    if saisie.isdigit():
        identifiant = f"USR{saisie[-3:].zfill(3)}"
    elif saisie.startswith("USR") and saisie[3:].isdigit():
        identifiant = f"USR{saisie[3:][-3:].zfill(3)}"
    else:
        tk.messagebox.showerror("Emprunt de livre", "ID utilisateur invalide.")
        return

    if not any(user[1] == identifiant for user in users):
        tk.messagebox.showerror("Emprunt de livre", "Utilisateur introuvable.")
        return

    index = books.index(book)
    books[index] = (book[0], book[1], book[2], False, identifiant)
    update_stats()
    search_books()
    tk.messagebox.showinfo("Emprunt de livre", "Livre emprunté avec succès !")


header = ctk.CTkFrame(app, fg_color="transparent")
header.pack(fill="x", padx=16, pady=(16, 0))
header.grid_columnconfigure(0, weight=1)
header.grid_columnconfigure(2, weight=1)
ctk.CTkLabel(header, text="Bibliothèque", font=ctk.CTkFont(size=20, weight="bold")).grid(row=0, column=1)
ctk.CTkButton(header, text="Retourner un livre", command=return_book).grid(row=0, column=2, sticky="e")

ONGLETS_GRIS_PA = ("Ajout d'un livre", "Recherche")
COULEUR_GRIS_PA = "#E5E5E5"


def colorer_onglets():
    couleur_texte = tabview._segmented_button._apply_appearance_mode(tabview._segmented_button._sb_unselected_color)
    for nom in ONGLETS_GRIS_PA:
        bouton = tabview._segmented_button._buttons_dict.get(nom)
        if bouton:
            bouton.configure(
                fg_color=COULEUR_GRIS_PA,
                hover_color=COULEUR_GRIS_PA,
                text_color=couleur_texte,
            )


tabview = ctk.CTkTabview(app, command=colorer_onglets)
tabview.pack(padx=16, pady=(8, 16), fill="both", expand=True)

add_tab = tabview.add("Ajout d'un livre")
stats_tab = tabview.add("Statistiques")
search_tab = tabview.add("Recherche")
users_tab = tabview.add("Utilisateurs")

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

filtres = ctk.CTkFrame(search_tab, fg_color="transparent")
filtres.pack(fill="x", padx=16, pady=(16, 0))

ctk.CTkLabel(filtres, text="Chercher par").pack(side="left")
ctk.CTkOptionMenu(filtres, variable=search_criteria, values=["Titre", "Auteur"], command=lambda _: search_books()).pack(side="left", padx=(8, 16))
ctk.CTkLabel(filtres, text="Disponibilité").pack(side="left")
ctk.CTkOptionMenu(filtres, variable=availability_filter, values=["Tous", "Disponibles"], command=lambda _: search_books()).pack(side="left", padx=(8, 0))

search_entry = ctk.CTkEntry(search_tab, placeholder_text="Titre ou auteur à rechercher")
search_entry.pack(padx=16, pady=(4, 8), fill="x")

ctk.CTkButton(search_tab, text="Rechercher", command=search_books).pack(anchor="e", padx=16, pady=(0, 8))

search_results_frame = ctk.CTkFrame(search_tab, fg_color="transparent")
search_results_frame.pack(fill="x", padx=16, pady=(8, 16))

users_container = ctk.CTkFrame(users_tab, fg_color="white")
users_container.pack(padx=12, pady=12, fill="both", expand=True)

ctk.CTkButton(users_container, text="Ajouter un utilisateur", command=add_user).pack(anchor="e", padx=12, pady=(12, 0))

ctk.CTkLabel(users_container, text="Nom").pack(anchor="w", padx=12, pady=(12, 0))
name_entry = ctk.CTkEntry(users_container, placeholder_text="Ex : Marie Dubois")
name_entry.pack(padx=12, pady=(4, 0), fill="x")

ctk.CTkLabel(users_container, textvariable=user_status_text).pack(anchor="w", padx=12, pady=(10, 0))

ctk.CTkLabel(users_container, text="Utilisateurs").pack(anchor="w", padx=12, pady=(12, 0))
users_frame = ctk.CTkFrame(users_container, fg_color="transparent")
users_frame.pack(fill="both", padx=12, pady=(4, 12), expand=True)

update_stats()
search_books()
update_users()
colorer_onglets()

app.mainloop()