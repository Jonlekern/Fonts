"""L'œil compte chaque signe depuis l'approche de sa propre casse.

    python3 -m pytest outils/kern-lab/tests -q

Un crénage se compte depuis l'approche : si un dessinateur écarte toutes ses
capitales d'un même pas, le bon crénage ne bouge pas, et l'œil doit voir les
mêmes paires. Il lit donc l'approche des capitales sur les capitales droites
(H, I, N…), et celle des minuscules sur le n.

Les sujets sont de petites polices fabriquées pour l'occasion, en rectangles
et en triangles (polices_d_essai.py) : on sait au millième près ce que l'œil
doit y lire.
"""
import os
import sys

import numpy as np
import pytest

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..")))
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..", "entrainement")))
sys.dont_write_bytecode = True
import banc  # noqa: E402
import kern_lab  # noqa: E402
import oeil  # noqa: E402
from modele import Modele  # noqa: E402
from polices_d_essai import (  # noqa: E402
    APPROCHE_DES_FUTS,
    APPROCHE_DU_N,
    SAILLIE_D_UN_RIVET,
    police_d_essai,
)

def paire(vue, premier, second):
    """Les traits d'une paire, et son creux."""
    i, j = vue["chars"].index(premier), vue["chars"].index(second)
    traits = oeil.traits(vue, i)
    return traits[j], float(oeil.creux(traits)[j])


def test_l_approche_des_capitales_se_lit_sur_les_capitales_droites():
    vue = oeil.regarde(police_d_essai())

    assert (vue["lsb_cap"], vue["rsb_cap"]) == pytest.approx((APPROCHE_DES_FUTS, APPROCHE_DES_FUTS))
    assert (vue["lsb"], vue["rsb"]) == pytest.approx(APPROCHE_DU_N)


def test_entre_deux_capitales_droites_il_n_y_a_pas_de_creux():
    vue = oeil.regarde(police_d_essai())

    traits, creux = paire(vue, "H", "N")

    a_mi_hauteur = traits[: oeil.NB_BANDES][oeil.MILIEU_DES_X]
    assert a_mi_hauteur == pytest.approx(0, abs=1e-6)
    assert creux == pytest.approx(0, abs=1e-6)


@pytest.mark.parametrize("premier, second", [("H", "n"), ("n", "H")])
def test_une_capitale_et_une_minuscule_chacune_depuis_son_approche(premier, second):
    vue = oeil.regarde(police_d_essai())

    traits, _ = paire(vue, premier, second)

    assert traits[: oeil.NB_BANDES][oeil.MILIEU_DES_X] == pytest.approx(0, abs=1e-6)


def test_ecarter_toutes_les_capitales_ne_change_rien_a_ce_que_voit_l_oeil():
    telle_quelle = oeil.regarde(police_d_essai())
    ecartee = oeil.regarde(police_d_essai(pas=90))

    assert ecartee["rsb_cap"] == pytest.approx(telle_quelle["rsb_cap"] + 90)
    for i, caractere in enumerate(telle_quelle["chars"]):
        avant, apres = oeil.traits(telle_quelle, i), oeil.traits(ecartee, i)
        assert apres == pytest.approx(avant, abs=1e-5), f"les paires qui commencent par {caractere}"


def test_les_paires_sans_capitale_se_comptent_toujours_depuis_le_blanc_entre_deux_n():
    vue = oeil.regarde(police_d_essai())
    n, o = vue["chars"].index("n"), vue["chars"].index("o")

    traits, _ = paire(vue, "n", "o")

    ecart = (vue["D"][n] + vue["G"][o] - vue["d"]) / vue["xh"]
    attendu = np.clip(np.where(np.isfinite(ecart), ecart, oeil.PLAFOND_ECART), -1, oeil.PLAFOND_ECART)
    assert vue["d"] == pytest.approx(sum(APPROCHE_DU_N))
    assert traits[: oeil.NB_BANDES] == pytest.approx(attendu, abs=1e-6)


def test_des_rivets_sur_les_futs_ne_passent_pas_pour_les_futs():
    vue = oeil.regarde(police_d_essai(rivets=True))
    au_rivet = APPROCHE_DES_FUTS - SAILLIE_D_UN_RIVET

    _, creux = paire(vue, "H", "N")

    # à mi-hauteur d'x on ne voit que des rivets : l'approche se lit sur toute la hauteur,
    # et elle reste plus près du fût que du rivet
    assert vue["rsb_cap"] > au_rivet + SAILLIE_D_UN_RIVET / 2
    assert creux == pytest.approx(0, abs=1e-6)


