# Progrès — ajout d'un livre

Dernière mise à jour : 2026-11-29

Code concerné : `agent/app.py`

## Étape actuelle

L'interface CustomTkinter de l'ajout d'un livre est en place, avec un onglet pour le formulaire et un onglet pour les statistiques.

## Fait

- Titre principal `Bibliothèque`, centré, en gras.
- Fenêtre principale dimensionnée à `500x470`.
- `CTkTabview` avec deux onglets : `Ajout d'un livre` et `Statistiques`.
- Conteneur blanc `CTkFrame` pour le formulaire dans l'onglet `Ajout d'un livre`.
- Bouton `Ajouter un livre` placé au-dessus des champs, aligné à droite.
- Trois champs avec sous-titre au-dessus et exemple dans le champ :
  - `Titre du livre` : `Ex : La Scouine`
  - `Auteur` : `Ex : Albert Léberge`
  - `ISBN` : `Ex : 978-2-1234-5678-9`
- Case à cocher `Disponible`, cochée par défaut et réinitialisée après chaque ajout.
- Fonction `add_book()` : lecture des champs, ajout dans la liste `books` avec l'état de disponibilité, vidage des champs, mise à jour du statut et des statistiques.
- Fonction `update_stats()` : total des livres, nombre de livres disponibles, nombre de livres non disponibles et liste des titres dans chaque catégorie.
- Label de statut relié à `status_text` : plus de référence à `status_label` non défini.

## À corriger

- La logique d'ajout n'est pas encore reliée à la bibliothèque C++ ni à la sauvegarde des données.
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
