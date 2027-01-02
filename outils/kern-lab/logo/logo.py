#!/usr/bin/env python3
"""
Le logo et l'icône de Kern-Lab, tirés des lettres d'Overshoot Gale.

    python3 outils/kern-lab/logo/logo.py     (il faut fonttools et skia-pathops)

Écrit quatre SVG à côté de ce fichier : logo et icône, fond clair et fond sombre.
Une seule lettre est retouchée : le pied du L, coupé en biais pour laisser
entrer le A. Le creux entre les deux, en rouge, est le blanc que l'outil règle.
Le trait d'union est remonté au milieu des capitales.
"""
import math, os
import pathops
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ICI = os.path.dirname(os.path.abspath(__file__))
POLICE = TTFont(os.path.join(ICI, "../../../overshoot/fonts/otf/Overshoot-Gale.otf"))
DESSINS, CMAP, HAUT = POLICE.getGlyphSet(), POLICE.getBestCmap(), 730
ENCRE = {"clair": "#141414", "sombre": "#f4f1ec"}
ROUGE = {"clair": "#c8402e", "sombre": "#ef6a55"}
BLANC = 42                      # entre deux lettres
AUTOUR = 60                     # de chaque côté du trait d'union
GLISSE = 230                    # de combien le A entre dans le L
A_GAUCHE = (7, 481.5)           # le bord gauche du A : x en bas, x en haut


def lettre(c, x=0, y=0):
    p = pathops.Path()
    DESSINS[CMAP[ord(c)]].draw(TransformPen(p.getPen(glyphSet=DESSINS), (1, 0, 0, 1, x, y)))
    return p


def polygone(*points):
    p = pathops.Path(); s = p.getPen()
    s.moveTo(points[0])
    for q in points[1:]: s.lineTo(q)
    s.closePath()
    return p


def biais(blanc):
    """le blanc mesuré d'équerre au bord du A, compté à l'horizontale"""
    return blanc * math.hypot(1, (A_GAUCHE[1] - A_GAUCHE[0]) / HAUT)


def bord(y, blanc):
    return A_GAUCHE[0] + (A_GAUCHE[1] - A_GAUCHE[0]) * y / HAUT - biais(blanc)


def ecrit(nom, noir, rouge, x0, x1, marge=0, carre=False):
    large, haut = x1 - x0 + 2 * marge, HAUT + 2 * marge
    if carre: large = haut = max(large, haut)
    dx, dy = (large - (x1 - x0)) / 2 - x0, (haut - HAUT) / 2 + HAUT

    def trace(p):
        s = SVGPathPen(None, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        p.draw(TransformPen(s, (1, 0, 0, -1, dx, dy)))
        return s.getCommands()
    for fond in ENCRE:
        with open(os.path.join(ICI, f"{nom}-{fond}.svg"), "w", encoding="utf-8") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {large:.0f} {haut:.0f}" role="img" aria-label="Kern-Lab">'
                    f'<path fill="{ENCRE[fond]}" d="{"".join(map(trace, noir))}"/><path fill="{ROUGE[fond]}" d="{trace(rouge)}"/></svg>\n')


def logo():
    noir, x = [], 0                                   # x : où commence l'encre de la lettre suivante
    for c in "KERN":
        p = lettre(c); g, _, d, _ = p.bounds
        noir.append(lettre(c, x - g)); x += d - g + BLANC
    tiret = lettre("-"); g, bas, d, haut = tiret.bounds
    x += AUTOUR - BLANC
    noir.append(lettre("-", x - g, (HAUT - bas - haut) / 2)); x += d - g + AUTOUR
    L = lettre("L", x - 57); a = x - 57 + 737 + BLANC - 7 - GLISSE
    noir.append(pathops.op(L, polygone((a + bord(0, BLANC), 0), (x + 2000, 0), (x + 2000, HAUT), (a + bord(HAUT, BLANC), HAUT)),
                           pathops.PathOp.DIFFERENCE))
    fut, pied = x - 57 + 279 + BLANC, 158 + BLANC
    rouge = polygone((fut, pied), (a + bord(pied, BLANC), pied), (a + bord(HAUT, BLANC), HAUT), (fut, HAUT))
    noir.append(lettre("A", a)); b = a + 1031 + BLANC - 57
    noir.append(lettre("B", b))
    ecrit("logo", noir, rouge, 0, b + lettre("B").bounds[2])


def icone(blanc=58):
    """le K, et le creux entre ses deux bras"""
    def bras(depart, arrivee):                        # le bord, écarté du blanc mesuré d'équerre : pente, et x à la hauteur du coin
        pente = (arrivee[1] - depart[1]) / (arrivee[0] - depart[0])
        return pente, depart[0] + blanc * math.hypot(1, 1 / pente)
    y, droite = 381, 939
    (m1, x1), (m2, x2) = bras((523, y), (939, 730)), bras((519, y), (939, 0))
    x = (m1 * x1 - m2 * x2) / (m1 - m2)
    ecrit("icone", [lettre("K")], polygone((x, y + m1 * (x - x1)), (droite, y + m1 * (droite - x1)), (droite, y + m2 * (droite - x2))), 57, droite, 110, True)


if __name__ == "__main__":
    logo(); icone()
