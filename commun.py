"""Accord du trinôme. Les chemins, formats et entrées-sorties sont déjà prêts."""
import csv
from dataclasses import dataclass
from pathlib import Path

RACINE = Path(__file__).resolve().parent
DATA = RACINE / "Dataset"
OBJETS = DATA / "Object"
SCENES = DATA / "Scenes"
GT = DATA / "annotations_important.csv"
SORTIE = RACINE / "Résultats"
EXEMPLES = RACINE / "exemples"


@dataclass(frozen=True)
class Reglages:
    # Valeurs de départ. C les fait varier sans modifier les fichiers de A et B.
    lowe: float = 0.75
    min_matches: int = 6
    ransac_px: float = 4.0
    min_inliers: int = 5
    ratio_min: float = 0.40
    couleur: bool = False


@dataclass(frozen=True)
class Detection:
    nom: str
    boite: tuple  # (x, y, w, h) entiers en pixels de la scène originale
    score: float
    reference: Path  # chemin de la vue retenue
    paires: tuple  # tuples (x_ref, y_ref, x_scene, y_scene) des inliers


def catalogue():
    return {d.name: sorted(d.glob("*.png")) for d in sorted(OBJETS.iterdir())
            if d.is_dir()}


def normaliser(nom, classes):
    cle = " ".join(nom.split()).casefold()
    for classe in classes:
        if cle == classe.casefold():
            return classe
    raise ValueError(f"Objet inconnu {nom!r}. Choisir parmi {', '.join(classes)}")


def lire_image(chemin):
    # imdecode fonctionne aussi avec les chemins accentués sous Windows.
    import cv2
    import numpy as np
    contenu = np.frombuffer(Path(chemin).read_bytes(), dtype=np.uint8)
    image = cv2.imdecode(contenu, cv2.IMREAD_COLOR) if contenu.size else None
    if image is None:
        raise ValueError(f"Image illisible {chemin}")
    return image


def sauver_image(chemin, image):
    import cv2
    chemin.parent.mkdir(parents=True, exist_ok=True)
    ok, contenu = cv2.imencode(".png", image)
    if not ok:
        raise ValueError(f"Échec de l'encodage de {chemin}")
    chemin.write_bytes(contenu.tobytes())


def ecrire_csv(chemin, colonnes, lignes):
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=colonnes)
        writer.writeheader()
        writer.writerows(lignes)


def exporter(predictions, dossier):
    """Dictionnaire {nom_de_scene: liste de Detection}. Une liste vide est valide."""
    lignes = []
    for scene, detections in predictions.items():
        for d in detections:
            x, y, w, h = d.boite
            lignes.append(dict(scene=scene, object=d.nom, x=x, y=y, w=w, h=h,
                               score=round(d.score, 6)))
    ecrire_csv(dossier / "predictions.csv", "scene object x y w h score".split(), lignes)
    # Le manifeste distingue une scène sans détection d'une scène non traitée.
    ecrire_csv(dossier / "scenes.csv", ["scene"], ({"scene": s} for s in predictions))
