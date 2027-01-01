#!/usr/bin/env python3
"""
Le contrôle d'une police crénée par Kern Lab, contre son fichier d'avant.

    python3 outils/kern-lab/kern_lab.py --vers essai/ police.otf
    python3 outils/kern-lab/controle.py police.otf essai/police.otf

Cinq contrôles, à chaque fois :

  1. Le crénage qu'un logiciel appliquera est bien celui que l'outil a écrit :
     on compose chaque paire avec HarfBuzz (jusqu'à 200 signes, 40 000 paires)
     et on compare à la table.
  2. Toute paire où entre un signe que l'outil ne juge pas a gardé sa valeur
     d'avant, à l'unité près.
  3. Les accents flottants se posent au même endroit qu'avant.
  4. Le fichier passe le contrôle OpenType des navigateurs (ots), s'il est
     installé (pip install opentype-sanitizer).
  5. Les chiffres tabulaires ne sont pas crénés entre eux : ils tiennent leurs
     colonnes. Seul passe un écart que la police portait déjà et que l'outil a
     gardé, parce que sans lui les deux encres se gênaient.

Plusieurs polices d'un coup : donner les fichiers deux par deux, avant puis après.
"""
import os
import sys

import numpy as np
import uharfbuzz as hb
from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kern_lab  # noqa: E402
import oeil  # noqa: E402

SIGNES_COMPOSES = 200  # 200 signes : 40 000 paires passées par HarfBuzz
# Pour lire le crénage d'une paire, il faut que ses deux signes restent eux-mêmes.
SANS_SUBSTITUTIONS = {tag: False for tag in ("liga", "clig", "calt", "dlig", "ccmp", "locl", "rlig")}
LETTRES_A_ACCENTUER = "xqTHnoУ"
ACCENTS_FLOTTANTS = "\u0301\u0302\u0308\u0327\u030c"  # aigu, circonflexe, tréma, cédille, caron
EXEMPLES_CITES = 5  # le nombre de paires fautives que le rapport nomme, les plus fortes d'abord


def compose(fonte, texte, features):
    tampon = hb.Buffer()
    tampon.add_str(texte)
    tampon.guess_segment_properties()
    hb.shape(fonte, tampon, features)
    return tampon


def fonte_harfbuzz(chemin):
    with open(chemin, "rb") as fichier:
        return hb.Font(hb.Face(fichier.read()))


