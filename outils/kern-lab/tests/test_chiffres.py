"""Les chiffres tabulaires ne sont pas crénés entre eux.

    python3 -m pytest outils/kern-lab/tests -q

Des chiffres tous de même chasse sont faits pour s'aligner en colonnes : le
moindre crénage entre eux casse la colonne. Quand la police porte aussi des
chiffres proportionnels de même dessin, les deux jeux se présentent pareil à
leurs voisins : rien de ce que l'outil donne aux uns ne doit déborder sur les
autres.

Le sujet est une petite police de polices_d_essai.py : dix chiffres
proportionnels et leurs dix pendants tabulaires.
"""
import os
import sys

import numpy as np
import pytest
from fontTools.ttLib import TTFont

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..")))
sys.dont_write_bytecode = True
import kern_lab  # noqa: E402
import oeil  # noqa: E402
from modele import Modele  # noqa: E402
from polices_d_essai import CHIFFRES, police_d_essai  # noqa: E402

PROPORTIONNELS = [nom for _, nom, _ in CHIFFRES]
TABULAIRES = [nom + ".tf" for nom in PROPORTIONNELS]


@pytest.fixture(scope="module")
def modele():
    return Modele()


@pytest.fixture
def police(tmp_path):
    chemin = str(tmp_path / "Essai-Regular.ttf")
    police_d_essai(chiffres=True).save(chemin)
    return chemin


def crenage_ecrit(chemin):
    """Le crénage que porte le fichier : {(premier glyphe, second glyphe): valeur}, zéros compris."""
    police = TTFont(chemin)
    ordre = police.getGlyphOrder()
    matrice = kern_lab.ancien_crenage(police)
    return {(a, b): int(matrice[i, j]) for i, a in enumerate(ordre) for j, b in enumerate(ordre)}


def test_aucune_des_cent_paires_de_chiffres_tabulaires_n_est_crenee(modele, police):
    kern_lab.crene(police, modele)

    ecrit = crenage_ecrit(police)
    assert ecrit[("seven", "four")] < 0, "l'outil ne rapproche pas le 7 du 4 proportionnels : l'essai ne prouverait rien"
    crenees = {a + " " + b: ecrit[(a, b)] for a in TABULAIRES for b in TABULAIRES if ecrit[(a, b)]}
    assert crenees == {}


def test_les_chiffres_tabulaires_ne_tirent_pas_vers_zero_les_chiffres_proportionnels_de_meme_flanc(modele):
    police = police_d_essai(chiffres=True)
    glyphes = kern_lab.inventaire(police)
    vue = oeil.regarde(police, glyphes=[(nom, texte[0]) for nom, texte in glyphes.items()])
    rang = {nom: g for g, nom in enumerate(vue["noms"])}
    jugement = kern_lab.juge(vue, modele, *modele.habitudes())
    sept_quatre = jugement[rang["seven"], rang["four"]]
    assert sept_quatre < -20, "l'œil ne rapproche pas le 7 du 4 : l'essai ne prouverait rien"

    propre = kern_lab.met_au_propre(jugement, vue, [glyphes[nom] for nom in vue["noms"]], unite=1.0)

    # le 7 et le 4 proportionnels gardent le jugement de l'œil, à l'arrondi près
    assert propre[rang["seven"], rang["four"]] == pytest.approx(sept_quatre, abs=kern_lab.PAS / 2 + 0.01)


def test_des_chiffres_tabulaires_qui_se_touchent_ne_sont_pas_ecartes(modele, tmp_path, monkeypatch):
    # Le 2, le 5 et le 8 remplissent toute leur chasse : « 52 » se touche. Les
    # écarter casserait la colonne : c'est leur chasse qu'il faudrait élargir.
    chemin = str(tmp_path / "Essai-Regular.ttf")
    police_d_essai(chiffres=True, chasse_tabulaire=400).save(chemin)
    # la forêt de ce qui se cogne dirait d'écarter tout ce qui se touche
    monkeypatch.setattr(modele, "ecarterait", lambda traits, part, ampleur: np.ones(len(traits)))

    compte_rendu = kern_lab.crene(chemin, modele)

    ecrit = crenage_ecrit(chemin)
    assert ecrit[("T", "seven.tf")] > 0, "l'outil n'écarte pas le T du 7 tabulaire qui le touche : l'essai ne prouverait rien"
    crenees = {a + " " + b: ecrit[(a, b)] for a in TABULAIRES for b in TABULAIRES if ecrit[(a, b)]}
    assert crenees == {}
    # et le compte rendu ne compte que ce qui est écarté pour de bon
    assert compte_rendu["ecartees"].startswith(str(sum(1 for valeur in ecrit.values() if valeur > 0)) + ",")
