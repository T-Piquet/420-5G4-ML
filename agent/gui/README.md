# Interface graphique

L'interface est écrite en Python avec CustomTkinter. Elle utilise le module
C++ `bibliotheque_core_py`, compilé avec pybind11.

## Dépendances système

- Python avec Tkinter (`python3-tk` sur Debian/Ubuntu).
- Les en-têtes de développement Python pour compiler le binding
  (`python3-dev` sur Debian/Ubuntu, `python3-devel` sur Fedora).
- Un compilateur C++17 et CMake ne sont pas nécessaires pour le binding :
  il est compilé directement par `setup.py`.

## Installation des dépendances Python

Depuis la racine du dépôt :

```bash
.venv/bin/python -m pip install -r agent/gui/requirements.txt
```

## Compilation du binding

Depuis `agent/` :

```bash
../.venv/bin/python bindings/setup.py build_ext \
  --build-lib build/python \
  --build-temp build/pybind11-tmp
```

Le module est produit dans `agent/build/python/`. `app.py` ajoute
automatiquement ce répertoire à `sys.path`.

## Lancement

Toujours depuis `agent/` :

```bash
../.venv/bin/python gui/app.py
```

## Remarques

- Le CLI existant et les sources C++ existantes ne sont pas modifiés.
- Le backend est le binding minimal `bindings/bindings.cpp`.
- La validation des ajouts est faite côté Python : un ISBN doit contenir
  exactement 13 chiffres et un identifiant utilisateur doit respecter le
  format `USR` + 3 chiffres (ex. `USR001`).
- Les fichiers `.backup` existants sont remplacés automatiquement à chaque
  nouvelle sauvegarde.
- Le répertoire de données est fixé à `agent/data` par l'interface.
