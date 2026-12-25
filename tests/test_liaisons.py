"""Vérifications du socle. Les doublures n'évaluent aucune performance réelle."""
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
import a_detection as a
import b_recherche as b
import c_evaluation as c
from commun import EXEMPLES, exporter, normaliser, Reglages
from tests.test_b import D1, D3, preparer_factice


class TestLiaisons(unittest.TestCase):
    def test_a_vers_b(self):
        ref = a.preparer(EXEMPLES / "tp6" / "obj.jpg")
        sc = a.preparer(EXEMPLES / "tp6" / "sce.jpg")
        bons = a.apparier(ref, sc, 0.75)
        resultat_fictif = (np.zeros((4, 2)), np.ones(len(bons), bool))
        with patch.object(a, "projeter", return_value=resultat_fictif), \
             patch.object(a, "valider", return_value=(10, 15, 50, 50)), \
             patch.object(a, "noter", return_value=10):
            d = a.detecter(ref, sc, "Tableau", Reglages())
        self.assertEqual(len(d.paires), len(bons))
        self.assertEqual(len(d.paires[0]), 4)
        self.assertEqual(d.reference, ref.chemin)
        self.assertEqual(b.annoter(sc.image, [d]).shape, sc.image.shape)

    def test_b_vers_c(self):
        import csv
        with TemporaryDirectory() as tmp:
            dossier = Path(tmp)
            exporter({"a.png": [D1, D3], "b.png": []}, dossier)
            boites = c.lire_boites(dossier / "predictions.csv")
            self.assertEqual(boites["a.png", "Alpha"], [D1.boite])
            with (dossier / "scenes.csv").open(encoding="utf-8") as f:
                self.assertEqual([r["scene"] for r in csv.DictReader(f)], ["a.png", "b.png"])
            with self.assertRaises(ValueError):
                c.evaluer(EXEMPLES / "mini" / "annotations.csv", dossier,
                          ["Alpha", "Beta"], attendues=["a.png"])

    def test_nom(self):
        self.assertEqual(normaliser("  bOl    JAUNE ", ["Bol Jaune"]), "Bol Jaune")

    def test_images_vides(self):
        with TemporaryDirectory() as tmp:
            dossier = Path(tmp)
            b.enregistrer(preparer_factice(Path("a.png")), [], dossier)
            for sous in ("matching", "localisation"):
                self.assertTrue((dossier / sous / "a.png").is_file())

    def test_pilote_simule(self):
        import main
        from types import SimpleNamespace
        with TemporaryDirectory() as tmp:
            dossier = Path(tmp)
            with patch.object(main, "SORTIE", dossier), \
                 patch.object(main, "banque", return_value={"Alpha": []}), \
                 patch.object(b, "traiter_lot") as lot, \
                 patch.object(c, "evaluer", return_value=[]) as evaluer, \
                 patch("builtins.print"):
                main.executer(SimpleNamespace(mode="pilote"))
            selection = lot.call_args.args[0]
            self.assertEqual(len(selection), 3)
            self.assertEqual(lot.call_args.args[5], evaluer.call_args.args[1])
            self.assertEqual(evaluer.call_args.kwargs["attendues"], [p.name for p in selection])
