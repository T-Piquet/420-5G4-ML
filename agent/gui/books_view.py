"""Vue « Livres » : liste avec cases à cocher, recherche, ajout, suppression, emprunt, retour."""

import tkinter as tk

import customtkinter as ctk

from gui import dialogs

STATUT_DISPONIBLE = "Disponible"

# Couleurs de fond des lignes (mode clair, mode sombre) : lignes alternées + sélection.
ROW_BG_EVEN = ("white", "#232323")
ROW_BG_ODD = ("#ececec", "#2d2d2d")
ROW_BG_SELECTED = ("#cfe2ff", "#1f4e79")

# Couleurs du statut.
COULEUR_DISPONIBLE = ("green", "lightgreen")
COULEUR_EMPRUNTE = ("darkorange", "orange")

# Couleur du texte (mode clair, mode sombre).
TEXT_COLOR = ("black", "white")

TAILLE_POLICE = 15

# Largeurs minimales des colonnes (px) : identiques sur chaque ligne -> colonnes alignées.
COL_CASE_MIN = 48
COL_TITRE_MIN = 220
COL_AUTEUR_MIN = 160
COL_ISBN_MIN = 150
COL_STATUT_MIN = 200
COL_ISBN_PAD_DROITE = 12  # espacement entre ISBN et Statut
LIGNE_PAD_Y = 7           # espace vertical dans une ligne


