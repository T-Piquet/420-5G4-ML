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

L'application s'ouvre sur la page `Accueil` : elle charge `data/books.txt` et `data/users.txt`, affiche une liste de livres et un bouton `Recharger`. Une barre de navigation en haut avec des boutons classiques permet de passer aux pages `Livres` et `Utilisateurs`.

La page `Livres` présente la liste des livres à gauche et un panneau détail/édition à droite. La recherche et les filtres réduisent la liste. Sélectionner une ligne remplit le formulaire pour modifier le livre, ou laisser le formulaire vide et cliquer sur `Ajouter` pour créer un livre. L'ISBN sert de clé : il doit être unique et ne peut pas changer pour un livre déjà emprunté. Un livre emprunté doit référencer un ID présent dans `users.txt`.

La page `Utilisateurs` suit la même disposition. L'ID sert de clé ; il est verrouillé si l'utilisateur a des emprunts. Supprimer un utilisateur rend automatiquement ses livres.

Le bouton `Enregistrer` crée des copies `.backup` puis réécrit explicitement `data/books.txt` et `data/users.txt`.
