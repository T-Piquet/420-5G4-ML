import customtkinter as ctk
from tkinter import messagebox

class BorrowManagementScreen(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent)

        self.parent = parent

        ctk.CTkLabel(
            self,
            text="Gestion des Emprunts",
            font=("Arial", 20, "bold")
        ).pack(pady=10)

        ctk.CTkLabel(
            self,
            text="ISBN du livre"
        ).pack()

        self.isbn_entry = ctk.CTkEntry(self)
        self.isbn_entry.pack(pady=5)

        ctk.CTkLabel(
            self,
            text="Identifiant utilisateur"
        ).pack()

        self.user_entry = ctk.CTkEntry(self)
        self.user_entry.pack(pady=5)

        self.borrow_button = ctk.CTkButton(
            self,
            text="Emprunter"
        )
        self.borrow_button.pack(pady=10)
        self.borrow_button.configure(command=self.borrow_book)

        self.return_button = ctk.CTkButton(
            self,
            text="Retourner un livre"
        )
        self.return_button.pack(pady=5)
        self.return_button.configure(
            command=self.return_book
        )

        self.back_button = ctk.CTkButton(
            self,
            text="Retour",
            command=self.back_to_main
        )
        self.back_button.pack(pady=10)
        
    def borrow_book(self):
        isbn = self.isbn_entry.get()
        user_id = self.user_entry.get()

        success = self.parent.library.checkOutBook(
            isbn,
            user_id
        )

        if success:
            messagebox.showinfo(
                "Succès",
                "Livre emprunté"
            )
        else:
            messagebox.showerror(
                "Erreur",
                "Emprunt impossible"
            )
            
    def return_book(self):
        isbn = self.isbn_entry.get()

        success = self.parent.library.returnBook(
            isbn
        )

        if success:
            messagebox.showinfo(
                "Succès",
                "Livre retourné"
            )
        else:
            messagebox.showerror(
                "Erreur",
                "Retour impossible"
            )

    def back_to_main(self):
        self.destroy()

        self.parent.main_frame.pack(
            pady=20,
            padx=30,
            fill="both",
            expand=True
        )