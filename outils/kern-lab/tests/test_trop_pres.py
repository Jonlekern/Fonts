"""Ce que Kern Lab rapproche ne se cogne pas, variantes de dessin comprises.

    python3 -m pytest outils/kern-lab/tests -q

Les deux garde-fous du studio ne regardent que les signes qu'on peut taper.
Une variante de dessin (ss01, swsh…) n'a pas de code : l'outil la crène comme
les autres, et rien ne desserrait ce qu'il avait trop rapproché. Hors du
dépôt, sans les garde-fous, rien ne desserrait non plus les autres signes.

Les sujets sont deux polices du dépôt, copiées dans un dossier temporaire :
elles ne servent qu'à faire tourner l'outil, rien n'est appris de leur
crénage. Sans elles, les essais sont sautés.
"""
import os
import shutil
import sys

import numpy as np
import pytest

ICI = os.path.dirname(os.path.abspath(__file__))
KERN_LAB = os.path.normpath(os.path.join(ICI, ".."))
sys.path.insert(0, KERN_LAB)
sys.dont_write_bytecode = True
import encre  # noqa: E402
import kern_lab  # noqa: E402
import oeil  # noqa: E402
from modele import Modele  # noqa: E402

DEPOT = os.path.normpath(os.path.join(KERN_LAB, "..", ".."))
AVEC_VARIANTES = os.path.join("kinovar", "fonts", "otf", "KINOVAR-Bukvitsa.otf")  # ses variantes ss01 n'ont pas de code
SANS_HISTOIRE = os.path.join("shkval", "fonts", "otf", "SHKVAL-Shtil.otf")


@pytest.fixture(scope="module")
def modele():
    return Modele()


def copie_de(police, dossier):
    """Une copie de travail d'une police du dépôt. Sans elle, l'essai est sauté."""
    chemin = os.path.join(DEPOT, police)
    if not os.path.exists(chemin):
        pytest.skip(f"il faut les polices du dépôt : {os.path.dirname(police)}")
    return shutil.copyfile(chemin, str(dossier / os.path.basename(police)))


def regarde(chemin):
    """La police telle que l'outil la voit : (la vue, son encre, le crénage entre signes jugés, l'unité)."""
    police = kern_lab.ouvre(chemin)
    glyphes = kern_lab.inventaire(police)
    vue = oeil.regarde(police, glyphes=[(nom, texte[0]) for nom, texte in glyphes.items()])
    numero = police.getReverseGlyphMap()
    juges = np.array([numero[nom] for nom in vue["noms"]])
    crenage = kern_lab.ancien_crenage(police)[np.ix_(juges, juges)].astype(float)
    return vue, encre.Encre(vue, police.getGlyphSet()), crenage, police["head"].unitsPerEm / 1000, police


def alerte_de(vue, de_l_encre, unite, police):
    """La mesure d'alerte du studio (stay_away.py) : un cinquième du blanc entre
    l'encre de deux n qui se suivent, de 6 à 20 millièmes de cadratin."""
    n = list(vue["noms"]).index(police.getBestCmap()[ord("n")])
    return min(max(6 * unite, 0.20 * de_l_encre.blanc(n, n)), 20 * unite)


def trop_pres(chemin):
    """Les paires de signes jugés que le crénage du fichier a collées : il les
    rapproche, leur blanc passe sous l'alerte, et il était plus grand sans crénage."""
    vue, de_l_encre, crenage, unite, police = regarde(chemin)
    alerte = alerte_de(vue, de_l_encre, unite, police)
    proches = de_l_encre.qui_se_frolent(crenage, alerte, np.argwhere(crenage < 0))
    return [
        (vue["noms"][i], vue["noms"][j])
        for i, j in proches
        if de_l_encre.blanc(i, j, crenage[i, j]) < de_l_encre.blanc(i, j) - 0.5
    ]


def test_une_variante_de_dessin_n_est_pas_collee_a_sa_voisine(modele, tmp_path):
    copie = copie_de(AVEC_VARIANTES, tmp_path)
    compte_rendu = kern_lab.crene(copie, modele)
    assert compte_rendu["dont_sans_code"] > 0  # le sujet a bien des variantes que l'outil juge
    assert trop_pres(copie) == []


def test_le_compte_rendu_dit_ce_qui_a_ete_desserre(modele, tmp_path):
    copie = copie_de(AVEC_VARIANTES, tmp_path)
    compte_rendu = kern_lab.crene(copie, modele)
    assert compte_rendu["desserrees"] > 0


def test_sans_les_garde_fous_du_studio_rien_n_est_colle_non_plus(modele, tmp_path):
    copie = copie_de(SANS_HISTOIRE, tmp_path)
    kern_lab.crene(copie, modele, vigueur=100, garde_fous=False, table_rase=True)
    assert trop_pres(copie) == []


def test_un_essai_annonce_ce_que_le_fichier_portera(modele, tmp_path):
    copie = copie_de(SANS_HISTOIRE, tmp_path)
    essai = kern_lab.crene(copie, modele, vigueur=100, garde_fous=False, table_rase=True, essai=True)
    ecrit = kern_lab.crene(copie, modele, vigueur=100, garde_fous=False, table_rase=True)
    assert (essai["paires_apres"], essai["plus_serre"], essai["desserrees"]) == (
        ecrit["paires_apres"], ecrit["plus_serre"], ecrit["desserrees"])


def test_une_paire_trop_rapprochee_est_desserree_et_elle_seule(tmp_path):
    copie = copie_de(SANS_HISTOIRE, tmp_path)
    vue, de_l_encre, _, unite, police = regarde(copie)
    rang = {nom: k for k, nom in enumerate(vue["noms"])}
    cmap = police.getBestCmap()
    t, o, a = (rang[cmap[ord(c)]] for c in "ToA")
    crenage = np.zeros((len(rang), len(rang)))
    crenage[t, o] = -600 * unite  # le o passerait sous le T jusqu'à toucher son fût
    crenage[t, a] = -20 * unite   # rien à dire
    alerte = alerte_de(vue, de_l_encre, unite, police)
    assert de_l_encre.blanc(t, o, crenage[t, o]) < alerte

    blanc_des_n = kern_lab.blanc_entre_deux_n(vue, de_l_encre, cmap)
    corrige, desserrees = kern_lab.desserre_ce_qui_est_trop_pres(crenage, vue, de_l_encre, unite, blanc_des_n)

    assert desserrees == [(t, o)]
    assert crenage[t, o] == -600 * unite  # la matrice donnée n'est pas modifiée
    assert crenage[t, o] < corrige[t, o] <= 0
    assert corrige[t, o] % (kern_lab.PAS * unite) == 0
    assert de_l_encre.blanc(t, o, corrige[t, o]) >= alerte
    # … et pas plus desserrée qu'il ne faut : un cran plus serré, elle était encore trop près
    un_cran = corrige[t, o] - kern_lab.PAS * unite
    assert de_l_encre.blanc(t, o, un_cran) < min(de_l_encre.blanc(t, o), 2 * alerte)
    corrige[t, o] = crenage[t, o]
    assert np.array_equal(corrige, crenage)
