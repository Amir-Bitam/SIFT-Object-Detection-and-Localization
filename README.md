# TAI · Reconnaissance et localisation avec SIFT

**Projet de départ pour trois personnes.** Le chargement, SIFT, le matching du TP6, les formats de données, les commandes et les tests sont prêts. Les fonctions marquées `TODO` exposent le travail à réaliser. [Répartition détaillée et critères de validation](TRINOME.md).

## Lancer le projet

Décompressez le ZIP, puis ouvrez le dossier **TAI** dans VS Code. Exécutez les commandes depuis ce dossier. Python 3.11 ou 3.12 est conseillé. Sous Windows avec PowerShell, vous pouvez utiliser l’environnement isolé suivant.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py verifier
```

Dans VS Code, exécutez « Python · Select Interpreter », choisissez le Python de `.venv` et ouvrez un nouveau terminal. Si l’activation échoue, remplacez `python` par `.\.venv\Scripts\python.exe` dans les commandes. Sur macOS ou Linux, utilisez `python3 -m venv .venv`, puis `source .venv/bin/activate` et `python -m pip install -r requirements.txt`.

Le contrôle doit trouver **15 classes, 396 références, 154 scènes et 632 annotations**. Les images du TP6 et les trois scènes fictives d’évaluation sont isolées du dataset.

## Commencer à trois dès maintenant

| Membre | Fichier à compléter | Démonstration autonome | Tests de sa partie |
|---|---|---|---|
| A · détection | [a_detection.py](a_detection.py) | `python main.py tp6` | `python -m unittest tests.test_a -v` |
| B · recherche et images | [b_recherche.py](b_recherche.py) | `python -m tests.test_b` | `python -m unittest tests.test_b -v` |
| C · métriques et essais | [c_evaluation.py](c_evaluation.py) | `python -m tests.test_c` | `python -m unittest tests.test_c -v` |

Les aperçus de B et C utilisent des données fictives. Le premier appel à une fonction inachevée affiche son identifiant. Dans chaque fonction, remplacez le `raise NotImplementedError` par votre implémentation en gardant la signature et le format de retour. Un rejet normal du détecteur renvoie `None`.

```bash
python -m unittest discover -v
```

Au départ, **9 contrôles passent et 13 sont en attente**. Le mot `skipped` signale une fonction inachevée. Un test qui échoue après remplacement du squelette indique un comportement à vérifier. La cible commune est 22 tests réussis, zéro test ignoré, puis une vérification visuelle et une évaluation réelle. Les tests de liaison utilisent des réponses simulées.

## Fichiers communs déjà fournis

| Fichier ou dossier | Fonction |
|---|---|
| [main.py](main.py) | Arguments, pré-calcul en mémoire et raccordement des trois modules |
| [commun.py](commun.py) | Chemins, réglages, détection, catalogue, lecture et export |
| [requirements.txt](requirements.txt) | OpenCV et NumPy |
| [tests](tests/) | Un jeu de tests par membre et un contrôle des échanges |
| [exemples](exemples/) | Les deux photos du TP6 personnel et les CSV fictifs |
| [Dataset](Dataset/) | Copie intacte du dossier fourni, avec Object, Scenes et annotations_important.csv |
| Résultats | Dossier de sortie créé automatiquement au besoin |
| .gitignore | Exclut les données, résultats et fichiers locaux du suivi Git |

## Commandes à débloquer

**A seul** peut tester la décision et le score sur le tableau du TP6. L’option `--images` ajoutera les deux visuels une fois B3 terminé.

```bash
python main.py paire exemples/tp6/obj.jpg exemples/tp6/sce.jpg --nom Tableau
```

**A et B** peuvent ensuite montrer les trois recherches. Une référence particulière peut échouer même si une autre vue de la classe fonctionne.

```bash
python main.py paire Dataset/Object/Assiette/004.png Dataset/Scenes/10006-color.png --images
python main.py nom "Bol Jaune" Dataset/Scenes/10006-color.png
python main.py scene Dataset/Scenes/10006-color.png
python main.py lot
```

Le lot final doit créer `Résultats/lot/matching` et `Résultats/lot/localisation`, avec une image de chaque type par scène, puis `predictions.csv` et `scenes.csv`. Les modes individuels utilisent leurs propres dossiers. Un nouveau lancement dans le même mode peut remplacer les sorties précédentes. Archivez les essais que vous souhaitez garder.

**Avant le lancement complet**, vérifiez ensemble les trois premières scènes avec `python main.py pilote`. Cette commande utilise A, B et C et sauvegarde ses fichiers dans `Résultats/pilote`.

**C** peut évaluer le lot dès que les deux CSV sont disponibles, même sur un autre ordinateur. Les essais de réglage ont leur propre dossier.

```bash
python main.py eval
python main.py essais
```

`eval` vérifie que les 154 scènes ont toutes été traitées et doit produire `global.csv` et `par_classe.csv`. Pour le mini-exercice autonome, utilisez uniquement `python -m tests.test_c`. Le tableau comparatif des essais reste à implémenter dans C5.

## Pour travailler avec Git

Distribuez le ZIP complet aux trois membres. Une personne initialise le dépôt commun à partir de ce dossier. Chaque membre crée sa branche à partir du même premier commit et conserve son propre dossier Dataset en local. Les exemples du TP6 proviennent des supports de cours. Gardez le dépôt privé si vous n’avez pas l’autorisation de les publier. Un clone seul ne contient pas le dataset ignoré par Git.
