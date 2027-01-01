"""Le contrôle voit un crénage posé entre deux chiffres tabulaires.

    python3 -m pytest outils/kern-lab/tests -q

controle.py relit une police crénée contre son fichier d'avant. Des chiffres
tabulaires crénés entre eux ne tiennent plus leurs colonnes : le contrôle doit
le dire, et ne rien dire d'un écart que la police portait déjà et que l'outil
a gardé (voir kern_lab.tient_les_ecarts).

Les sujets sont les petites polices de polices_d_essai.py.
"""
import os
import sys

import pytest
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..")))
sys.dont_write_bytecode = True
import controle  # noqa: E402
import kern_lab  # noqa: E402
from modele import Modele  # noqa: E402
from polices_d_essai import police_d_essai  # noqa: E402


@pytest.fixture(scope="module")
def modele():
    return Modele()


def ecrit(dossier, nom, crenage=None, **dessin):
    """Écrit une police d'essai avec ses chiffres ; `crenage` : des règles de crénage à lui donner."""
    police = police_d_essai(chiffres=True, **dessin)
    if crenage:
        addOpenTypeFeaturesFromString(police, "feature kern { %s } kern;" % crenage)
    chemin = str(dossier / nom)
    police.save(chemin)
    return chemin


def ligne_des_chiffres(rapport):
    return next(ligne for ligne in rapport if "chiffres tabulaires" in ligne)


def test_le_controle_voit_des_chiffres_tabulaires_crenes_entre_eux(tmp_path):
    avant = ecrit(tmp_path, "avant.ttf")
    apres = ecrit(tmp_path, "apres.ttf", crenage="pos seven.tf four.tf -25; pos six.tf one.tf -20;")

    bon, rapport = controle.controle(avant, apres)

    assert not bon
    assert ligne_des_chiffres(rapport) == "5. chiffres tabulaires : 100 paires entre eux, 2 crénées (« seven.tf four.tf » -25, « six.tf one.tf » -20)"


def test_une_police_crenee_par_l_outil_passe_le_controle_des_chiffres(modele, tmp_path):
    avant = ecrit(tmp_path, "avant.ttf")
    apres = ecrit(tmp_path, "apres.ttf")
    kern_lab.crene(apres, modele)

    bon, rapport = controle.controle(avant, apres)

    assert bon, rapport
    assert ligne_des_chiffres(rapport) == "5. chiffres tabulaires : 100 paires entre eux, 0 crénées"


def test_un_ecart_que_la_police_portait_deja_n_est_pas_une_faute(modele, tmp_path):
    # Le 5 et le 2 tabulaires remplissent leur chasse : la police les tenait écartés de 30.
    avant = ecrit(tmp_path, "avant.ttf", crenage="pos five.tf two.tf 30;", chasse_tabulaire=400)
    apres = ecrit(tmp_path, "apres.ttf", crenage="pos five.tf two.tf 30;", chasse_tabulaire=400)
    kern_lab.crene(apres, modele)

    bon, rapport = controle.controle(avant, apres)

    assert bon, rapport
    assert ligne_des_chiffres(rapport) == "5. chiffres tabulaires : 100 paires entre eux, 0 crénées (1 écart d'avant gardé)"


def test_sans_chiffres_tabulaires_le_controle_le_dit(tmp_path):
    avant = str(tmp_path / "avant.ttf")
    police_d_essai().save(avant)

    bon, rapport = controle.controle(avant, avant)

    assert bon, rapport
    assert ligne_des_chiffres(rapport) == "5. chiffres tabulaires : la police n'en a pas"
