# Organisation du trinôme

Lancez chacun votre atelier du [README](README.md). Vous pouvez travailler en parallèle jusqu’à la première intégration. Utilisez les lettres A, B et C pour choisir les rôles. Chacun modifie son module et peut étoffer son propre fichier de tests.

| Étape | A · Détection | B · Généralisation | C · Évaluation |
|---|---|---|---|
| Démarrage autonome | A1 sur des points connus | B1 et B2 avec le faux détecteur | C1 et C2 sur des boîtes connues |
| Développement autonome | A2 et A3 sur la paire du TP6 | B3 et B4 sur des résultats fictifs | C3 et C4 sur le mini-CSV, C5 avec le faux lot |
| Premier raccordement | Inspecter les points retenus | Lancer une scène puis un petit lot | Contrôler le CSV et expliquer chaque erreur |
| Validation | Corriger les projections, essayer A4 | Vérifier les deux images et les temps | Comparer les réglages et lancer l’évaluation finale |

## A · L’objet est-il présent, et où ?

**Fichiers** — `a_detection.py` et `tests/test_a.py`. Branche suggérée `feature/detection`.

Le TP6 personnel est adapté dans `preparer` et `apparier`. Chaque vue conserve l’image couleur et les caractéristiques obtenues en niveaux de gris. KNN recherche les deux meilleurs voisins de chaque point de référence. Lowe retire les voisins ambigus. Une correspondance locale ne suffit pas à prouver la présence de l’objet.

1. **A1** — Chercher une homographie robuste avec RANSAC. Projeter les quatre coins dans le même ordre. Retourner les coins et le masque des inliers. En cas d’échec, retourner `None`. Le premier test contient six correspondances cohérentes et un intrus.
2. **A2** — Éliminer les projections impossibles avant de construire la boîte. Tester notamment une projection qui s’écrase en ligne, comme le faux bol jaune montré vers 05:47. Les coins suivent l’ordre (x, y), les tailles d’images suivent (hauteur, largeur).
3. **A3** — Comparer les candidats avec un score croissant quand les preuves s’améliorent. Commencer par le nombre d’inliers multiplié par leur proportion. Le score reste une mesure de classement. Expliquer pourquoi cinq inliers sur six et cinq sur cinquante ne se valent pas.
4. **A4, facultatif** — Si C observe des confusions de couleurs, tester une comparaison HSV sur la région prédite. Pour les surfaces courbes, comparer éventuellement une transformation affine partielle à l’homographie. Mesurer l’effet de chaque changement séparément.

**Prêt pour B** quand une paire positive donne une boîte valide et des correspondances exploitables, une image sans points renvoie `None` et les tests de A passent. Garder une paire négative réelle pour l’oral.

## B · De la référence unique aux 154 scènes

**Fichiers** — `b_recherche.py` et `tests/test_b.py`. Branche suggérée `feature/recherche`.

Le test fournit un faux détecteur et une banque de références fictives. Deux vues annoncent la classe Alpha avec des scores différents, une référence ne trouve rien et une autre annonce Beta. Aucun appel au module de A n’est nécessaire. Les coordonnées d’exercice sont arbitraires.

1. **B1** — Retenir le meilleur candidat par classe. Dans le CSV fourni, chaque couple scène et catégorie apparaît au plus une fois. Cette hypothèse simplifie le projet actuel. Si plusieurs exemplaires d’une même classe sont autorisés plus tard, revoir cette règle et envisager une suppression des doublons par recouvrement.
2. **B2** — Utiliser seulement les références de la classe demandée en mode nom. En mode scène, parcourir la banque entière. Ignorer les réponses `None`. Ne pas rejeter deux objets différents uniquement parce que leurs boîtes se chevauchent.
3. **B3** — Composer le montage sur une seule image. Conserver le rapport largeur/hauteur des vignettes. Réutiliser les boîtes de `annoter`. Aligner les traits en ajoutant les décalages et en appliquant le facteur d’échelle. L’exemple attendu se voit à 10:24 dans le Meet.
4. **B4** — Réutiliser la banque préparée par le lanceur. Extraire SIFT une fois par scène, enregistrer les deux images et exporter les deux CSV à la fin. Le mode `images=False` doit toujours exporter les CSV pour C. Relancer le lot complet après toute interruption.

**Prêt pour C** quand un lot où aucune détection n’a été trouvée produit quand même le manifeste des scènes et un CSV de prédictions avec en-tête. Vérifier aussi la lisibilité d’un montage avec cinq objets.

## C · Mesurer, comparer et expliquer

