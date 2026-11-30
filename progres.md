# Progrès — ajout d'un livre

Dernière mise à jour : 2026-11-29

Code concerné : `agent/app.py`

## Étape actuelle

L'interface CustomTkinter de la bibliothèque est en place, avec des onglets pour l'ajout d'un livre, les statistiques, la recherche et les utilisateurs.

## Fait

- Titre principal `Bibliothèque`, centré et en gras dans un en-tête, avec un bouton `Retourner un livre` à droite.
- Fenêtre principale dimensionnée à `500x430`.
- `CTkTabview` avec quatre onglets : `Ajout d'un livre`, `Statistiques`, `Recherche` et `Utilisateurs`.
- Les onglets `Ajout d'un livre` et `Recherche` ont un fond gris pale `#E5E5E5` et un texte de la couleur de fond des onglets `Statistiques` et `Utilisateurs`, conservés après chaque changement d'onglet.
- Conteneur blanc `CTkFrame` pour le formulaire dans l'onglet `Ajout d'un livre`.
- Bouton `Ajouter un livre` placé au-dessus des champs, aligné à droite.
- Trois champs avec sous-titre au-dessus et exemple dans le champ :
  - `Titre du livre` : `Ex : La Scouine`
  - `Auteur` : `Ex : Albert Léberge`
  - `ISBN` : `Ex : 978-2-1234-5678-9`
- Les livres ajoutés sont enregistrés comme `(titre, auteur, isbn, disponible, emprunteur)`, disponibles par défaut (`True`) et avec `emprunteur` vide ; la case à cocher a été retirée du formulaire.
- Fonction `add_book()` : lecture des champs, ajout dans la liste `books`, vidage des champs, affichage de `Ajouté !`, mise à jour des statistiques et de la recherche.
- Fonction `update_stats()` : total des livres, pourcentages et barres de progression pour les livres disponibles et non disponibles ; les sections de titres ont été retirées de l'onglet Statistiques.
- Onglet `Recherche` : choix du critère `Titre` ou `Auteur` et filtre de disponibilité `Tous` / `Disponibles`, champ de recherche, bouton `Rechercher` et résultats avec titre et auteur seulement ; champ vide = tous les livres, recherche = filtre par titre ou auteur, un cercle vert `●` précède le titre des livres disponibles, un cercle rouge `●` précède celui des livres empruntés, et un bouton `Emprunter` / `Emprunté` est affiché à côté de chaque livre.
- Label de statut relié à `status_text` : vide au départ, puis `Ajouté !` après un ajout ; le total n'apparaît plus dans la page d'ajout.
- Onglet `Utilisateurs` : formulaire avec seulement `Nom` (`Ex : Marie Dubois`), bouton `Ajouter un utilisateur`, statut dédié, et liste de tous les utilisateurs sous forme `Nom — ID`.
- Fonction `generate_user_id()` : attribue automatiquement l'ID sous la forme `USR001`, `USR002`, etc., en prenant le plus grand numéro existant + 1.
- Fonction `add_user()` : exige le nom, génère l'ID automatiquement, affiche `Ajouté ! ID : USRxxx`, vide le champ et rafraîchit la liste.
- Fonction `return_book()` : bouton dans l'en-tête, saisie de l'ISBN, remise à disponible et effacement de l'emprunteur, puis rafraîchissement des statistiques et de la recherche.
- Fonction `borrow_book()` : bouton `Emprunter` dans chaque résultat, saisie des 3 derniers chiffres de l'ID (`001` devient `USR001`, `USR001` accepté aussi), vérification que l'utilisateur existe, passage du livre à non disponible, enregistrement de l'emprunteur et rafraîchissement des statistiques et de la recherche.

## À corriger

- Les livres ajoutés sont disponibles par défaut ; un emprunt nécessite un utilisateur déjà ajouté dans l'onglet `Utilisateurs` et ses 3 derniers chiffres d'ID.
- Les ajouts de livres et d'utilisateurs ne sont pas encore reliés à la bibliothèque C++ ni à la sauvegarde des données.
- Aucun test automatisé de l'interface n'est en place.
- `customtkinter` n'est pas installé dans l'environnement courant ; seul `py_compile` a pu être vérifié.

## Prochaines étapes

1. Valider les champs, notamment le format de l'ISBN.
2. Permettre de modifier la disponibilité après l'ajout d'un livre.
3. Connecter l'interface aux fonctions C++ existantes.
4. Vérifier l'ajout d'un livre de bout en bout.

## Vérification rapide

Depuis `agent/` :

```bash
python3 -m py_compile app.py
python3 app.py
```
