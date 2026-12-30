"""
À lancer par FontForge (voir banc.py) :

    fontforge -lang=py -script fontforge_crenage.py police.ttf sortie.json SEPARATION signes.txt

Retire le crénage de la police, lance le crénage automatique de FontForge
(font.autoKern) à la séparation demandée, et note la valeur de chaque paire
de signes.
"""
import io
import json
import sys

import fontforge

source, sortie, separation, fichier_des_signes = sys.argv[1], sys.argv[2], int(float(sys.argv[3])), sys.argv[4]
signes = io.open(fichier_des_signes, encoding="utf-8").read().strip("\n")

police = fontforge.open(source)
for lookup in list(police.gpos_lookups):
    police.removeLookup(lookup)

noms = []
signe_de = {}
for signe in signes:
    try:
        nom = police[ord(signe)].glyphname
    except Exception:
        continue
    if nom not in signe_de:
        signe_de[nom] = signe
        noms.append(nom)

police.addLookup("crenage", "gpos_pair", (), (("kern", (("DFLT", ("dflt",)), ("latn", ("dflt",)))),))
police.addLookupSubtable("crenage", "paires")
police.autoKern("paires", separation, noms, noms, minKern=1, onlyCloser=False, touch=False)

paires = {}
for nom in noms:
    for position in police[nom].getPosSub("paires"):
        if position[1] == "Pair" and position[2] in signe_de:
            paires[signe_de[nom] + signe_de[position[2]]] = position[5]

with io.open(sortie, "w", encoding="utf-8") as fichier:
    json.dump(dict(separation=separation, paires=paires), fichier, ensure_ascii=False)
