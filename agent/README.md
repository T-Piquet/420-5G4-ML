# Construire le projet

Vous pouvez utiliser un dev container de base C++ de VS Code.
Le projet utilise CMake (>= 3.21), pensez à l'inclure dans votre dev container.

Pour l'interface graphique, Python 3 (avec les en-têtes de développement) et `PySide6` sont requis. `pybind11` est détecté automatiquement ou téléchargé par CMake lors de la configuration.

Voici les lignes de commandes pour compiler le projet (l'exécutable CLI `bibliotheque` et le module Python `bibliotheque_py`) :

```bash
cmake -B build
cmake --build build -j
```

> Si vous souhaitez compiler uniquement la version CLI sans les bindings Python :
>
> ```bash
> cmake -B build -DBUILD_PYTHON_BINDINGS=OFF
> cmake --build build -j
> ```

# Répertoire `data`

Il contient 2 fichiers `books.txt` et `users.txt` que vous pouvez utiliser pour tester votre code.
Pour la version CLI, passez le chemin vers le répertoire `data` :

```bash
./build/bibliotheque -d data
```

# Interface graphique (`gui.py`)

## Lancer l'interface

Depuis le répertoire `agent/` (après avoir compilé `bibliotheque_py` dans `build/`) :

```bash
python3 gui.py
```

Par défaut, l'interface charge automatiquement le dossier `data/` s'il existe. Vous pouvez aussi spécifier un autre répertoire de données :

```bash
python3 gui.py -d <chemin_vers_data>
```

L'interface utilise **X11 (`xcb`)** par défaut. Pour forcer un autre backend Qt (ex. Wayland), définissez `QT_QPA_PLATFORM` :

```bash
QT_QPA_PLATFORM=wayland python3 gui.py
```

## Utilisation de l'interface

- **Données & Fichiers** (barre du haut) :
    - **Choisir dossier...** : sélectionne un répertoire contenant `books.txt` et `users.txt` et charge les données.
    - **Sauvegarder** : enregistre l'état actuel dans `books.txt` et `users.txt`.
    - **Créer une sauvegarde** : crée les fichiers `.backup` dans le répertoire actif.
    - À la fermeture de la fenêtre, les données sont sauvegardées automatiquement si un répertoire est chargé.
- **Statistiques de la Bibliothèque** : affiche en temps réel le nombre total de livres, disponibles, empruntés et d'utilisateurs.
- **Onglet `Livres`** :
    - **Rechercher** : filtre par `Titre` ou `Auteur`, avec l'option **Disponibles seulement** et le bouton **Tout afficher** pour réinitialiser.
    - **Ajouter un livre** : ouvre un formulaire (Titre, Auteur, ISBN).
    - **Supprimer le livre** : supprime le livre sélectionné dans le tableau.
    - **Emprunter** : prête le livre sélectionné à un utilisateur (par sélection ou saisie de son ID).
    - **Retourner** : enregistre le retour du livre sélectionné.
- **Onglet `Utilisateurs`** :
    - Affiche la liste des utilisateurs (`ID`, `Nom`, nombre de livres empruntés et `ISBNs`).
    - **Ajouter un utilisateur** : ouvre un formulaire (Nom, ID utilisateur).
