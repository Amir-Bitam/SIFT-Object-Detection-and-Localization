"""C travaille sur trois scènes fictives. Les résultats vont dans un dossier temporaire."""
import csv
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from tests import Exercice
import c_evaluation as c
from commun import EXEMPLES, GT

MINI = EXEMPLES / "mini"
CLASSES = ["Bol Jaune", "Mug Blanc"]
BOITE = (0, 0, 10, 10)


class TestC(Exercice):
    def test_csv(self):
        self.assertEqual(len(c.lire_boites(MINI / "annotations.csv")), 4)
        self.assertEqual(sum(map(len, c.lire_boites(GT).values())), 632)

    def test_c1_iou(self):
        self.assertEqual(c.iou(BOITE, BOITE), 1)
        self.assertEqual(c.iou(BOITE, (10, 0, 5, 5)), 0)
        self.assertAlmostEqual(c.iou(BOITE, (2, 0, 10, 10)), 2/3)

    def test_c2_metriques(self):
        self.assertEqual(c.metriques(0, 0, 0), (0, 0, 0))
        valeurs = c.metriques(2, 1, 2)
        self.assertEqual(len(valeurs), 3)
        for calcule, attendu in zip(valeurs, (2/3, 1/2, 4/7)):
            self.assertAlmostEqual(calcule, attendu)

    def test_c3_comptes(self):
        loin = (20, 0, 10, 10)
        self.assertEqual(c.compter([BOITE], [loin], None), (1, 0, 0, []))
        self.assertEqual(c.compter([BOITE], [loin], 0.5), (0, 1, 1, []))
        self.assertEqual(c.compter([BOITE], [BOITE, BOITE], 0.5), (1, 1, 0, [1]))
        self.assertEqual(c.compter([BOITE], [], 0.5), (0, 0, 1, []))
        self.assertEqual(c.compter([BOITE], [(0, 0, 5, 10)], 0.5), (1, 0, 0, [0.5]))

    def test_c4_bilan(self):
        with TemporaryDirectory() as tmp:
            dossier = Path(tmp) / "mini"
            shutil.copytree(MINI, dossier)
            p, l = c.evaluer(MINI / "annotations.csv", dossier, CLASSES)
            self.assertEqual((p["tp"], p["fp"], p["fn"]), (3, 1, 1))
            self.assertEqual((l["tp"], l["fp"], l["fn"]), (2, 2, 2))
            self.assertAlmostEqual(p["f1"], 0.75)
            self.assertAlmostEqual(l["f1"], 0.5)
            self.assertAlmostEqual(l["mean_iou"], 5/6)
            with (dossier / "par_classe.csv").open(encoding="utf-8") as f:
                detail = list(csv.DictReader(f))
            self.assertEqual(len(detail), 4)
            self.assertEqual({r["classe"] for r in detail}, set(CLASSES))

    def test_c5_essais(self):
        # Simule B. Chaque réglage reçoit les mêmes prédictions fictives.
        with TemporaryDirectory() as tmp:
            appels = []
            def lancer(selection, options, dossier):
                appels.append((tuple(selection), options))
                dossier.mkdir(parents=True, exist_ok=True)
                noms = [p.name for p in selection]
                c.ecrire_csv(dossier / "scenes.csv", ["scene"], [{"scene": s} for s in noms])
                with (MINI / "predictions.csv").open(encoding="utf-8") as f:
                    donnees = [r for r in csv.DictReader(f) if r["scene"] in noms]
                c.ecrire_csv(dossier / "predictions.csv", "scene object x y w h score".split(), donnees)
            chemins = [Path(f"s{i}.png") for i in (1, 2, 3)]
            c.experimenter(chemins, CLASSES, MINI / "annotations.csv", Path(tmp), lancer)
            self.assertGreaterEqual(len(set(cfg for _, cfg in appels)), 2)
            self.assertEqual(len(set(s for s, _ in appels)), 1)
            self.assertTrue(appels[0][0])
            self.assertTrue((Path(tmp) / "comparatif.csv").is_file())


if __name__ == "__main__":
    from commun import SORTIE
    destination = SORTIE / "atelier_C_fictif"
    shutil.copytree(MINI, destination, dirs_exist_ok=True)
    print("Exercice uniquement. Présence attendue 3/1/1, localisation 2/2/2 (TP/FP/FN).")
    try:
        print(c.evaluer(destination / "annotations.csv", destination, CLASSES))
        print("Tableaux enregistrés dans", destination)
    except NotImplementedError as e:
        print("Prochaine étape", e)
