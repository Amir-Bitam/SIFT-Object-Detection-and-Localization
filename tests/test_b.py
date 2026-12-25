"""B teste le vrai code de recherche sans dépendre de a_detection.py."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from tests import Exercice
from unittest.mock import Mock
import numpy as np
import b_recherche as b
from commun import Detection, EXEMPLES, Reglages, lire_image

REF = EXEMPLES / "tp6" / "obj.jpg"
# Coordonnées et classes fictives. Aucune mesure de détection réelle.
D1 = Detection("Alpha", (25, 20, 90, 80), 11, REF, ((50, 60, 40, 40),))
D2 = Detection("Alpha", (24, 19, 90, 81), 4, REF, ((55, 59, 39, 39),))
D3 = Detection("Beta", (210, 40, 90, 70), 7, REF, ((90, 70, 235, 60),))
BANQUE = {"Alpha": [D1, D2, None], "Beta": [D3]}


def simuler(ref, scene, classe, reglages):
    return ref  # la banque contient directement la réponse fictive de A


def preparer_factice(chemin):
    return SimpleNamespace(chemin=chemin, image=lire_image(EXEMPLES / "tp6" / "sce.jpg"))


class TestB(Exercice):
    def test_affichage(self):
        scene = preparer_factice(Path("demo.png"))
        self.assertFalse(np.array_equal(b.annoter(scene.image, [D1]), scene.image))
        np.testing.assert_array_equal(b.montage(scene.image, []), scene.image)

    def test_b1_choix(self):
        self.assertEqual(b.choisir([]), [])
        self.assertCountEqual(b.choisir([D2, D3, D1]), [D1, D3])

    def test_b2_nom_et_scene(self):
        sc = preparer_factice(Path("demo.png"))
        comparer = Mock(side_effect=simuler)
        self.assertEqual(b.chercher(sc, BANQUE, comparer, nom="  aLPHA "), [D1])
        self.assertEqual(comparer.call_count, 3)
        self.assertCountEqual(b.chercher(sc, BANQUE, simuler), [D1, D3])
        self.assertEqual(b.chercher(sc, BANQUE, lambda *args: None), [])
        with self.assertRaises(ValueError):
            b.chercher(sc, BANQUE, simuler, nom="Gamma")

    def test_b3_montage(self):
        sc = preparer_factice(Path("demo.png"))
        image = b.montage(sc.image, [D1, D3])
        self.assertGreater(image.shape[0], sc.image.shape[0])
        self.assertEqual(image.shape[2], 3)

    def test_b4_lot(self):
        with TemporaryDirectory() as tmp:
            dossier = Path(tmp)
            prepa = Mock(side_effect=preparer_factice)
            lot = b.traiter_lot([Path("a.png"), Path("b.png")], BANQUE, prepa,
                                lambda *args: None, Reglages(), dossier)
            self.assertEqual(prepa.call_count, 2)
            self.assertEqual(lot, {"a.png": [], "b.png": []})
            for fichier in ("scenes.csv", "predictions.csv", "matching/a.png",
                            "localisation/b.png"):
                self.assertTrue((dossier / fichier).is_file())


if __name__ == "__main__":
    # Aperçu de B sans le détecteur. Les boîtes sont intentionnellement fictives.
    from commun import SORTIE, sauver_image
    destination = SORTIE / "atelier_B_fictif"
    sc = preparer_factice(Path("demo.png"))
    sauver_image(destination / "boites_fictives.png", b.annoter(sc.image, [D1, D3]))
    print("Exemple fictif enregistré dans", destination)
    try:
        b.enregistrer(sc, b.chercher(sc, BANQUE, simuler), destination)
        print("Montage et localisation enregistrés.")
    except NotImplementedError as e:
        print("Prochaine étape", e)
