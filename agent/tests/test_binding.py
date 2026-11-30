from pathlib import Path

import bibliotheque_cpp

donnees = Path(__file__).resolve().parents[1] / "data"
biblio = bibliotheque_cpp.Library()
fichier = bibliotheque_cpp.FileManager(str(donnees / "books.txt"), str(donnees / "users.txt"))
print("Donnees chargees :", fichier.loadLibraryData(biblio))

livre = biblio.findBookByISBN("9782070612758")
print("Livre trouve :", livre.getTitle(), "-", livre.getAuthor())

print("Livres :", biblio.getTotalBooks(), "| disponibles :", biblio.getAvailableBookCount())
