"""Commandes du projet. Les imports locaux permettent de travailler séparément."""
import argparse
from pathlib import Path
from commun import (SCENES, SORTIE, GT, EXEMPLES, Reglages, catalogue, normaliser,
                    sauver_image, lire_image)


def verifier():
    import csv
    import cv2
    cv2.SIFT_create()
    classes = catalogue()
    scenes = {p.name for p in SCENES.glob("*.png")}
    with GT.open(encoding="utf-8-sig", newline="") as f:
        lignes = list(csv.DictReader(f))
    taille = (len(classes), sum(map(len, classes.values())), len(scenes), len(lignes))
    if taille != (15, 396, 154, 632):
        raise ValueError(f"Inventaire inattendu {taille}. Vérifier le dossier Dataset.")
    if {r["scene"] for r in lignes} != scenes or {r["object"] for r in lignes} != set(classes):
        raise ValueError("Vérifier les noms des fichiers et des classes")
    print("OpenCV", cv2.__version__, "· SIFT disponible")
    print("15 classes · 396 références · 154 scènes · 632 annotations")


def tp6():
    import cv2
    from a_detection import preparer, apparier
    ref = preparer(EXEMPLES / "tp6" / "obj.jpg")
    scene = preparer(EXEMPLES / "tp6" / "sce.jpg")
    bons = apparier(ref, scene, Reglages().lowe)
    rendu = cv2.drawMatches(ref.image, ref.points, scene.image, scene.points, bons,
                            None, flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS)
    sortie = SORTIE / "atelier_A" / "tp6_lowe.png"
    sauver_image(sortie, rendu)
    print(len(bons), "matches après Lowe, avant RANSAC.", sortie)


def banque(preparer, nom=None):
    classes = catalogue()
    noms = [normaliser(nom, classes)] if nom is not None else classes
    return {n: [preparer(p) for p in classes[n]] for n in noms}


def executer(args):
    if args.mode == "verifier":
        return verifier()
    if args.mode == "tp6":
        return tp6()
    chemins = sorted(SCENES.glob("*.png"))
    if args.mode == "eval":
        from c_evaluation import evaluer
        lignes = evaluer(GT, SORTIE / "lot", list(catalogue()),
                         attendues=[p.name for p in chemins])
        for ligne in lignes:
            print(ligne)
        return

    from a_detection import preparer, detecter
    cfg = Reglages()
    if args.mode == "paire":
        ref = preparer(args.reference)
        scene = preparer(args.scene)
        d = detecter(ref, scene, args.nom or ref.chemin.parent.name, cfg)
        print((d.nom, d.boite, d.score) if d else "Absent")
        # A peut valider la paire sans importer le code de B.
        if not args.images:
            return
        from b_recherche import enregistrer
        enregistrer(scene, [d] if d else [], SORTIE / "paire")
        return

    from b_recherche import chercher, enregistrer, traiter_lot
    if args.mode in ("scene", "nom"):
        nom = getattr(args, "nom", None)
        scene = preparer(args.scene)
        vues = banque(preparer, nom)
        resultats = chercher(scene, vues, detecter, cfg, nom)
        enregistrer(scene, resultats, SORTIE / args.mode)
        print([(d.nom, d.boite) for d in resultats] or "Aucun objet détecté")
        return

    vues = banque(preparer)
    if args.mode == "pilote":
        from c_evaluation import evaluer
        dossier = SORTIE / "pilote"
        selection = chemins[:3]
        traiter_lot(selection, vues, preparer, detecter, cfg, dossier)
        print(evaluer(GT, dossier, list(vues), attendues=[p.name for p in selection]))
    elif args.mode == "essais":
        from c_evaluation import experimenter
        def lancer(sous_ensemble, options, dossier):
            return traiter_lot(sous_ensemble, vues, preparer, detecter, options,
                               dossier, images=False)
        experimenter(chemins, list(vues), GT, SORTIE / "essais", lancer)
    else:
        traiter_lot(chemins, vues, preparer, detecter, cfg, SORTIE / "lot")
        print("Lot enregistré. Lancer ensuite python main.py eval")


def arguments():
    p = argparse.ArgumentParser(description="TAI · reconnaissance d'objets avec SIFT")
    modes = p.add_subparsers(dest="mode", required=True)
    modes.add_parser("verifier", help="contrôler le dataset et OpenCV")
    modes.add_parser("tp6", help="tester SIFT et Lowe sur les photos du TP6")
    paire = modes.add_parser("paire", help="une référence dans une scène")
    paire.add_argument("reference", type=Path)
    paire.add_argument("scene", type=Path)
    paire.add_argument("--nom")
    paire.add_argument("--images", action="store_true", help="utiliser le montage de B")
    nom = modes.add_parser("nom", help="recherche par nom")
    nom.add_argument("nom")
    nom.add_argument("scene", type=Path)
    modes.add_parser("scene", help="toutes les classes").add_argument("scene", type=Path)
    modes.add_parser("pilote", help="traiter et évaluer trois scènes pour vérifier les échanges")
    modes.add_parser("lot", help="les 154 scènes et les deux images par scène")
    modes.add_parser("eval", help="évaluer le lot exporté")
    modes.add_parser("essais", help="tester les réglages sur un sous-ensemble")
    return p.parse_args()


if __name__ == "__main__":
    try:
        executer(arguments())
    except NotImplementedError as e:
        raise SystemExit(f"Étape du squelette à compléter · {e}")
    except (ValueError, FileNotFoundError) as e:
        raise SystemExit(str(e))
