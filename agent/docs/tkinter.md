# Interface customTkinter

## Structure générale

- Titre au top
- Sidebar à gauche avec les options suivantes:
   - Livres
   - Utilisateurs
   - Statistiques
   - Données
   - Quitter
- Interface vide à droite

Cliquer sur une option remplace le vide dans l'interface par le contenu de l'option designée. Les données sont sauvegardées automatiquement lors de l'appel de la fermeture de l'application (`FileManager.saveLibraryData(library)`).

## Interfaces
### Livres

- Affiche directement la liste de **tous** les livres, chacun avec son statut (disponible / emprunté) et une checkbox pour le sélectionner pour une opération
- Barre de recherche au top permettant de rechercher un livre (recherche par auteur **et** par titre)
- Bouton `+` au top permet d'ajouter un livre (formulaire pop up)
- Bouton `-` au top permet de supprimer un livre (formulaire pop up de confirmation)
- Boutons `Emprunter` et `Retourner` : l'action s'applique à chacun des livres sélectionnés (un appel par ISBN sélectionné). Le bouton `Emprunter` ouvre un pop up pour choisir l'utilisateur (ID).
- Les boutons `Emprunter` et `Retourner` sont désactivés tant qu'aucun livre n'est sélectionné.
- Si l'opération échoue (livre déjà emprunté, ou retour d'un livre disponible), un message d'échec s'affiche.

```mermaid
flowchart LR
    liste["Liste des livres (avec statut)"] --> a1["Library.getAllBooks"]
    recherche["Barre de recherche"] --> a2["Library.searchBooksByTitle"]
    recherche --> a3["Library.searchBooksByAuthor"]
    plus["Bouton +"] --> a4["Library.addBook"]
    emprunter["Bouton emprunter"] --> a5["Library.checkOutBook"]
    retourner["Bouton retourner"] --> a6["Library.returnBook"]
```

---

### Utilisateurs

- Affiche tous les utilisateurs
- Petit bouton + au top permet d'ajouter un utilisateur (formulaire pop up)

```mermaid
flowchart LR
    liste["Liste des utilisateurs"] --> b1["Library.getAllUsers"]
    plus["Bouton +"] --> b2["Library.addUser"]
```

---

### Statistiques

- Affichage des statistiques: Nombre d'utilisateurs, livres disponibles, empruntés

```mermaid
flowchart LR
    s1["Nombre d'utilisateurs"] --> c1["Library.getAllUsers (len)"]
    s2["Livres disponibles"] --> c2["Library.getAvailableBookCount"]
    s3["Livres empruntés"] --> c3["Library.getCheckedOutBookCount"]
```

---

### Données

- Import et export de fichiers CSV : filedialog avec pop up pour échec/succès
- L'import est atomique : au premier conflit, rien n'est ajouté et le pop up d'échec affiche la raison (`Ligne N : ...`, via `FileManager.getLastError`)
- Bouton `Créer une sauvegarde` : enregistre d'abord les données (`saveLibraryData`), puis crée une copie datée (`books_MM_DD_YY_HHMMSS.backup`, jamais écrasée). Le pop up de succès liste les fichiers créés.

```mermaid
flowchart LR
    i1["Importer livres"] --> d1["FileManager.importBooksCSV"]
    i2["Importer utilisateurs"] --> d2["FileManager.importUsersCSV"]
    i1 & i2 -.-> d6["FileManager.getLastError"]
    e1["Exporter livres"] --> d3["FileManager.saveBooksToCSV"]
    e2["Exporter utilisateurs"] --> d4["FileManager.saveUsersToCSV"]
    b1["Créer une sauvegarde"] --> d7["FileManager.saveLibraryData"]
    b1 --> d5["FileManager.createBackup"]
```