def controle(avant, apres):
    """Passe les cinq contrôles. Rend (tout est bon, les lignes du rapport)."""
    police_avant, police_apres = TTFont(avant), TTFont(apres)
    ordre = police_apres.getGlyphOrder()
    if ordre != police_avant.getGlyphOrder():
        return False, ["les deux fichiers n'ont pas les mêmes glyphes : ce n'est pas la même police"]
    numero = {nom: i for i, nom in enumerate(ordre)}
    cmap = police_apres.getBestCmap()
    crenage_avant = kern_lab.ancien_crenage(police_avant)
    crenage_apres = kern_lab.ancien_crenage(police_apres)
    rapport = []

    # 1. HarfBuzz lit-il ce que l'outil a écrit ?
    fonte = fonte_harfbuzz(apres)
    signes = [chr(code) for code in sorted(cmap) if kern_lab.se_juge(chr(code))][:SIGNES_COMPOSES]
    chasse = {nom: police_apres["hmtx"][nom][0] for nom in ordre}
    paires = desaccords = 0
    for premier in signes:
        for second in signes:
            glyphes = compose(fonte, premier + second, SANS_SUBSTITUTIONS)
            noms = [ordre[info.codepoint] for info in glyphes.glyph_infos]
            if noms != [cmap[ord(premier)], cmap[ord(second)]]:
                continue  # la police a remplacé la paire par autre chose
            paires += 1
            applique = glyphes.glyph_positions[0].x_advance - chasse[noms[0]]
            desaccords += int(applique != crenage_apres[numero[noms[0]], numero[noms[1]]])
    rapport.append(f"1. relu par HarfBuzz : {paires} paires, {desaccords} désaccords")

    # 2. Ce que l'outil ne juge pas n'a pas bougé.
    glyphes_juges = kern_lab.inventaire(police_apres)
    vue = oeil.regarde(police_apres, glyphes=[(nom, texte[0]) for nom, texte in glyphes_juges.items()])
    juge = np.array([nom in set(vue["noms"]) for nom in ordre])
    hors_jugement = ~(juge[:, None] & juge[None, :])
    changees = int((crenage_avant[hors_jugement] != crenage_apres[hors_jugement]).sum())
    rapport.append(
        f"2. paires non jugées : {int((crenage_avant[hors_jugement] != 0).sum())} crénées avant, {changees} changées"
    )

    # 3. Les accents flottants.
    fonte_avant = fonte_harfbuzz(avant)
    essais = deplaces = 0
    for lettre in LETTRES_A_ACCENTUER:
        for accent in ACCENTS_FLOTTANTS:
            if ord(lettre) not in cmap or ord(accent) not in cmap:
                continue
            places = [
                [(p.x_offset, p.y_offset) for p in compose(f, "n" + lettre + accent + "n", {"kern": False}).glyph_positions]
                for f in (fonte_avant, fonte)
            ]
            essais += 1
            deplaces += int(places[0] != places[1])
    rapport.append(f"3. accents flottants : {essais} essais, {deplaces} déplacés")

    # 4. Le contrôle des navigateurs.
    try:
        import ots
    except ImportError:
        valide = True
        rapport.append("4. ots : pas installé, contrôle sauté")
    else:
        resultat = ots.sanitize(apres, capture_output=True)
        valide = resultat.returncode == 0
        rapport.append("4. ots : " + ("passe" if valide else "ÉCHEC " + resultat.stderr.decode()[-150:]))

    # 5. Les chiffres tabulaires tiennent leurs colonnes.
    tabulaires = [numero[vue["noms"][g]] for g in kern_lab.chiffres_tabulaires(vue)]
    crenees = []
    if not tabulaires:
        rapport.append("5. chiffres tabulaires : la police n'en a pas")
    else:
        unite = police_apres["head"].unitsPerEm / 1000
        gardes = 0
        for premier in tabulaires:
            for second in tabulaires:
                valeur = crenage_apres[premier, second]
                if valeur > 0 and valeur == crenage_avant[premier, second]:
                    gardes += 1
                elif valeur:
                    crenees.append((-abs(valeur), f"« {ordre[premier]} {ordre[second]} » {int(round(valeur / unite))}"))
        ligne = f"5. chiffres tabulaires : {len(tabulaires) ** 2} paires entre eux, {len(crenees)} crénées"
        if crenees:
            exemples = [exemple for _, exemple in sorted(crenees)[:EXEMPLES_CITES]]
            ligne += f" ({', '.join(exemples)}{'…' if len(crenees) > EXEMPLES_CITES else ''})"
        elif gardes:
            ligne += f" ({gardes} écart{'s' if gardes > 1 else ''} d'avant gardé{'s' if gardes > 1 else ''})"
        rapport.append(ligne)

    return desaccords == 0 and changees == 0 and deplaces == 0 and valide and not crenees, rapport


def principal():
    fichiers = sys.argv[1:]
    if not fichiers or len(fichiers) % 2:
        sys.exit(__doc__)
    for fichier in fichiers:
        if not os.path.isfile(fichier):
            sys.exit(f"{fichier} : ce fichier n'existe pas")
    tout_bon = True
    for avant, apres in zip(fichiers[::2], fichiers[1::2]):
        bon, rapport = controle(avant, apres)
        tout_bon &= bon
        print(f"{os.path.basename(apres)} : " + " | ".join(rapport), flush=True)
    print("TOUT BON" if tout_bon else "À REVOIR")
    sys.exit(0 if tout_bon else 1)


if __name__ == "__main__":
    principal()
