# Application bibliothèque

Interface Python CustomTkinter qui utilise le code C++ via un module pybind11.

## Prérequis
- CMake 3.21+, compilateur C++17 et pybind11 disponible pour CMake.
- Python 3 avec Tkinter. Le devcontainer fournit déjà `python3-pybind11`, `pybind11-dev` et `python3-tk`.

## Construction du module C++
Depuis `agent/` :

```
cmake -S . -B build
cmake --build build
```

Le module Python est généré dans `build/python/`.

## Interface

```
python3 -m pip install -r ui/requirements.txt
python3 ui/app.py
```

L'application s'ouvre sur la page `Accueil` : elle charge `data/books.txt` et `data/users.txt`, affiche les statistiques et la liste des livres. Le bouton `Recharger` relit les fichiers, et `Gérer` ouvre la page de gestion.

La page `Gérer` affiche les livres dans un tableau. Sélectionner une ligne remplit le formulaire pour modifier le livre, ou laisser le formulaire vide et cliquer sur `Ajouter` pour créer un livre. L'ISBN sert de clé : il doit être unique et ne peut pas changer pour un livre déjà emprunté. Un livre emprunté doit référencer un ID présent dans `users.txt`.

Le bouton `Enregistrer` crée des copies `.backup` puis réécrit explicitement `data/books.txt` et `data/users.txt`.