def test_le_trait_de_sortie_du_n_ne_deplace_pas_les_capitales():
    sans = oeil.regarde(police_d_essai())
    avec = oeil.regarde(police_d_essai(sortie=150))

    assert (avec["lsb_cap"], avec["rsb_cap"]) == pytest.approx((sans["lsb_cap"], sans["rsb_cap"]))
    ce_qui_decrit_la_paire = slice(0, oeil.NB_TRAITS - 8)  # les huit derniers traits décrivent la police, n compris
    for premier, second in (("H", "N"), ("A", "V"), ("T", "A")):
        vu_avec, vu_sans = paire(avec, premier, second)[0], paire(sans, premier, second)[0]
        assert vu_avec[ce_qui_decrit_la_paire] == pytest.approx(vu_sans[ce_qui_decrit_la_paire], abs=1e-6)


def test_l_approche_des_capitales_ne_depend_pas_des_signes_qu_on_lit():
    police = police_d_essai()

    toute = oeil.regarde(police)
    trois_signes = oeil.regarde(police, signes="AVo")

    assert (trois_signes["lsb_cap"], trois_signes["rsb_cap"]) == pytest.approx((toute["lsb_cap"], toute["rsb_cap"]))


def test_une_police_tout_en_capitales_se_lit_aussi():
    vue = oeil.regarde(police_d_essai(tout_en_capitales=True))

    assert (vue["lsb_cap"], vue["rsb_cap"]) == pytest.approx((APPROCHE_DES_FUTS, APPROCHE_DES_FUTS))
    for premier, second in (("H", "N"), ("H", "n"), ("n", "n")):
        assert paire(vue, premier, second)[1] == pytest.approx(0, abs=1e-6), premier + second


def test_en_cyrillique_l_approche_se_lit_sur_les_capitales_cyrilliques():
    vue = oeil.regarde(police_d_essai(pas=30, cyrillique=True))

    _, creux = paire(vue, "Н", "И")

    assert (vue["lsb_cap"], vue["rsb_cap"]) == pytest.approx((APPROCHE_DES_FUTS + 30, APPROCHE_DES_FUTS + 30))
    assert (vue["lsb"], vue["rsb"]) == pytest.approx(APPROCHE_DU_N)
    assert creux == pytest.approx(0, abs=1e-6)


def test_ecarter_toutes_les_capitales_ne_change_pas_le_crenage_que_l_outil_juge():
    modele = Modele()
    habitudes = modele.habitudes()

    tel_quel = kern_lab.juge(oeil.regarde(police_d_essai()), modele, *habitudes)
    ecarte = kern_lab.juge(oeil.regarde(police_d_essai(pas=90)), modele, *habitudes)

    assert tel_quel.min() < -20, "l'œil ne rapproche rien dans cette police : l'essai ne prouverait rien"
    assert np.abs(ecarte - tel_quel).max() < 0.01  # en unités de la police


# ---------------------------------------------------------------------------
# Le banc des capitales déplacées (entrainement/banc.py rythme)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("pas", [90, -30])
def test_le_banc_deplace_les_capitales_d_une_police_et_elles_seules(pas):
    police = police_d_essai(accents=True)

    banc.ecarte_les_capitales(police, pas)

    vue, attendue = oeil.regarde(police), oeil.regarde(police_d_essai(pas=pas, accents=True))
    assert "É" in vue["chars"] and "é" in vue["chars"]
    assert (vue["lsb_cap"], vue["rsb_cap"]) == pytest.approx((APPROCHE_DES_FUTS + pas, APPROCHE_DES_FUTS + pas))
    assert (vue["lsb"], vue["rsb"]) == pytest.approx(APPROCHE_DU_N)
    for mesure in ("G", "D", "adv"):
        assert vue[mesure] == pytest.approx(attendue[mesure], nan_ok=True), mesure


def test_la_borne_d_une_demi_chasse_se_desserre_a_partir_du_vingtieme_des_maitres_le_plus_profond():
    """Un rapprochement ne dépasse la moitié de la chasse du plus étroit des
    deux signes que pour imiter les maîtres les plus profonds. Leur profondeur
    est celle que l'œil mesure : quand sa lecture change, elle change, et le
    seuil doit la suivre."""
    modele = Modele()
    _, _, du_maitre_median = modele.habitudes(50, 50, 50)
    _, _, au_95e_centile = modele.habitudes(50, 50, 95)
    _, _, du_plus_profond = modele.habitudes(50, 50, 100)
    debut, fin = kern_lab.PROFONDEUR_QUI_DESSERRE

    assert debut == pytest.approx(au_95e_centile, abs=0.005)
    assert au_95e_centile < fin < du_plus_profond
    assert kern_lab.garde_corps_pour(du_maitre_median) == kern_lab.GARDE_CORPS
    assert kern_lab.garde_corps_pour(du_plus_profond) == kern_lab.GARDE_CORPS_PROFOND
