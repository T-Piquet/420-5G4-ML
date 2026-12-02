import tkinter.messagebox as messagebox

import customtkinter as ctk

from . import (
    BG,
    BORDER,
    BTN_RADIUS,
    DANGER,
    MUTED,
    SIDEBAR,
    SIDEBAR_HOVER,
    SURFACE,
    TEXT,
    UserRow,
    nav_button,
    primary_button,
    secondary_button,
    section_card,
)


class UtilisateurPage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.selected_id = None
        self.records = []

        self.columnconfigure(0, weight=2)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        header.columnconfigure(1, weight=1)
        ctk.CTkLabel(
            header, text="Utilisateurs", text_color=TEXT
        ).grid(row=0, column=0, sticky="w")
        self.count_label = ctk.CTkLabel(
            header, text="", text_color=MUTED
        )
        self.count_label.grid(row=0, column=1, sticky="w", padx=12)
        nav_button(header, "Retour", command=lambda: self.app.show_page("home")).grid(
            row=0, column=2, sticky="e"
        )

        controls = ctk.CTkFrame(self, fg_color="transparent")
        controls.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        controls.columnconfigure(1, weight=1)
        ctk.CTkLabel(controls, text="Recherche", text_color=MUTED).grid(
            row=0, column=0, sticky="w", padx=(0, 8)
        )
        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh())
        ctk.CTkEntry(
            controls,
            textvariable=self.search_var,
            placeholder_text="Nom, ID, ISBN emprunté...",
            height=38,
            corner_radius=10,
            border_color=BORDER,
        ).grid(row=0, column=1, sticky="ew", padx=(0, 8))
        self.filter_var = ctk.StringVar(value="Tous")
        ctk.CTkSegmentedButton(
            controls,
            values=["Tous", "Avec emprunts", "Sans emprunts"],
            variable=self.filter_var,
            command=lambda _: self._refresh_rows(),
            selected_color=SIDEBAR,
            selected_hover_color=SIDEBAR_HOVER,
            unselected_color=SURFACE,
            unselected_hover_color="#F0F2ED",
            text_color=TEXT,
        ).grid(row=0, column=2, sticky="e")

        self.list_card = section_card(self)
        self.list_card.grid(row=2, column=0, sticky="nsew", padx=(0, 8))
        self.list_card.columnconfigure(0, weight=1)
        self.list_card.rowconfigure(1, weight=1)
        list_head = ctk.CTkFrame(self.list_card, fg_color="transparent")
        list_head.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))
        for col, weight in enumerate((3, 2, 2)):
            list_head.columnconfigure(col, weight=weight)
        for col, text in enumerate(["Nom", "ID", "Emprunts"]):
            ctk.CTkLabel(
                list_head, text=text, text_color=MUTED, anchor="w"
            ).grid(row=0, column=col, sticky="ew", padx=8)
        self.list_container = ctk.CTkScrollableFrame(
            self.list_card, fg_color="transparent", corner_radius=0
        )
        self.list_container.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        self.list_container.columnconfigure(0, weight=1)

        self.form_card = section_card(self)
        self.form_card.grid(row=2, column=1, sticky="nsew", padx=(8, 0))
        self.form_card.columnconfigure(1, weight=1)
        self.form_card.rowconfigure(7, weight=1)

        ctk.CTkLabel(
            self.form_card, text="Détail de l'utilisateur", text_color=TEXT
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(20, 12))

        self.name_var = ctk.StringVar()
        self.id_var = ctk.StringVar()

        self._field("Nom", self.name_var, 1)
        self._field("ID", self.id_var, 2)

        ctk.CTkLabel(self.form_card, text="Emprunts", text_color=TEXT).grid(
            row=3, column=0, sticky="nw", padx=20, pady=8
        )
        self.borrowed_box = ctk.CTkTextbox(
            self.form_card,
            height=80,
            corner_radius=10,
            border_color=BORDER,
            border_width=1,
            fg_color=BG,
            text_color=TEXT,
        )
        self.borrowed_box.grid(row=3, column=1, sticky="ew", padx=(0, 20), pady=8)
        self.borrowed_box.configure(state="disabled")

        actions = ctk.CTkFrame(self.form_card, fg_color="transparent")
        actions.grid(row=4, column=0, columnspan=2, sticky="ew", padx=20, pady=(16, 8))
        actions.columnconfigure(0, weight=1)
        actions.columnconfigure(1, weight=1)
        primary_button(actions, text="Ajouter", command=self.add_user).grid(
            row=0, column=0, sticky="ew", padx=(0, 6)
        )
        self.update_button = primary_button(actions, text="Modifier", command=self.update_user, state="disabled")
        self.update_button.grid(row=0, column=1, sticky="ew", padx=(6, 0))

        secondary = ctk.CTkFrame(self.form_card, fg_color="transparent")
        secondary.grid(row=5, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 8))
        secondary.columnconfigure(0, weight=1)
        secondary.columnconfigure(1, weight=1)
        secondary_button(secondary, text="Réinitialiser", command=self.clear_form).grid(
            row=0, column=0, sticky="ew", padx=(0, 6)
        )
        secondary_button(secondary, text="Enregistrer", command=self.save_data).grid(
            row=0, column=1, sticky="ew", padx=(6, 0)
        )

        self.delete_button = ctk.CTkButton(
            self.form_card,
            text="Supprimer",
            command=self.delete_user,
            state="disabled",
            fg_color=DANGER,
            hover_color="#991B1B",
            text_color="white",
            corner_radius=BTN_RADIUS,
            height=38,
        )
        self.delete_button.grid(row=6, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 8))

        self.feedback = ctk.CTkLabel(
            self.form_card, text="", text_color=MUTED,
            wraplength=320, justify="left"
        )
        self.feedback.grid(row=7, column=0, columnspan=2, sticky="sw", padx=20, pady=(8, 20))

    def _field(self, label, var, row):
        ctk.CTkLabel(self.form_card, text=label, text_color=TEXT).grid(
            row=row, column=0, sticky="w", padx=20, pady=8
        )
        ctk.CTkEntry(
            self.form_card, textvariable=var, height=36, corner_radius=10, border_color=BORDER
        ).grid(row=row, column=1, sticky="ew", padx=(0, 20), pady=8)

    def refresh(self):
        self.records = self.app.controller.user_records()
        self._refresh_rows()

    def sync_selected(self):
        if not self.selected_id:
            return
        record = next(
            (r for r in self.records if r["id"] == self.selected_id), None
        )
        if record is None:
            self.clear_form()
            return
        self._set_borrowed(record.get("borrowed_books") or [])

    def _filtered_records(self):
        q = self.search_var.get().strip().lower()
        mode = self.filter_var.get()
        out = []
        for r in self.records:
            borrowed = r.get("borrowed_books") or []
            haystack = f"{r['name']} {r['id']} {' '.join(borrowed)}".lower()
            if q and q not in haystack:
                continue
            if mode == "Avec emprunts" and not borrowed:
                continue
            if mode == "Sans emprunts" and borrowed:
                continue
            out.append(r)
        return out

    def _refresh_rows(self):
        for child in self.list_container.winfo_children():
            child.destroy()
        rows = self._filtered_records()
        self.count_label.configure(text=f"{len(rows)} utilisateur(s)")
        for i, record in enumerate(rows):
            UserRow(
                self.list_container,
                record,
                on_select=self.select_user,
                selected=record["id"] == self.selected_id,
            ).grid(row=i, column=0, sticky="ew", pady=4)
        if not rows:
            ctk.CTkLabel(
                self.list_container, text="Aucun utilisateur.", text_color=MUTED
            ).grid(row=0, column=0, sticky="w", padx=8, pady=16)

    def select_user(self, user_id):
        for record in self.records:
            if record["id"] == user_id:
                self.selected_id = user_id
                self.name_var.set(record["name"])
                self.id_var.set(record["id"])
                self._set_borrowed(record.get("borrowed_books") or [])
                self.update_button.configure(state="normal")
                self.delete_button.configure(state="normal")
                self.feedback.configure(text="Utilisateur sélectionné.")
                self._refresh_rows()
                return

    def _set_borrowed(self, borrowed):
        text = "\n".join(borrowed) if borrowed else "Aucun livre emprunté."
        self.borrowed_box.configure(state="normal")
        self.borrowed_box.delete("1.0", "end")
        self.borrowed_box.insert("1.0", text)
        self.borrowed_box.configure(state="disabled")

    def clear_form(self):
        self.selected_id = None
        self.name_var.set("")
        self.id_var.set("")
        self._set_borrowed([])
        self.update_button.configure(state="disabled")
        self.delete_button.configure(state="disabled")
        self.feedback.configure(text="")
        self._refresh_rows()

    def read_form(self):
        return {
            "name": self.name_var.get().strip(),
            "id": self.id_var.get().strip(),
        }

    def add_user(self):
        values = self.read_form()
        result = self.app.controller.add_user(values["name"], values["id"])
        if not result.ok:
            messagebox.showerror("Ajout impossible", result.message)
            return
        self.app.refresh_all()
        self.clear_form()
        self.feedback.configure(text=result.message)

    def update_user(self):
        if not self.selected_id:
            messagebox.showwarning("Aucune sélection", "Sélectionnez d'abord un utilisateur dans la liste.")
            return
        values = self.read_form()
        result = self.app.controller.update_user(
            self.selected_id,
            values["name"],
            values["id"],
        )
        if not result.ok:
            messagebox.showerror("Modification impossible", result.message)
            return
        self.app.refresh_all()
        self.clear_form()
        self.feedback.configure(text=result.message)

    def delete_user(self):
        if not self.selected_id:
            messagebox.showwarning("Aucune sélection", "Sélectionnez d'abord un utilisateur dans la liste.")
            return
        if not messagebox.askyesno(
            "Supprimer l'utilisateur",
            "Supprimer cet utilisateur ? Ses livres empruntés seront rendus automatiquement.",
        ):
            return
        result = self.app.controller.remove_user(self.selected_id)
        if not result.ok:
            messagebox.showerror("Suppression impossible", result.message)
            return
        self.app.refresh_all()
        self.app.pages["books"].clear_form()
        self.clear_form()
        self.feedback.configure(text=result.message)

    def save_data(self):
        if self.app.controller.save_with_backup():
            self.feedback.configure(text="Données enregistrées avec une copie .backup.")
            messagebox.showinfo("Sauvegarde", "Données enregistrées avec une copie .backup.")
        else:
            messagebox.showerror("Erreur", "La sauvegarde a échoué.")