**Fichiers** — `c_evaluation.py` et `tests/test_c.py`. Branche suggérée `feature/evaluation`.

Les CSV sous `exemples/mini` permettent de travailler sans images, sans OpenCV et sans prédictions réelles. La première scène contient une bonne et une mauvaise localisation. La deuxième inclut une fausse alerte. La troisième contient un objet oublié. La commande de C recopie les CSV dans un espace d’exercice distinct.

1. **C1** — Calculer l’IoU des boîtes. La première boîte de s1 et sa prédiction ont une intersection de 80 pixels carrés et une union de 120. L’IoU est donc 2/3.
2. **C2** — Calculer Precision, Recall et F1. Retourner des fractions entre 0 et 1, garder les arrondis pour l’affichage.
3. **C3** — D’abord comparer la présence par couple scène/classe. Ensuite exiger la bonne classe et une IoU au moins égale à 0,5. Une prédiction mal placée laisse à la fois une fausse alerte et une annotation non retrouvée.
4. **C4** — Construire les métriques pour chaque classe, puis globalement en additionnant les comptes avant le calcul. Pour cet exercice, Mean IoU porte sur les seules paires correctes localisées. Laisser sa cellule vide en présence ou sans paire valide. Annoncer cette convention à l’oral. Une moyenne macro peut être ajoutée séparément.
5. **C5** — Comparer d’abord deux valeurs de Lowe sur le même ensemble de scènes, puis faire varier un paramètre à la fois. Le faux lanceur de test vérifie le protocole. Les performances réelles nécessitent A et B. Garder des scènes de côté pour contrôler la généralisation, puis présenter aussi le bilan demandé sur les 154 scènes.

### Corrigé du mini-exercice

| Mode | Classe | TP | FP | FN | Precision | Recall | F1 | Mean IoU |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Présence | Bol Jaune | 2 | 0 | 0 | 1 | 1 | 1 | — |
| Présence | Mug Blanc | 1 | 1 | 1 | 0,5 | 0,5 | 0,5 | — |
| Présence | Global | 3 | 1 | 1 | 0,75 | 0,75 | 0,75 | — |
| Localisation | Bol Jaune | 2 | 0 | 0 | 1 | 1 | 1 | 5/6 |
| Localisation | Mug Blanc | 0 | 2 | 2 | 0 | 0 | 0 | — |
| Localisation | Global | 2 | 2 | 2 | 0,5 | 0,5 | 0,5 | 5/6 |

**Prêt pour la soutenance** quand les comptes du mini-exercice sont retrouvés, que les deux bilans sont fournis pour les 15 classes et que C peut expliquer au moins un faux positif, un oubli et une localisation incorrecte.

## Les trois échanges à conserver

| Échange | Format convenu |
|---|---|
| A vers B | `detecter(ref, scene, nom, reglages)` renvoie `None` ou `Detection(nom, boite, score, reference, paires)`. Boîte entière (x, y, w, h), paires (x_ref, y_ref, x_scene, y_scene) en pixels originaux. |
| B vers C | `predictions.csv` contient scene, object, x, y, w, h, score. `scenes.csv` contient toutes les scènes traitées. Utiliser le nom complet du PNG sans chemin. |
| C vers A et B | C construit des variantes de `Reglages` et appelle le lanceur fourni. Après décision collective, mettre les valeurs retenues une seule fois dans `commun.py`, puis relancer le lot. |

## Deux rendez-vous suffisent pour l’intégration de base

**Premier rendez-vous.** Fusionnez les trois branches quand les tests autonomes passent. Exécutez les modes paire, nom et scène sur `10006-color.png`. Vérifiez visuellement les noms et les positions. Pour tester l’échange B–C, lancez `python main.py pilote`. Les trois premières scènes passent dans les trois modules. Vérifiez les six images et les quatre CSV de `Résultats/pilote`. La commande `eval` reste réservée au lot complet.

**Deuxième rendez-vous.** Comparez les essais, choisissez les réglages, relancez `lot` puis `eval`. Vérifiez 154 scènes, 308 PNG, deux lignes globales et 30 lignes détaillées. Chaque membre doit expliquer une décision de sa partie et lire les sorties des deux autres. Les seuils sont expérimentaux. Aucune performance cible n’est garantie.

## Bonus après validation

A peut montrer les points avant et après RANSAC. B peut ajouter une interface Tkinter aux modes déjà opérationnels. C peut proposer un tableau comparatif des erreurs par classe et du temps d’exécution. Gardez l’interface facultative afin que les tests et le traitement par lot fonctionnent sans fenêtre.
