"""
Les maîtres : pour chaque police de référence, ce que l'œil en voit et le
crénage que son dessinateur a posé.

    python3 maitres.py DOSSIER_DE_TRAVAIL

Lit DOSSIER_DE_TRAVAIL/x/<famille>/package/files/*.woff2 (voir telecharge.sh)
et écrit DOSSIER_DE_TRAVAIL/maitres.pkl.

Par famille : quatre styles latins au plus (le normal, un gras, le plus maigre,
un italique) et deux cyrilliques (400 et 700). Le crénage est lu comme un
logiciel le lirait : on compose chaque paire avec HarfBuzz et on note de
combien la première lettre a bougé.
"""
import glob
import io
import os
import pickle
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import uharfbuzz as hb
from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import oeil  # noqa: E402

LATIN = (
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    ".,:;!?-–—'’‘“”\"()/«»&@*éèêëàâîïôöùûüçñÉÈÀÂÎÔÜÇ"
)
CYRILLIQUE = "абвгдежзийклмнопрстуфхцчшщъыьэюяёАБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЁ"

# Dans la matrice de crénage, cette valeur marque une paire illisible
# (la police a remplacé un glyphe, par une ligature par exemple).
ILLISIBLE = 32767


def choisit(dossier):
    """Les fichiers à lire dans une famille : (écriture, graisse, style, chemin)."""
    fichiers = {}
    for chemin in glob.glob(dossier + "/package/files/*.woff2"):
        trouve = re.search(r"-(latin|cyrillic)-(\d+)-(normal|italic)\.woff2$", chemin)
        if trouve:
            fichiers[(trouve[1], int(trouve[2]), trouve[3])] = chemin

    choix = []
    for ecriture, style, graisses_voulues in (
        ("latin", "normal", (400, 700, 100)),
        ("latin", "italic", (400,)),
        ("cyrillic", "normal", (400, 700)),
    ):
        graisses = sorted(g for (e, g, s) in fichiers if e == ecriture and s == style)
        deja = set()
        for voulue in graisses_voulues:
            if not graisses:
                break
            graisse = min(graisses, key=lambda g: abs(g - voulue))  # la plus proche
            if graisse not in deja:
                deja.add(graisse)
                choix.append((ecriture, graisse, style, fichiers[(ecriture, graisse, style)]))
    return choix


def lit(tache):
    """Une police : sa vue (les profils de ses signes) et sa matrice de crénage."""
    famille, ecriture, graisse, style, chemin = tache
    try:
        police = TTFont(chemin)
        vue = oeil.regarde(police, CYRILLIQUE if ecriture == "cyrillic" else LATIN)

        police.flavor = None  # HarfBuzz ne lit pas le WOFF2
        tampon = io.BytesIO()
        police.save(tampon)
        compositeur = hb.Font(hb.Face(tampon.getvalue()))
        ordre = police.getGlyphOrder()
        sans_ligatures = {"liga": False, "clig": False, "calt": False, "dlig": False}

        nombre = len(vue["chars"])
        crenage = np.full((nombre, nombre), ILLISIBLE, dtype=np.int16)
        for i, premier in enumerate(vue["chars"]):
            for j, second in enumerate(vue["chars"]):
                ligne = hb.Buffer()
                ligne.add_str(premier + second)
                ligne.guess_segment_properties()
                hb.shape(compositeur, ligne, sans_ligatures)
                glyphes = ligne.glyph_infos
                if (
                    len(glyphes) != 2
                    or ordre[glyphes[0].codepoint] != vue["noms"][i]
                    or ordre[glyphes[1].codepoint] != vue["noms"][j]
                ):
                    continue
                positions = ligne.glyph_positions
                valeur = positions[0].x_advance - vue["adv"][i] + positions[1].x_offset
                crenage[i, j] = int(np.clip(valeur, -30000, 30000))

        return dict(
            fam=famille,
            ecr=ecriture,
            poids=graisse,
            style=style,
            V=vue,
            K=crenage,
            upm=police["head"].unitsPerEm,
        )
    except Exception as erreur:
        return dict(fam=famille, rate=f"{ecriture} {graisse} {style} : {erreur!r}"[:160])


if __name__ == "__main__":
    travail = sys.argv[1]
    racine = os.path.join(travail, "x")
    taches = [
        (famille,) + choix
        for famille in sorted(os.listdir(racine))
        for choix in choisit(os.path.join(racine, famille))
    ]
    print("polices à lire :", len(taches), flush=True)

    polices = []
    with ProcessPoolExecutor() as fils:
        for resultat in fils.map(lit, taches, chunksize=4):
            if "rate" in resultat:
                print("raté", resultat["fam"], resultat["rate"], flush=True)
            else:
                polices.append(resultat)

    with open(os.path.join(travail, "maitres.pkl"), "wb") as sortie:
        pickle.dump(polices, sortie, protocol=4)
    print("lues :", len(polices), "| familles :", len({p["fam"] for p in polices}))
