#!/usr/bin/env python3
"""Les spécimens de la page : quatre polices, crénées par un œil qui ne les a jamais vues.

    python3 kern-lab/release/source/specimens.py TRAVAIL

Le vrai programme tourne sur une copie de chaque police, avec le modèle du premier
lot (modele_passe1.npz), qui n'a rien appris de ces quatre familles. Écrit
specimens.json : les tracés, ce que l'œil mesure entre deux lettres, et les deux
crénages, celui du dessinateur et celui de l'outil.
"""
import concurrent.futures
import json
import os
import sys
import tempfile

import numpy as np
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ICI = os.path.dirname(os.path.abspath(__file__))
PURE = os.path.join(ICI, "..", "..", "..", "outils", "kern-lab")
sys.path[:0] = [PURE, os.path.dirname(PURE)]

# Les mêmes que dans l'image « jamais vues » du dossier de la version pure, pas choisies pour cette page.
POLICES = [("inter", 400, "normal", "Inter"), ("newsreader", 400, "normal", "Newsreader"),
           ("crimson-pro", 400, "italic", "Crimson Pro, italique"), ("nunito", 700, "normal", "Nunito, gras")]
PAIRES = ["To", "AV", "Ty", "LT", "Ve", "P.", "r.", "f)"]
LIGNE = "Tokyo, Vevey, AVATAR. Wagon Type (chef)"


def nombre(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def compose(octets, crenage):
    """La ligne en un seul tracé, en millièmes de cadratin, et sa longueur."""
    visage = hb.Face(octets)
    police, tampon = hb.Font(visage), hb.Buffer()
    tampon.add_str(LIGNE)
    tampon.guess_segment_properties()
    hb.shape(police, tampon, {"kern": crenage, "liga": False})
    fonte = TTFont(__import__("io").BytesIO(octets))
    jeu, ordre, e = fonte.getGlyphSet(), fonte.getGlyphOrder(), 1000 / visage.upem
    plume, x = SVGPathPen(jeu, ntos=nombre), 0
    for info, place in zip(tampon.glyph_infos, tampon.glyph_positions):
        jeu[ordre[info.codepoint]].draw(TransformPen(plume, (e, 0, 0, -e, (x + place.x_offset) * e, 0)))
        x += place.x_advance
    return dict(d=plume.getCommands(), l=round(x * e, 1))


def releve(tache):
    import kern_lab
    import oeil
    from modele import Modele

    travail, (fam, graisse, style, titre) = tache
    source = os.path.join(travail, "x", fam, "package", "files", f"{fam}-latin-{graisse}-{style}.woff2")
    with tempfile.TemporaryDirectory() as dossier:
        copie = os.path.join(dossier, "copie.ttf")
        police = TTFont(source)
        police.flavor = None
        police.save(copie)
        avant = open(copie, "rb").read()
        kern_lab.crene(copie, Modele(os.path.join(travail, "modele_passe1.npz")), table_rase=True)
        apres = open(copie, "rb").read()
        crenages = [kern_lab.ancien_crenage(police), kern_lab.ancien_crenage(TTFont(copie))]

    unite = police["head"].unitsPerEm / 1000
    vue, cmap, jeu, numero = oeil.regarde(police), police.getBestCmap(), police.getGlyphSet(), police.getReverseGlyphMap()
    lieu = {c: i for i, c in enumerate(vue["chars"])}
    hauteurs = oeil.hauteurs_de_lecture(vue["xh"], vue["ch"]).reshape(oeil.NB_BANDES, -1)
    gauche, droite = oeil.approches(vue)
    marges = lambda v: [None if not np.isfinite(x) else round(float(x) / unite, 1) for x in v]  # noqa: E731
    t = dict(titre=titre, xh=round(vue["xh"] / unite, 1), ch=round(vue["ch"] / unite, 1), pente=round(float(vue["pente"]), 4),
             bandes=[round(float(h.mean()) / unite, 1) for h in hauteurs], dessins={}, paires=[])
    for c in sorted(set("".join(PAIRES))):
        plume = SVGPathPen(jeu, ntos=nombre)
        jeu[cmap[ord(c)]].draw(TransformPen(plume, (1 / unite, 0, 0, -1 / unite, 0, 0)))
        t["dessins"][c] = [plume.getCommands(), round(police["hmtx"][cmap[ord(c)]][0] / unite, 1)]
    for paire in PAIRES:
        i, k = (lieu[c] for c in paire)
        d, o = (round(float(m[numero[cmap[ord(paire[0])]], numero[cmap[ord(paire[1])]]]) / unite, 1) for m in crenages)
        t["paires"].append(dict(paire=paire, droite=marges(vue["D"][i]), gauche=marges(vue["G"][k]), repere=round(float(droite[i] + gauche[k]) / unite, 1),
                                creux=round(float(oeil.creux(oeil.traits(vue, i)[k:k + 1])[0]) * vue["xh"] / unite, 1), dessinateur=d, kernlab=o))
    t["lignes"] = [compose(avant, False), compose(avant, True), compose(apres, True)]
    return t


if __name__ == "__main__":
    with concurrent.futures.ProcessPoolExecutor(4) as foule:
        polices = list(foule.map(releve, [(sys.argv[1], p) for p in POLICES]))
    with open(os.path.join(ICI, "specimens.json"), "w", encoding="utf-8") as f:
        json.dump(dict(texte=LIGNE, polices=polices), f, ensure_ascii=False, separators=(",", ":"))
