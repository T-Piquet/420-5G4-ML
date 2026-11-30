# Interface CLI
## Relations entre l'interface et le code C++
```mermaid
flowchart LR
    subgraph CLI["Menu CLI (main.cpp)"]
        m1["1 Ajouter un livre"]
        m2["2 Supprimer un livre"]
        m3["3-4 Rechercher titre / auteur"]
        m5["5-6 Afficher tous / disponibles"]
        m7["7 Ajouter un utilisateur"]
        m8["8 Afficher les utilisateurs"]
        m9["9 Emprunter"]
        m10["10 Retourner"]
        m11["11 Statistiques"]
        m12["12-13 Sauvegarder / backup daté"]
        m14["14-15 Import / export CSV"]
    end

    subgraph CPP["API C++"]
        f1["Library.addBook"]
        f2["Library.removeBook"]
        f3["Library.searchBooksByTitle / ByAuthor"]
        f5["Library.getAllBooks / getAvailableBooks"]
        f7["Library.addUser"]
        f8["Library.getAllUsers"]
        f9["Library.checkOutBook"]
        f10["Library.returnBook"]
        f11["Library.getTotalBooks / getAvailableBookCount / getCheckedOutBookCount"]
        f12["FileManager.saveLibraryData / createBackup"]
        f14["FileManager.import*CSV / save*ToCSV"]
    end

    m1 --> f1
    m2 --> f2
    m3 --> f3
    m5 --> f5
    m7 --> f7
    m8 --> f8
    m9 --> f9
    m10 --> f10
    m11 --> f11
    m12 --> f12
    m14 --> f14
```
