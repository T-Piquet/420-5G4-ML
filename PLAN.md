# PLAN — Partie 3 : interface graphique

**Objectif :** remplacer l'interface en ligne de commande du projet C++ `agent/` par une interface Python CustomTkinter, en gardant la logique métier en C++ et en la reliant via pybind11.

**Périmètre :** une fenêtre principale avec un menu à gauche, une liste des éléments au centre avec leurs informations, un formulaire à droite pour ajouter ou modifier, et des boutons pour supprimer et actualiser. Le CLI reste disponible pendant la migration pour vérifier le cœur C++.

## 1. Bindings pybind11 + test console

- [x] Extraire une bibliothèque statique `bibliotheque_core` avec `book.cpp`, `user.cpp`, `library.cpp` et `filemanager.cpp`.
- [x] Garder l'exécutable CLI `bibliotheque` avec `main.cpp`, lié à `bibliotheque_core`.
- [x] Ajouter `find_package(pybind11 CONFIG REQUIRED)` et créer le module Python `bibliotheque_cpp` depuis `bindings.cpp`.
- [x] Exposer les classes `Book`, `User`, `Library` et `FileManager`.
- [x] Utiliser `py::return_value_policy::reference_internal` pour les méthodes qui renvoient des pointeurs (`findBookByISBN`, `getAllBooks`, `getAllUsers`).
- [x] Créer `agent/tests/test_bindings.py` avec des assertions simples, sans dépendance à pytest.
- [x] Tester le chargement des données, l'ajout et la suppression d'un livre, puis la sauvegarde et le rechargement.
- [x] Vérifier que le CLI compile et fonctionne toujours.

**Validation :**

```sh
cmake -S agent -B agent/build
cmake --build agent/build
PYTHONPATH=agent/build python3 agent/tests/test_bindings.py
./agent/build/bibliotheque -d agent/data
```

## 2. Squelette visuel CustomTkinter

- [x] Installer `customtkinter` dans l'interpréteur Python qui lancera la GUI (voir `agent/interface/requirements.txt`).
- [x] Créer `agent/interface/main_gui.py`.
- [x] Construire une fenêtre à trois zones : menu à gauche, liste au centre, formulaire à droite.
- [x] Ajouter le menu de sections : `Livres`, `Utilisateurs`, `Emprunts`, `Retours`, `Statistiques`.
- [x] Ajouter une liste scrollable au centre pour les éléments et leurs informations.
- [x] Ajouter un formulaire contextuel à droite avec les boutons `Ajouter`/`Enregistrer`, `Supprimer` et `Actualiser`.
- [x] Brancher la maquette sur le service C++ (voir section 3).

**Validation :** lancer `python3 agent/interface/main_gui.py`, vérifier l'affichage, le redimensionnement et le changement de section.

## 3. Affichage des données C++

- [x] Créer `agent/interface/service.py` pour centraliser l'accès au module `bibliotheque_cpp`.
- [x] Instancier `FileManager` et `Library`, puis appeler `loadLibraryData`.
- [x] Calculer les chemins de `agent/data/` depuis `__file__`, sans dépendre du répertoire courant.
- [x] Afficher les livres : titre, auteur, ISBN, disponibilité et emprunteur éventuel.
- [x] Afficher les utilisateurs : nom, identifiant et nombre d'emprunts.
- [x] Faire en sorte que le bouton `Actualiser` recharge les fichiers et redessine la liste.
- [x] Préremplir le panneau de droite lorsqu'une ligne est sélectionnée.

**Validation :** le nombre d'éléments affichés correspond au test console de la tâche 1. Modifier manuellement `agent/data/books.txt`, cliquer sur `Actualiser` et vérifier la mise à jour.

## 4. Ajout, modification, suppression et validations

- [x] Ajouter un livre avec titre, auteur et ISBN.
- [x] Ajouter un utilisateur avec nom et identifiant.
- [x] Modifier le titre et l'auteur d'un livre, ou le nom d'un utilisateur.
- [x] Garder l'ISBN et l'identifiant utilisateur non modifiables en édition, car ce sont les clés du C++.
- [x] Supprimer un élément avec confirmation.
- [x] Ajouter la méthode manquante `bool Library::removeUser(const string& userId)` et son binding.
- [x] Valider que les champs obligatoires ne sont pas vides.
- [x] Ajouter des docstrings courtes en français et le validateur `champ_texte_est_valide()` dans `main_gui.py`.
- [x] Valider l'unicité de l'ISBN avec `findBookByISBN` et celle de l'identifiant avec `findUserById`.
- [x] Bloquer la suppression d'un livre emprunté.
- [x] Bloquer la suppression d'un utilisateur qui a encore des emprunts.
- [x] Appeler `FileManager::saveLibraryData` après chaque mutation réussie, puis rafraîchir l'affichage.

**Validation :** ajouter un livre, tenter un doublon d'ISBN, modifier un titre, redémarrer la GUI, supprimer un livre disponible, puis vérifier le blocage d'un livre emprunté. Refaire les mêmes scénarios pour les utilisateurs (couvert par `agent/tests/test_service.py`).

## 5. Emprunts, retours et finition

- [x] Ajouter la section `Emprunts` avec sélection d'un utilisateur et d'un livre disponible.
- [x] Appeler `checkOutBook` et afficher un message clair en cas d'échec.
- [x] Ajouter la section `Retours` avec sélection d'un livre actuellement emprunté.
- [x] Appeler `returnBook` et afficher un message clair en cas d'échec.
- [x] Afficher les statistiques : total des livres, disponibles, empruntés et nombre d'utilisateurs.
- [x] Mettre à jour le `README` avec les commandes de compilation et de lancement de la GUI.
- [x] Tester le parcours complet : emprunt, blocage de suppression, retour, redémarrage et actualisation.
- [ ] Optionnel : retirer ou archiver le CLI si la consigne du TP exige uniquement la GUI.

**Validation :** après un emprunt, le livre devient indisponible et apparaît dans les emprunts de l'utilisateur. Après un retour, il redevient disponible. L'état est conservé après redémarrage.

## Contraintes techniques

- Compiler le module pybind11 avec le **même interpréteur Python** que celui qui lance la GUI. Ne pas mélanger les venvs de notebooks en Python 3.14 avec le Python système 3.13.
- Le module généré se trouve dans `agent/build/` : lancer la GUI avec `PYTHONPATH=agent/build`.
- Les règles métier simples restent dans le C++ ; Python gère surtout la saisie, l'affichage et les messages.
- Rester simple : un service Python et une fenêtre suffisent, sans architecture MVC lourde.
