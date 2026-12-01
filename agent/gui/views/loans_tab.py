import customtkinter as ctk


class LoansTab(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        ctk.CTkLabel(
            self,
            text="Gestion des emprunts",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(pady=(20, 8))
        ctk.CTkLabel(self, text="À venir (Lot 9)").pack()

    def refresh(self):
        pass
