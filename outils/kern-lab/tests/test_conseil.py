"""Le conseil du compte rendu.

Sans réglage, Kern Lab crène comme le maître médian. Une police qui portait
déjà un crénage bien plus ample en ressort timide : un titrage créné à −80 sous
ses A revient à −35. Le compte rendu le dit, et nomme les réglages qui y
répondent.

Mesuré sur 130 polices de maîtres que l'œil n'a jamais vues. Quand le réglage
par défaut garde moins de 40 % du rapprochement que leur dessinateur avait
posé (27 polices), --comme-avant ramène l'erreur de 7,2 à 5,9 millièmes de
cadratin, --style genereux à 6,1 et --style profond à 6,6. Quand il en garde
davantage (103 polices), ces deux styles font pire que le réglage par défaut
(5,4 et 4,6 contre 4,0) : là, pas de conseil.
"""
import os
import shutil
import subprocess
import sys

import numpy as np
import pytest
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

ICI = os.path.dirname(os.path.abspath(__file__))
KERN_LAB = os.path.normpath(os.path.join(ICI, ".."))
sys.path.insert(0, ICI)
sys.path.insert(0, KERN_LAB)
sys.dont_write_bytecode = True
import kern_lab  # noqa: E402
import oeil  # noqa: E402
import styles  # noqa: E402
from modele import Modele  # noqa: E402
from polices_d_essai import police_d_essai  # noqa: E402

# Un crénage de titrage : seize paires, toutes à −160. Deux blocs de casses y
# sont travaillés (capitale puis capitale, capitale puis minuscule) : on peut en
# relever les habitudes.
AMPLE = " ".join(
    f"pos {premier} {second} -160;"
    for premier, seconds in (("T", "AOonv"), ("V", "AOonv"), ("A", "TVOv"), ("O", "TV"))
    for second in seconds
)
# Six paires à −600, deux par bloc de casses : trop peu pour y lire des habitudes.
TROP_MAIGRE = "pos T o -600; pos T n -600; pos T A -600; pos A T -600; pos T period -600; pos V period -600;"


@pytest.fixture(scope="module")
def modele():
    return Modele()


def ecrit(dossier, nom="Essai-Regular.ttf", crenage=None):
    police = police_d_essai()
    if crenage:
        addOpenTypeFeaturesFromString(police, "feature kern { %s } kern;" % crenage)
    chemin = str(dossier / nom)
    police.save(chemin)
    return chemin


def rapprochement(chemin):
    """La somme des rapprochements que porte le fichier, entre signes jugés, en unités."""
    police = kern_lab.ouvre(chemin)
    vue = oeil.regarde(police, glyphes=[(nom, texte[0]) for nom, texte in kern_lab.inventaire(police).items()])
    numero = police.getReverseGlyphMap()
    juges = np.array([numero[nom] for nom in vue["noms"]])
    return float(-np.minimum(kern_lab.ancien_crenage(police)[np.ix_(juges, juges)], 0).sum())


def test_une_police_crenee_bien_plus_ample_recoit_un_conseil(modele, tmp_path):
    chemin = ecrit(tmp_path, crenage=AMPLE)
    avant = rapprochement(chemin)

    compte_rendu = kern_lab.crene(chemin, modele, garde_fous=False)

    gardee = rapprochement(chemin) / avant
    assert gardee < 0.40, "le réglage par défaut a gardé trop de l'ancien crénage : l'essai ne prouve rien"
    assert compte_rendu["rapprochement_garde"] == pytest.approx(gardee)
    conseil = compte_rendu["conseil"]
    assert f"{100 * gardee:.0f} % du rapprochement" in conseil
    for reglage in ("--comme-avant", "--style genereux", "--style profond"):
        assert reglage in conseil


def test_le_conseil_vaut_aussi_pour_un_essai(modele, tmp_path):
    compte_rendu = kern_lab.crene(ecrit(tmp_path, crenage=AMPLE), modele, essai=True)

    assert "--comme-avant" in compte_rendu["conseil"]


def test_une_police_que_le_reglage_par_defaut_ne_desserre_guere_ne_recoit_pas_de_conseil(modele, tmp_path):
    chemin = ecrit(tmp_path)
    kern_lab.crene(chemin, modele, garde_fous=False)  # elle porte maintenant le crénage du réglage par défaut

    compte_rendu = kern_lab.crene(chemin, modele, garde_fous=False)

    assert compte_rendu["rapprochement_garde"] == pytest.approx(1.0, abs=0.05)
    assert "conseil" not in compte_rendu


def test_une_police_sans_crenage_ne_recoit_pas_de_conseil(modele, tmp_path):
    compte_rendu = kern_lab.crene(ecrit(tmp_path), modele, garde_fous=False)

    assert "conseil" not in compte_rendu
    assert "rapprochement_garde" not in compte_rendu


def test_pas_de_conseil_quand_l_ancien_crenage_est_trop_maigre_pour_qu_on_en_reprenne_les_habitudes(modele, tmp_path):
    chemin = ecrit(tmp_path, crenage=TROP_MAIGRE)

    compte_rendu = kern_lab.crene(chemin, modele, garde_fous=False)

    assert compte_rendu["rapprochement_garde"] < 0.40, "l'essai ne prouve rien"
    assert "conseil" not in compte_rendu


@pytest.mark.parametrize(
    "reglage",
    [
        dict(comme_avant=True),
        dict(minutie=20),
        dict(vigueur=20),
        dict(profondeur=30),
        dict(plafond=20),
        dict(blanc_mini=150),
        dict(table_rase=True),
        "un style",
        "comme une autre",
    ],
    ids=lambda reglage: reglage if isinstance(reglage, str) else next(iter(reglage)),
)
def test_pas_de_conseil_a_qui_a_choisi_son_reglage(modele, tmp_path, reglage):
    chemin = ecrit(tmp_path, crenage=AMPLE)
    if reglage == "un style":
        reglage = dict(style=styles.lis("sobre"))
    elif reglage == "comme une autre":
        reglage = dict(comme=kern_lab.lecon_d_une_police(shutil.copyfile(chemin, str(tmp_path / "reference.ttf"))))

    compte_rendu = kern_lab.crene(chemin, modele, essai=True, **reglage)

    assert "conseil" not in compte_rendu


def test_le_conseil_s_affiche_a_la_ligne_de_commande(tmp_path):
    chemin = ecrit(tmp_path, crenage=AMPLE)

    sortie = subprocess.run(
        [sys.executable, os.path.join(KERN_LAB, "kern_lab.py"), "--essai", chemin], capture_output=True, text=True
    )

    assert sortie.returncode == 0, sortie.stderr
    conseils = [ligne for ligne in sortie.stdout.splitlines() if ligne.startswith("  conseil : ")]
    assert len(conseils) == 1
    assert "--comme-avant" in conseils[0] and "--style profond" in conseils[0]
