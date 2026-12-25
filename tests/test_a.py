from tests import Exercice
import numpy as np
import a_detection as a
from commun import EXEMPLES


class TestA(Exercice):
    def test_tp6(self):
        obj = a.preparer(EXEMPLES / "tp6" / "obj.jpg")
        sc = a.preparer(EXEMPLES / "tp6" / "sce.jpg")
        self.assertEqual(obj.descripteurs.shape[1], 128)
        self.assertGreaterEqual(len(a.apparier(obj, sc, 0.75)), 6)

    def test_pas_de_points(self):
        vide = a.Vue(None, np.zeros((10, 10, 3), np.uint8), (), None)
        self.assertIsNone(a.detecter(vide, vide, "Test"))

    def test_a1_translation(self):
        src = np.float32([[1,1], [25,2], [25,25], [1,25], [9,6], [11,18], [18,14]])
        dst = src + np.float32([15, 20])
        dst[-1] = [200, 200]
        coins, masque = a.projeter(src, dst, (30, 30), 1.0)
        self.assertEqual(np.asarray(coins).shape, (4, 2))
        np.testing.assert_allclose(np.min(coins, axis=0), [15, 20], atol=1)
        self.assertEqual(int(np.sum(masque)), 6)

    def test_a2_geometrie(self):
        ligne = np.float32([[0,0], [20,0], [40,0], [60,0]])
        self.assertIsNone(a.valider(ligne, (480, 640)))
        rectangle = np.float32([[30,30], [110,30], [110,90], [30,90]])
        np.testing.assert_allclose(a.valider(rectangle, (480, 640)), (30,30,80,60), atol=1)

    def test_a3_score(self):
        self.assertGreater(a.noter(None, None, None, 12, 15, False),
                           a.noter(None, None, None, 5, 15, False))

    def test_integration_tp6(self):
        obj = a.preparer(EXEMPLES / "tp6" / "obj.jpg")
        sc = a.preparer(EXEMPLES / "tp6" / "sce.jpg")
        resultat = a.detecter(obj, sc, "Tableau")
        self.assertIsNotNone(resultat)
        self.assertGreaterEqual(len(resultat.paires), 5)
