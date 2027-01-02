#!/usr/bin/env python3
"""Essaie la page Kern-Lab dans un vrai navigateur, et compare à la version pure.

    python3 kern-lab/source/tests/navigateur/essaie.py

À lancer après fabrique.py. Il faut Node, Playwright et son Chromium. Une à deux
minutes. Tout se passe dans un dossier temporaire, avec cinq graisses d'Escapement
réduites à une centaine de signes, et l'Overshoot du bouton de test. Sort en erreur s'il y a un seul RATÉ.
"""
import os
import subprocess
import sys
import tempfile

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
from test_cuisine import DEPOT, SIGNES, reduite  # noqa: E402

GRAISSES = ("Gotthard", "Albula", "Bernina", "Rigi", "Pilatus")


def main():
    from fontTools.ttLib import TTFont
    with tempfile.TemporaryDirectory() as dossier:
        for nom in ("petites", "pures", "autres", "sorties"):
            os.mkdir(os.path.join(dossier, nom))
        for g in GRAISSES:
            octets = reduite(f"{DEPOT}/escapement/fonts/otf/Escapement-{g}.otf", SIGNES)
            for nom in ("petites", "pures"):
                with open(os.path.join(dossier, nom, f"Escapement-{g}.otf"), "wb") as fichier:
                    fichier.write(octets)
        # Un faux fichier au nom piégé : il doit être refusé, et son nom rester du texte.
        with open(os.path.join(dossier, "autres", "<img src=x onerror=window.PIRATE=1>.otf"), "w") as fichier:
            fichier.write("pas une police")
        rate = False
        for groupe in (("ordi", "release"), ("hors_ligne", "telephone"), ("sante souris", "sante doigt")):
            marche = [(n, subprocess.Popen(["node", os.path.join(ICI, n.split()[0] + ".js"), *n.split()[1:]], cwd=dossier, stdout=subprocess.PIPE,
                                           stderr=subprocess.STDOUT, text=True)) for n in groupe]
            for nom, essai in marche:
                texte = essai.communicate(timeout=300)[0]
                print(f"== {nom}\n{texte}")
                rate |= essai.returncode != 0 or "RATÉ" in texte
        pures = [os.path.join(dossier, "pures", f"Escapement-{g}.otf") for g in GRAISSES]
        subprocess.run([sys.executable, "-B", f"{DEPOT}/outils/kern-lab/kern_lab.py", *pures], check=True, capture_output=True)
        print("== contre la version pure")
        for chemin in [*(os.path.join(dossier, "sorties", f"page-Escapement-{g}.otf") for g in GRAISSES), os.path.join(dossier, "sorties", "seul-Rigi.otf")]:
            modele = os.path.join(dossier, "pures", "Escapement-" + os.path.basename(chemin).split("-")[-1])
            # Tout doit être pareil, sauf la date d'enregistrement, qui est dans « head ».
            a, b = TTFont(chemin), TTFont(modele)
            pareil = set(a.keys()) == set(b.keys()) and all(a.getTableData(t) == b.getTableData(t) for t in a.keys() if t not in ("head", "GlyphOrder"))
            print("ok " if pareil else "RATÉ", os.path.basename(chemin))
            rate |= not pareil
    sys.exit("Il y a des ratés." if rate else None)


if __name__ == "__main__":
    main()
