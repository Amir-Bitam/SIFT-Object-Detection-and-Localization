"""A · Comparer une référence à une scène. Le début reprend le TP6 personnel."""
from dataclasses import dataclass
from pathlib import Path
import cv2
import numpy as np
from commun import Detection, Reglages, lire_image


@dataclass
class Vue:
    chemin: Path
    image: np.ndarray  # BGR d'origine, utile pour l'affichage et la couleur
    points: tuple
    descripteurs: object  # matrice NumPy ou None si SIFT ne trouve rien


def preparer(chemin):
    image = lire_image(chemin)
    gris = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    points, des = cv2.SIFT_create().detectAndCompute(gris, None)
    return Vue(Path(chemin), image, tuple(points), des)


def apparier(ref, scene, ratio):
    """Une seule extraction SIFT par vue. Le sens est toujours objet → scène."""
    a, b = ref.descripteurs, scene.descripteurs
    if a is None or b is None or len(b) < 2:
        return []
    voisins = cv2.BFMatcher(cv2.NORM_L2).knnMatch(a, b, k=2)
    bons = []
    for paire in voisins:
        if len(paire) == 2:
            m, n = paire
            if m.distance < ratio * n.distance:
                bons.append(m)
    return bons


def projeter(src, dst, taille_ref, seuil_px):
    """Retour attendu (coins 4×2, masque booléen 1D) ou None en cas d'échec."""
    # TODO A1 · cv2.findHomography avec RANSAC. Gérer H ou masque absent.
    # Projeter les quatre coins avec perspectiveTransform. taille_ref = (h, w).
    # Ne pas confondre seuil de reprojection en pixels et ratio de Lowe.
    raise NotImplementedError("A1 · Estimer la transformation et projeter les coins")


def valider(coins, taille_scene):
    """Retour attendu (x, y, w, h) entier dans la scène ou None."""
    # TODO A2 · Vérifier valeurs finies, convexité, surface, proportions, visibilité.
    # Rejeter les lignes et les projections aberrantes avant de borner le rectangle.
    # taille_scene = (h, w). Justifier les seuils ajoutés par des exemples.
    raise NotImplementedError("A2 · Valider la géométrie et limiter la boîte à la scène")


def noter(ref, scene, boite, n_inliers, n_bons, couleur):
    # TODO A3 · Tester d'abord n_inliers * (n_inliers / n_bons).
    # Option A4 · Si couleur=True, comparer les histogrammes HSV de la référence
    # et de la région prédite. Mesurer l'effet avec C avant de retenir ce choix.
    raise NotImplementedError("A3 · Calculer un score comparable entre références")


def detecter(ref, scene, nom, reglages=Reglages()):
    """Contrat A → B. Deux Vue en entrée, une Detection ou None en sortie."""
    bons = apparier(ref, scene, reglages.lowe)
    if len(bons) < max(4, reglages.min_matches):
        return None
    src = np.float32([ref.points[m.queryIdx].pt for m in bons])
    dst = np.float32([scene.points[m.trainIdx].pt for m in bons])
    estimation = projeter(src, dst, ref.image.shape[:2], reglages.ransac_px)
    if estimation is None:
        return None
    coins, masque = estimation
    masque = np.asarray(masque, dtype=bool).reshape(-1)
    n = int(masque.sum())
    if n < reglages.min_inliers or n / len(bons) < reglages.ratio_min:
        return None
    boite = valider(coins, scene.image.shape[:2])
    if boite is None:
        return None
    score = noter(ref, scene, boite, n, len(bons), reglages.couleur)
    paires = tuple((*p, *q) for p, q in zip(src[masque], dst[masque]))
    return Detection(nom, boite, float(score), ref.chemin, paires)