class BooksView(ctk.CTkFrame):
    """Liste de tous les livres ; les opérations s'appliquent aux ISBN sélectionnés."""

    def __init__(self, master, service):
        super().__init__(master, fg_color="transparent")
        self.service = service

        self._all_books = []       # tous les livres (sans filtre)
        self._selected = set()     # ISBNs sélectionnés via les checkboxes
        self._check_vars = {}      # ISBN -> BooleanVar de la case affichée
        self._row_frames = {}      # ISBN -> tk.Frame de la ligne
        self._row_parity = {}      # ISBN -> 0/1 (lignes alternées)
        self._displayed_count = 0  # nombre de livres affichés après filtre

        self._row_font = ctk.CTkFont(size=TAILLE_POLICE)
        self._header_font = ctk.CTkFont(size=TAILLE_POLICE, weight="bold")

        self._build_top_bar()
        self._build_list()
        self._build_status()

        self.refresh()

    # --- Construction de l'interface ---

    def _build_top_bar(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        top = ctk.CTkFrame(self, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 10))
        top.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            top,
            height=40,
            font=ctk.CTkFont(size=TAILLE_POLICE),
            placeholder_text="Rechercher un livre (titre ou auteur)...",
        )
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 16))
        self.search_entry.bind("<KeyRelease>", self._on_search_changed)

        bouton_font = ctk.CTkFont(size=TAILLE_POLICE, weight="bold")
        symbole_font = ctk.CTkFont(size=20, weight="bold")
        texte_desactive = ("gray45", "gray60")

        self.add_button = ctk.CTkButton(
            top, text="+", width=44, height=40, font=symbole_font,
            command=self._on_add_book)
        self.add_button.grid(row=0, column=1, padx=(0, 8))

        self.delete_button = ctk.CTkButton(
            top, text="-", width=44, height=40, font=symbole_font,
            fg_color=("#c0392b", "#a93226"), hover_color=("#a93226", "#8e2a20"),
            text_color_disabled=texte_desactive, command=self._on_delete_selected)
        self.delete_button.grid(row=0, column=2, padx=(0, 20))

        self.borrow_button = ctk.CTkButton(
            top, text="Emprunter", width=130, height=40, font=bouton_font,
            text_color_disabled=texte_desactive, command=self._on_borrow)
        self.borrow_button.grid(row=0, column=3, padx=(0, 8))

        self.return_button = ctk.CTkButton(
            top, text="Retourner", width=130, height=40, font=bouton_font,
            text_color_disabled=texte_desactive, command=self._on_return)
        self.return_button.grid(row=0, column=4)

    def _build_list(self):
        self.list_frame = ctk.CTkScrollableFrame(self)
        self.list_frame.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 8))
        self.list_frame.grid_columnconfigure(0, weight=1)

    def _build_status(self):
        self.status_label = ctk.CTkLabel(
            self, text="", anchor="w", fg_color="transparent", font=ctk.CTkFont(size=14),
            text_color=("gray30", "gray70"))
        self.status_label.grid(row=2, column=0, sticky="ew", padx=(28, 20), pady=(0, 12))

    # --- Données ---

    def refresh(self):
        """Recharge la liste depuis le service et réapplique la recherche."""
        self._all_books = self.service.list_books()
        self._selected.clear()
        self._apply_search()

    def _filtered_books(self):
        """Recherche par titre ET par auteur (les deux méthodes C++) ; fusion par ISBN."""
        query = self.search_entry.get().strip()
        if not query:
            return list(self._all_books)

        merged = {}
        for book in self.service.search_books_by_title(query):
            merged.setdefault(book.isbn, book)
        for book in self.service.search_books_by_author(query):
            merged.setdefault(book.isbn, book)
        return list(merged.values())

    # --- Rendu ---

    def _on_search_changed(self, *_args):
        self._apply_search()

    def _apply_search(self):
        if not hasattr(self, "list_frame"):
            return
        self._render_books(self._filtered_books())

    def _render_books(self, books):
        for child in self.list_frame.winfo_children():
            child.destroy()
        self._check_vars.clear()
        self._row_frames.clear()
        self._row_parity.clear()

        self._build_header()

        self._displayed_count = len(books)
        if not books:
            tk.Label(
                self.list_frame, text="Aucun livre trouvé.",
                bg=self._mode_color(ROW_BG_EVEN),
                fg=self._mode_color(("gray30", "gray70")), font=self._row_font,
            ).grid(row=1, column=0, sticky="w", padx=8, pady=12)
        else:
            for index, book in enumerate(books):
                self._render_row(index, book)

        self._update_buttons()

    def _build_header(self):
        """En-tête gras, même grille de colonnes que les lignes."""
        hbg = self._mode_color(("gray85", "gray25"))
        hfg = self._mode_color(TEXT_COLOR)
        header = tk.Frame(self.list_frame, bg=hbg)
        header.grid(row=0, column=0, sticky="ew", padx=2, pady=(2, 6))
        self._apply_column_grid(header)

        tk.Label(header, text="", width=1, bg=hbg).grid(row=0, column=0, padx=4, pady=LIGNE_PAD_Y)
        tk.Label(header, text="Titre", anchor="w", font=self._header_font, bg=hbg, fg=hfg).grid(
            row=0, column=1, sticky="nsew", padx=4, pady=LIGNE_PAD_Y)
        tk.Label(header, text="Auteur", anchor="w", font=self._header_font, bg=hbg, fg=hfg).grid(
            row=0, column=2, sticky="nsew", padx=4, pady=LIGNE_PAD_Y)
        tk.Label(header, text="ISBN", anchor="w", font=self._header_font, bg=hbg, fg=hfg).grid(
            row=0, column=3, sticky="nsew", padx=(4, COL_ISBN_PAD_DROITE), pady=LIGNE_PAD_Y)
        tk.Label(header, text="Statut", anchor="w", font=self._header_font, bg=hbg, fg=hfg).grid(
            row=0, column=4, sticky="nsew", padx=4, pady=LIGNE_PAD_Y)

    def _render_row(self, index, book):
        isbn = book.isbn
        self._row_parity[isbn] = index % 2

        bg = self._row_color(isbn)
        row = tk.Frame(self.list_frame, bg=bg)
        row.grid(row=index + 1, column=0, sticky="ew", padx=2, pady=1)
        self._apply_column_grid(row)
        self._row_frames[isbn] = row

        var = tk.BooleanVar(value=isbn in self._selected)
        self._check_vars[isbn] = var

        checkbox = ctk.CTkCheckBox(
            row,
            text="",
            width=24,
            variable=var,
            onvalue=True,
            offvalue=False,
            bg_color=bg,
            command=lambda isbn=isbn: self._toggle_selected(isbn),
        )
        checkbox.grid(row=0, column=0, padx=4, pady=4, sticky="nsew")

        fg = self._mode_color(TEXT_COLOR)
        tk.Label(row, text=book.title, width=1, anchor="w",
                 bg=bg, fg=fg, font=self._row_font).grid(row=0, column=1, sticky="nsew", padx=4, pady=LIGNE_PAD_Y)
        tk.Label(row, text=book.author, width=1, anchor="w",
                 bg=bg, fg=fg, font=self._row_font).grid(row=0, column=2, sticky="nsew", padx=4, pady=LIGNE_PAD_Y)
        tk.Label(row, text=isbn, width=1, anchor="w",
                 bg=bg, fg=fg, font=self._row_font).grid(
                     row=0, column=3, sticky="nsew", padx=(4, COL_ISBN_PAD_DROITE), pady=LIGNE_PAD_Y)

        if book.is_available:
            statut = STATUT_DISPONIBLE
            couleur = self._mode_color(COULEUR_DISPONIBLE)
        else:
            statut = f"Emprunté par {book.borrower_id}" if book.borrower_id else "Emprunté"
            couleur = self._mode_color(COULEUR_EMPRUNTE)
        tk.Label(row, text=statut, width=1, anchor="w",
                 bg=bg, fg=couleur, font=self._row_font).grid(row=0, column=4, sticky="nsew", padx=4, pady=LIGNE_PAD_Y)

    def _apply_column_grid(self, frame):
        """Grille de colonnes IDENTIQUE pour l'en-tête et chaque ligne -> colonnes alignées."""
        frame.grid_columnconfigure(0, weight=0, minsize=COL_CASE_MIN)
        frame.grid_columnconfigure(1, weight=3, minsize=COL_TITRE_MIN)
        frame.grid_columnconfigure(2, weight=2, minsize=COL_AUTEUR_MIN)
        frame.grid_columnconfigure(3, weight=0, minsize=COL_ISBN_MIN)
        frame.grid_columnconfigure(4, weight=0, minsize=COL_STATUT_MIN)

    # --- Sélection ---

    def _toggle_selected(self, isbn):
        var = self._check_vars.get(isbn)
        if var is not None and var.get():
            self._selected.add(isbn)
        else:
            self._selected.discard(isbn)
        self._refresh_row_color(isbn)
        self._update_buttons()

    # --- Couleurs des lignes ---

    def _mode_color(self, light_dark):
        """Choisit la couleur claire ou sombre selon le mode customtkinter actif."""
        dark = ctk.get_appearance_mode().lower() == "dark"
        return light_dark[1] if dark else light_dark[0]

    def _row_color(self, isbn):
        """Couleur de fond d'une ligne : sélection > lignes alternées ; dépend du mode."""
        if isbn in self._selected:
            return self._mode_color(ROW_BG_SELECTED)
        if self._row_parity.get(isbn, 0) == 1:
            return self._mode_color(ROW_BG_ODD)
        return self._mode_color(ROW_BG_EVEN)

    def _refresh_row_color(self, isbn):
        row = self._row_frames.get(isbn)
        if row is not None:
            self._set_row_bg(row, self._row_color(isbn))

    def _set_row_bg(self, row, color):
        """Recolore une ligne et toutes ses cellules (tk.Frame/tk.Label + CTkCheckBox)."""
        row.configure(bg=color)
        for child in row.winfo_children():
            if isinstance(child, ctk.CTkCheckBox):
                child.configure(bg_color=color)
            else:
                child.configure(bg=color)

    def _set_appearance_mode(self, mode_string):
        """Re-render la liste quand le mode clair/sombre change."""
        super()._set_appearance_mode(mode_string)
        if hasattr(self, "list_frame"):
            self._apply_search()

    def _update_buttons(self):
        if not hasattr(self, "delete_button"):
            return
        state = "normal" if self._selected else "disabled"
        for button in (self.delete_button, self.borrow_button, self.return_button):
            button.configure(state=state)

        if hasattr(self, "status_label"):
            self.status_label.configure(
                text=f"{self._displayed_count} livres affichés / {len(self._all_books)}"
            )

    def _selected_isbns(self):
        return sorted(self._selected)

    # --- Actions ---

    def _on_add_book(self):
        dialogs.AddBookDialog(self.winfo_toplevel(), self.service, on_added=self.refresh)

    def _on_delete_selected(self):
        isbns = self._selected_isbns()
        if not isbns:
            return
        selected_books = [book for book in self._all_books if book.isbn in self._selected]
        dialogs.ConfirmDeleteDialog(
            self.winfo_toplevel(),
            isbns,
            books=selected_books,
            on_confirm=self._delete_isbns,
        )

    def _delete_isbns(self, isbns):
        failed = [isbn for isbn in isbns if not self.service.remove_book(isbn)]
        self.refresh()
        parent = self.winfo_toplevel()
        if failed:
            dialogs.show_failure(
                "Suppression incomplète",
                "Certains livres n'ont pas pu être supprimés : " + ", ".join(failed),
                parent=parent,
            )

    def _on_borrow(self):
        if not self._selected:
            return
        dialogs.UserPickerDialog(
            self.winfo_toplevel(), self.service, on_select=self._borrow_selected
        )

    def _borrow_selected(self, user_id):
        isbns = self._selected_isbns()
        if not isbns:
            return
        failed = [isbn for isbn in isbns if not self.service.checkout(isbn, user_id)]
        self.refresh()
        parent = self.winfo_toplevel()
        if failed:
            dialogs.show_failure(
                "Emprunt impossible",
                "Certains livres n'ont pas pu être empruntés (déjà empruntés, "
                "inconnus ou utilisateur inconnu) : " + ", ".join(failed),
                parent=parent,
            )

    def _on_return(self):
        isbns = self._selected_isbns()
        if not isbns:
            return
        failed = [isbn for isbn in isbns if not self.service.return_book(isbn)]
        self.refresh()
        parent = self.winfo_toplevel()
        if failed:
            dialogs.show_failure(
                "Retour impossible",
                "Certains livres n'ont pas pu être retournés (déjà disponibles "
                "ou inconnus) : " + ", ".join(failed),
                parent=parent,
            )
