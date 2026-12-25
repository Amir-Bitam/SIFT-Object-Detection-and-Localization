"""C · Évaluation autonome. Ce fichier n'importe ni A ni B ni OpenCV."""
import csv
from collections import defaultdict
from commun import ecrire_csv

COLONNES = "mode classe tp fp fn precision recall f1 mean_iou".split()


def lire_boites(fichier):
    """Même format pour vérité terrain et prédictions. Le score est facultatif."""
    resultat = defaultdict(list)
    with fichier.open(encoding="utf-8-sig", newline="") as f:
        for ligne in csv.DictReader(f):
            boite = tuple(int(ligne[k]) for k in ("x", "y", "w", "h"))
            if boite[2] <= 0 or boite[3] <= 0:
                raise ValueError(f"Boîte invalide dans {fichier} {boite}")
            resultat[ligne["scene"], ligne["object"]].append(boite)
    return dict(resultat)


def iou(a, b):
    """Deux rectangles (x, y, w, h). Valeur dans [0, 1]."""
    # TODO C1 · Intersection des intervalles sur chaque axe, sans +1.
    # Borner les longueurs à zéro. Union = aire A + aire B - intersection.
    raise NotImplementedError("C1 · Calculer l'IoU")


def metriques(tp, fp, fn):
    """Retour attendu (precision, recall, f1), en proportions, sans arrondi."""
    # TODO C2 · Divisions par zéro → 0. F1 = 2*tp / (2*tp + fp + fn).
    raise NotImplementedError("C2 · Calculer les trois métriques")


def compter(vraies, predites, seuil):
    """Pour un couple scène/classe, retourner (tp, fp, fn, liste_iou_des_tp)."""
    # TODO C3 · seuil=None → présence, comparer les booléens et ignorer les boîtes.
    # Sinon, associer une à une les paires par IoU décroissante >= seuil.
    # Une prédiction et une annotation ne peuvent servir qu'une fois.
    # Une mauvaise position compte pour 1 FP et 1 FN. Listes vides possibles.
    raise NotImplementedError("C3 · Compter les correspondances et les erreurs")


def bilan(verite, predictions, scenes, classes, seuil):
    """Une ligne globale micro et une par classe, au format COLONNES."""
    # TODO C4 · Pour chaque classe et scène, utiliser .get((scene, nom), []).
    # Cumuler les comptes, puis appeler metriques. Additionner les comptes de
    # toutes les classes AVANT le calcul micro. Moyenner les IoU des TP localisés
    # uniquement. Mettre None en présence ou s'il n'y a aucun TP localisé.
    # Retourner (global_dict, liste_dict). classe globale = "GLOBAL".
    # mode = "presence" si seuil is None, sinon "localisation".
    raise NotImplementedError("C4 · Construire les lignes globales et par classe")


def evaluer(annotations, dossier, classes, seuil=0.5, attendues=None):
    """Lire le lot de B, contrôler son périmètre et écrire deux tableaux."""
    with (dossier / "scenes.csv").open(encoding="utf-8-sig", newline="") as f:
        scenes = [r["scene"] for r in csv.DictReader(f)]
    if not scenes or len(scenes) != len(set(scenes)):
        raise ValueError("Manifeste vide ou scènes répétées")
    if attendues is not None and set(scenes) != set(attendues):
        raise ValueError("Le lot ne contient pas exactement les scènes attendues")
    verite = lire_boites(annotations)
    predictions = lire_boites(dossier / "predictions.csv")
    for scene, nom in predictions:
        if scene not in scenes or nom not in classes:
            raise ValueError(f"Prédiction hors périmètre {scene}, {nom}")
    globaux, details = [], []
    for s in (None, seuil):
        total, lignes = bilan(verite, predictions, scenes, classes, s)
        globaux.append(total)
        details.extend(lignes)
    ecrire_csv(dossier / "global.csv", COLONNES, globaux)
    ecrire_csv(dossier / "par_classe.csv", COLONNES, details)
    return globaux


def experimenter(chemins, classes, annotations, dossier, lancer):
    """C5 · lancer(liste_chemins, Reglages, dossier_essai) écrit le lot sans images."""
    # TODO C5 · Utiliser Reglages et dataclasses.replace pour varier un seul
    # paramètre à la fois. Fixer les mêmes scènes pour tous les essais.
    # Pour chaque variante, choisir un sous-dossier, chronométrer lancer(...),
    # puis evaluer(..., attendues=[p.name for p in selection]).
    # Écrire comparatif.csv avec paramètres, métriques des deux modes et durée.
    # Le seuil IoU d'évaluation reste à 0.5. Ne pas toucher aux données source.
    raise NotImplementedError("C5 · Comparer les réglages sur un ensemble fixe")
