#!/usr/bin/env python3
"""
Fabriquer un style pour Kern Lab, d'après des polices déjà crénées.

    python3 outils/kern-lab/nouveau_style.py mon-style polices-que-j-aime/*.otf
    python3 outils/kern-lab/kern_lab.py --style mon-style nouvelle-police.otf

On relève sur chaque police les trois habitudes de son crénage, comme on les a
relevées chez les maîtres (kern_lab.lecon_de) : la part des paires crénées,
l'ampleur moyenne, la part du creux. Le style prend la médiane de chacune.

Un style ne retient que ces trois nombres : combien de paires, de combien,
jusqu'où. Il ne copie aucune valeur de crénage. Où créner, l'œil le décide
devant chaque police.

    --en-bref "…"    ce que fait le style, en quelques mots (sinon l'outil le dit lui-même)
    --plafond 150    le style ne serrera jamais plus que 150 millièmes de cadratin
    --dans DOSSIER   range le fichier ailleurs que dans outils/kern-lab/styles/
                     (on le donne alors par son chemin : --style DOSSIER/mon-style.json)
    --remplace       remplace un style qui porte déjà ce nom
"""
import argparse
import os
import sys

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import kern_lab  # noqa: E402
import styles  # noqa: E402
from modele import Modele  # noqa: E402

PEU, BEAUCOUP = 35, 65  # en centiles des maîtres : en dessous c'est peu, au-dessus c'est beaucoup


def en_clair(modele, part, ampleur, profondeur):
    """Ce que font ces trois habitudes, dit avec des mots, par rapport aux maîtres."""
    minutie, vigueur, fond = modele.rangs(part, ampleur, profondeur)
    mots = lambda rang, peu, moyen, beaucoup: peu if rang < PEU else beaucoup if rang > BEAUCOUP else moyen  # noqa: E731
    return ", ".join(
        [
            mots(minutie, "peu de paires", "autant de paires que le maître médian", "beaucoup de paires"),
            mots(vigueur, "de petites valeurs", "des valeurs moyennes", "de grandes valeurs"),
            mots(fond, "peu de creux", "autant de creux que le maître médian", "du fond"),
        ]
    )


def fabrique(nom, chemins, modele, en_bref="", plafond=None):
    """Le style que dessinent ces polices crénées, et celles qu'on a dû laisser
    de côté : (styles.Style, [(fichier, raison)]). ValueError s'il n'en reste aucune."""
    relevees, retenues, laissees = [], [], []
    for chemin in chemins:
        try:
            relevees.append(kern_lab.lecon_d_une_police(chemin)["habitudes"])
            retenues.append(os.path.basename(chemin))
        except (kern_lab.PasPourMoi, ValueError, OSError) as raison:
            laissees.append((os.path.basename(chemin), str(raison)))
    if not relevees:
        raise ValueError("aucune de ces polices ne porte assez de crénage pour qu'on en relève les habitudes")
    part = float(np.median([habitudes[0] for habitudes in relevees]))
    ampleur = float(np.median([habitudes[1] for habitudes in relevees]))
    creux = [habitudes[2] for habitudes in relevees if habitudes[2] is not None]
    source = f"d'après {len(relevees)} police{'s' if len(relevees) > 1 else ''} : " + ", ".join(retenues[:6]) + ("…" if len(retenues) > 6 else "")
    if creux:
        profondeur = float(np.median(creux))
    else:
        profondeur = modele.habitudes(50, 50, 50)[2]
        source += " (elles ne crènent presque aucun creux : la profondeur est celle du maître médian)"
    part, ampleur, profondeur = round(part, 3), round(ampleur, 3), round(profondeur, 3)
    style = styles.Style(nom, en_bref or en_clair(modele, part, ampleur, profondeur), part, ampleur, profondeur, plafond, source)
    return styles.verifie(style), laissees


def principal():
    lecteur = argparse.ArgumentParser(description="Fabrique un style pour Kern Lab, d'après des polices déjà crénées.")
    lecteur.add_argument("nom", help="le nom du style : des minuscules, des chiffres, des traits d'union (mon-style)")
    lecteur.add_argument("polices", nargs="+", help="des fichiers OTF ou TTF dont on aime le crénage")
    lecteur.add_argument("--en-bref", default="", help="ce que fait le style, en quelques mots")
    lecteur.add_argument("--plafond", type=float, default=None, metavar="MILLIEMES", help="le style ne serrera jamais plus que ça")
    lecteur.add_argument("--dans", metavar="DOSSIER", help="où ranger le fichier (sinon : le dossier styles/ de l'outil)")
    lecteur.add_argument("--remplace", action="store_true", help="remplace un style qui porte déjà ce nom")
    choix = lecteur.parse_args()

    for chemin in choix.polices:
        if not os.path.isfile(chemin):
            lecteur.error(f"{chemin} : ce fichier n'existe pas")
    modele = Modele()
    try:
        style, laissees = fabrique(choix.nom, choix.polices, modele, choix.en_bref, choix.plafond)
        chemin = styles.ecris(style, choix.remplace, choix.dans)
    except ValueError as refus:
        lecteur.error(f"{refus}" + ("" if choix.remplace or "existe déjà" not in str(refus) else " ; --remplace pour le remplacer"))

    for fichier, raison in laissees:
        print(f"{fichier} : laissée de côté ({raison})")
    minutie, vigueur, fond = modele.rangs(style.part, style.ampleur, style.profondeur)
    print(f"style « {style.nom} » : {style.en_bref}")
    print(f"  {100 * style.part:.0f} % des paires, ampleur {style.ampleur:.3f}, {100 * style.profondeur:.0f} % du creux")
    if style.plafond is not None:
        print(f"  jamais plus serré que {style.plafond:g}")
    print(f"  {style.source}")
    print(f"  parmi les maîtres : plus de paires que {minutie:.0f} sur 100, de plus grandes valeurs que {vigueur:.0f}, plus de creux que {fond:.0f}")
    print(f"  rangé dans {chemin}")
    print(f"  à l'usage : kern_lab.py --style {style.nom if choix.dans is None else chemin} police.otf")


if __name__ == "__main__":
    principal()
