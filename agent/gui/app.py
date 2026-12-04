import customtkinter as ctk

ctk.set_appearance_mode("system")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Ma bibliothèque")
        self.geometry("900x600")
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        self.tabs = ctk.CTkTabview(self, command=self.on_tab_change, corner_radius=0)
        self.tabs.grid(row=0, column=0, sticky="nsew")
        
        self.tab_accueil = self.tabs.add("Accueil")
        self.tab_livres = self.tabs.add("Livres")
        self.tab_utilisateurs = self.tabs.add("Utilisateurs")
        self.tab_emprunts = self.tabs.add("Emprunts")
        self.tab_stats = self.tabs.add("Statistiques")
        
        self.tabs.set("Accueil")
        self._construire_accueil()
        
    def _construire_accueil(self):
        self.tab_accueil.grid_columnconfigure(0, weight=1)
        self.tab_accueil.grid_rowconfigure(1, weight=1)
        titre = ctk.CTkLabel(self.tab_accueil, text="La bibliothèque")
        titre.grid(row=1, column=1, padx=5, pady=(0, 5))
        
    def on_tab_change(self):
        print("Onglet actif: ", self.tabs.get())
        
app = App()
app.mainloop()