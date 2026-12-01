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

Le bouton `Charger` lit `data/books.txt` et `data/users.txt` via le C++ et affiche les statistiques puis les livres. L'application ne sauvegarde pas les données.
