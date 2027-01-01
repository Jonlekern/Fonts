"""Le blanc minimum : ce que Kern Lab rapproche garde un blanc, tenu juste ce qu'il faut.

    python3 -m pytest outils/kern-lab/tests -q

Sous un certain blanc, deux encres rapprochées se gênent : l'outil desserre
la paire. Il la desserre juste assez pour retrouver ce blanc, cran par cran,
et pas plus. Avant, il revenait d'un coup au double, et reprenait en entier
l'écart que portait l'ancien crénage : une paire tombée juste sous le seuil
ressortait à trente millièmes de sa voisine restée juste au-dessus, et deux
polices presque pareilles n'avaient plus le même crénage.

Ce blanc minimum est par défaut un cinquième du blanc entre deux n, de 10 à 20
millièmes de cadratin : la mesure d'alerte du studio, qui, elle, descend à 6.
Avec --comme-avant, c'est le plus petit blanc que laissait l'ancien crénage.
--blanc-mini le donne à la main. Aucune paire ne reste pile dessus : le
garde-fou du studio, qui compare sans tolérance, la renverrait au double.

Les sujets sont les petites polices de polices_d_essai.py, sur mille unités
par cadratin, où tout se calcule de tête : entre le fût du T et le pied du A,
190 de blanc sans crénage, et une unité de moins par unité de crénage.
"""
import os
import re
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
import encre  # noqa: E402
import kern_lab  # noqa: E402
import oeil  # noqa: E402
from modele import Modele  # noqa: E402
from polices_d_essai import police_d_essai  # noqa: E402

PAS = kern_lab.PAS  # la police d'essai compte mille unités par cadratin : une unité, un millième


@pytest.fixture(scope="module")
def modele():
    return Modele()


def ecrit(dossier, nom="Essai-Regular.ttf", crenage=None, **dessin):
    """Écrit une police d'essai ; `crenage` : des règles de crénage à lui donner."""
    police = police_d_essai(**dessin)
    if crenage:
        addOpenTypeFeaturesFromString(police, "feature kern { %s } kern;" % crenage)
    chemin = str(dossier / nom)
    police.save(chemin)
    return chemin


class Sujet:
    """Une police telle que l'outil la voit : sa vue, son encre, le crénage
    qu'elle porte entre signes jugés, et le rang de chaque signe."""

    def __init__(self, chemin):
        police = kern_lab.ouvre(chemin)
        glyphes = kern_lab.inventaire(police)
        self.vue = oeil.regarde(police, glyphes=[(nom, texte[0]) for nom, texte in glyphes.items()])
        numero = police.getReverseGlyphMap()
        juges = np.array([numero[nom] for nom in self.vue["noms"]])
        self.crenage = kern_lab.ancien_crenage(police)[np.ix_(juges, juges)].astype(float)
        self.encre = encre.Encre(self.vue, police.getGlyphSet())
        self.rang = {nom: g for g, nom in enumerate(self.vue["noms"])}
        self.textes = [glyphes[nom] for nom in self.vue["noms"]]
        self.nombre = len(self.rang)

    def blanc(self, i, j, crenage=0.0):
        return self.encre.blanc(i, j, crenage)

    def rapprochees(self):
        """Les paires que le crénage du fichier rapproche : [(i, j, sa valeur)]."""
        return [(int(i), int(j), float(self.crenage[i, j])) for i, j in np.argwhere(self.crenage < 0)]

    def nom(self, i, j):
        return f"{self.vue['noms'][i]} {self.vue['noms'][j]}"


def sous_le_blanc(sujet, blanc_mini):
    """Les paires rapprochées qui ne tiennent pas le blanc minimum (ou, s'il
    est plus petit, le blanc de la police sans crénage) : {paire: blanc}."""
    return {
        sujet.nom(i, j): round(sujet.blanc(i, j, valeur), 1)
        for i, j, valeur in sujet.rapprochees()
        if sujet.blanc(i, j, valeur) < min(blanc_mini, sujet.blanc(i, j)) - 1e-6
    }


# ------------------------------------------------ desserrer juste ce qu'il faut
def test_une_paire_sous_le_blanc_minimum_est_desserree_juste_ce_qu_il_faut(tmp_path):
    sujet = Sujet(ecrit(tmp_path))
    t, a, h = (sujet.rang[nom] for nom in "TAH")
    crenage = np.zeros((sujet.nombre, sujet.nombre))
    crenage[t, a] = -180  # il reste 10 entre le fût du T et le pied du A
    crenage[a, t] = -150  # il reste 40 : pile le blanc minimum, rien à dire
    crenage[h, h] = -20   # il reste 140
    assert sujet.blanc(t, a, -180) == pytest.approx(10)

    corrige, desserrees = kern_lab.desserre_ce_qui_est_trop_pres(crenage, sujet.encre, 1.0, 40.0)

    assert desserrees == [(t, a)]
    assert corrige[t, a] == -150  # 40 de blanc ; un cran plus serré, il n'en restait que 35
    assert crenage[t, a] == -180  # la matrice donnée n'est pas modifiée
    corrige[t, a] = crenage[t, a]
    assert np.array_equal(corrige, crenage)


def test_une_paire_juste_sous_le_blanc_minimum_ne_saute_pas_loin_de_sa_voisine_restee_juste_au_dessus(tmp_path):
    sujet = Sujet(ecrit(tmp_path))
    t, a = sujet.rang["T"], sujet.rang["A"]
    crenage = np.zeros((sujet.nombre, sujet.nombre))
    crenage[t, a] = -155  # il reste 35 : juste sous le blanc minimum
    crenage[a, t] = -150  # il reste 40 : juste au-dessus

    corrige, _ = kern_lab.desserre_ce_qui_est_trop_pres(crenage, sujet.encre, 1.0, 38.0)

    assert abs(corrige[t, a] - corrige[a, t]) <= PAS


def test_desserrer_ne_laisse_pas_de_valeur_sous_la_zone_morte(tmp_path):
    sujet = Sujet(ecrit(tmp_path))
    t, a = sujet.rang["T"], sujet.rang["A"]
    crenage = np.zeros((sujet.nombre, sujet.nombre))
    crenage[t, a] = -20  # il reste 170 ; pour en tenir 180, il faudrait −10 : autant ne pas créner

    corrige, desserrees = kern_lab.desserre_ce_qui_est_trop_pres(crenage, sujet.encre, 1.0, 180.0)

    assert desserrees == [(t, a)]
    assert corrige[t, a] == 0


def test_on_ne_desserre_jamais_au_dela_du_blanc_de_la_police_sans_crenage(tmp_path):
    sujet = Sujet(ecrit(tmp_path))
    a = sujet.rang["A"]
    crenage = np.zeros((sujet.nombre, sujet.nombre))
    crenage[a, a] = -15  # deux A : 20 entre leurs pieds sans crénage, il en reste 5
    assert sujet.blanc(a, a) == pytest.approx(20)

    corrige, desserrees = kern_lab.desserre_ce_qui_est_trop_pres(crenage, sujet.encre, 1.0, 40.0)

    assert desserrees == [(a, a)]
    assert corrige[a, a] == 0  # on rend le blanc de la police, on n'écarte pas


def test_une_poussiere_de_calcul_ne_fait_pas_desserrer(tmp_path):
    sujet = Sujet(ecrit(tmp_path))
    t, a = sujet.rang["T"], sujet.rang["A"]
    crenage = np.zeros((sujet.nombre, sujet.nombre))
    crenage[t, a] = -60
    blanc = sujet.blanc(t, a, -60)

    # le même blanc, passé par une division et une multiplication : il en sort plus grand d'un rien
    corrige, desserrees = kern_lab.desserre_ce_qui_est_trop_pres(crenage, sujet.encre, 1.0, blanc * (1 + 1e-12))

    assert desserrees == []
    assert corrige[t, a] == -60


# ------------------------------------------------ pile sur le blanc minimum
def test_une_paire_ne_reste_pas_pile_sur_le_blanc_minimum(modele, tmp_path):
    # Le garde-fou du studio compare sans tolérance. Une paire restée pile sur
    # sa mesure d'alerte, il la voit dessous pour un reste de calcul, et il la
    # renvoie d'un coup au double. L'outil la desserre donc d'un cran de plus.
    libre, tenue = ecrit(tmp_path, "libre.ttf"), ecrit(tmp_path, "tenue.ttf")
    kern_lab.crene(libre, modele, garde_fous=False)
    sujet = Sujet(libre)
    # parmi les paires bien serrées, la plus proche ; et le blanc qu'elle retrouve un cran plus loin
    i, j, valeur = min((paire for paire in sujet.rapprochees() if paire[2] <= -30), key=lambda paire: sujet.blanc(*paire))
    pile = sujet.blanc(i, j, valeur + PAS)
    assert sujet.blanc(i, j, valeur) < pile < sujet.blanc(i, j, valeur + 2 * PAS)

    kern_lab.crene(tenue, modele, garde_fous=False, blanc_mini=pile)

    assert Sujet(tenue).crenage[i, j] == valeur + 2 * PAS, sujet.nom(i, j)


# ------------------------------------------------ le blanc minimum d'une police
def test_par_defaut_le_blanc_minimum_est_un_cinquieme_du_blanc_entre_deux_n():
    assert kern_lab.blanc_mini_par_defaut(90.0, 1.0) == pytest.approx(18)
    assert kern_lab.blanc_mini_par_defaut(60.0, 1.0) == pytest.approx(12)
    assert kern_lab.blanc_mini_par_defaut(2 * 90.0, 2.0) == pytest.approx(2 * 18)  # la même police sur 2000 unités


def test_par_defaut_le_blanc_minimum_ne_depasse_pas_vingt_milliemes():
    assert kern_lab.blanc_mini_par_defaut(300.0, 1.0) == pytest.approx(20)


def test_par_defaut_le_blanc_minimum_d_un_gras_ne_descend_pas_sous_dix_milliemes():
    # le garde-fou du studio, lui, descend à 6 : l'outil est plus prudent que lui dans les graisses fortes
    assert kern_lab.blanc_mini_par_defaut(40.0, 1.0) == pytest.approx(10)
    assert kern_lab.blanc_mini_par_defaut(20.0, 1.0) == pytest.approx(10)
    assert kern_lab.blanc_mini_par_defaut(2 * 20.0, 2.0) == pytest.approx(2 * 10)


def test_le_compte_rendu_d_une_police_grasse_annonce_dix_milliemes_sans_qu_on_le_demande(modele, tmp_path):
    chemin = ecrit(tmp_path, sortie=50)  # le n porte un long trait de sortie : 40 entre deux n, dont le cinquième fait 8

    compte_rendu = kern_lab.crene(chemin, modele, garde_fous=False)

    assert compte_rendu["blanc_mini"] == (pytest.approx(10.0), "un cinquième du blanc entre deux n, de 10 à 20 millièmes")


def test_l_encre_dit_quelle_paire_rapprochee_est_la_plus_proche(tmp_path):
    sujet = Sujet(ecrit(tmp_path))
    t, a, h = (sujet.rang[nom] for nom in "TAH")
    crenage = np.zeros((sujet.nombre, sujet.nombre))
    crenage[t, a] = -100  # il reste 90
    crenage[a, t] = -120  # il reste 70
    crenage[h, h] = -30   # il reste 130

    blanc, paire = sujet.encre.le_plus_petit_blanc(crenage, np.argwhere(crenage < 0))

    assert paire == (a, t)
    assert blanc == pytest.approx(70)
    assert sujet.encre.le_plus_petit_blanc(crenage, []) == (None, None)


def test_le_blanc_minimum_demande_est_tenu_dans_le_fichier(modele, tmp_path):
    sans = ecrit(tmp_path, "sans.ttf")
    avec = ecrit(tmp_path, "avec.ttf")
    kern_lab.crene(sans, modele, garde_fous=False)
    assert sous_le_blanc(Sujet(sans), 130), "sans blanc minimum, rien ne passe sous 130 : l'essai ne prouverait rien"

    compte_rendu = kern_lab.crene(avec, modele, garde_fous=False, blanc_mini=130)

    assert sous_le_blanc(Sujet(avec), 130) == {}
    assert compte_rendu["blanc_mini"] == (130.0, "demandé")
    assert compte_rendu["desserrees"] > 0


def test_le_blanc_minimum_demande_est_tenu_juste_ce_qu_il_faut(modele, tmp_path):
    sans = ecrit(tmp_path, "sans.ttf")
    avec = ecrit(tmp_path, "avec.ttf")
    kern_lab.crene(sans, modele, garde_fous=False)
    kern_lab.crene(avec, modele, garde_fous=False, blanc_mini=130)

    libre, tenu = Sujet(sans), Sujet(avec)
    desserrees = np.argwhere(tenu.crenage != libre.crenage)
    assert len(desserrees)
    for i, j in desserrees:
        besoin = min(130, tenu.blanc(i, j))
        assert libre.crenage[i, j] < tenu.crenage[i, j] <= 0
        # un cran plus serré (ou, revenue à zéro, au premier cran hors de la zone morte), elle ne tenait pas le blanc,
        # ou elle tombait pile dessus : l'outil n'y laisse aucune paire (voir « pile sur le blanc minimum », plus haut)
        plus_serre = tenu.crenage[i, j] - PAS if tenu.crenage[i, j] < 0 else -15
        assert plus_serre >= libre.crenage[i, j]
        assert tenu.blanc(i, j, plus_serre) <= besoin, tenu.nom(i, j)


def test_le_compte_rendu_dit_ou_les_encres_sont_le_plus_pres(modele, tmp_path):
    chemin = ecrit(tmp_path)

    compte_rendu = kern_lab.crene(chemin, modele, garde_fous=False, blanc_mini=130)

    sujet = Sujet(chemin)
    blancs = {(i, j): sujet.blanc(i, j, valeur) for i, j, valeur in sujet.rapprochees()}
    i, j = min(blancs, key=blancs.get)
    assert compte_rendu["au_plus_pres"] == (pytest.approx(blancs[(i, j)]), sujet.textes[i], sujet.textes[j])
    assert 130 <= blancs[(i, j)] < 130 + PAS  # le blanc demandé est tenu, et de près


# Un souligné qui passe sous le pied du A : 60 de blanc entre eux, avec ou sans
# crénage. Sous un blanc minimum de 80, l'outil laisse la paire : desserrer ne
# lui rendrait rien. Le compte rendu la met à part, pour que « au plus près »
# dise ce que le crénage a fait.
def test_au_plus_pres_ne_compte_pas_ce_que_la_police_tient_deja_sous_le_blanc(tmp_path):
    sujet = Sujet(ecrit(tmp_path, souligne=True))
    t, a, h, souligne = (sujet.rang[nom] for nom in ("T", "A", "H", "underscore"))
    crenage = np.zeros((sujet.nombre, sujet.nombre))
    crenage[t, a] = -100  # il reste 90
    crenage[h, h] = -30   # il reste 130
    crenage[a, souligne] = -30
    assert sujet.blanc(a, souligne) == sujet.blanc(a, souligne, -30) == pytest.approx(60)

    le_plus_pres, deja = kern_lab.au_plus_pres(crenage, sujet.encre, 80.0)

    assert le_plus_pres == (pytest.approx(90), (t, a))
    assert deja == (1, pytest.approx(60), (a, souligne))


def test_au_plus_pres_compte_une_paire_que_le_crenage_fait_passer_sous_le_blanc(tmp_path):
    sujet = Sujet(ecrit(tmp_path, souligne=True))
    t, a, souligne = (sujet.rang[nom] for nom in ("T", "A", "underscore"))
    crenage = np.zeros((sujet.nombre, sujet.nombre))
    crenage[t, a] = -100         # il reste 90
    crenage[t, souligne] = -100  # 143 sans crénage entre le fût du T et le souligné : il en reste 67
    assert sujet.blanc(t, souligne, -100) == pytest.approx(67.1, abs=0.1) and sujet.blanc(t, souligne) > 140

    le_plus_pres, deja = kern_lab.au_plus_pres(crenage, sujet.encre, 80.0)

    assert le_plus_pres == (pytest.approx(67.1, abs=0.1), (t, souligne))
    assert deja == (0, None, None)


def test_au_plus_pres_ne_dit_rien_d_un_crenage_qui_ne_rapproche_rien(tmp_path):
    sujet = Sujet(ecrit(tmp_path))
    crenage = np.zeros((sujet.nombre, sujet.nombre))
    crenage[sujet.rang["T"], sujet.rang["A"]] = 40

    assert kern_lab.au_plus_pres(crenage, sujet.encre, 80.0) == ((None, None), (0, None, None))


def test_le_compte_rendu_met_a_part_les_paires_deja_sous_le_blanc_sans_crenage(modele, tmp_path):
    chemin = ecrit(tmp_path, souligne=True)

    compte_rendu = kern_lab.crene(chemin, modele, garde_fous=False, vigueur=100, blanc_mini=80)

    sujet = Sujet(chemin)
    blancs = {(i, j): sujet.blanc(i, j, valeur) for i, j, valeur in sujet.rapprochees()}
    deja = {paire: blanc for paire, blanc in blancs.items() if sujet.blanc(*paire) < 80 and blanc >= sujet.blanc(*paire) - 0.5}
    autres = {paire: blanc for paire, blanc in blancs.items() if paire not in deja}
    assert deja and autres, "l'œil n'a rapproché aucune paire autour du souligné : l'essai ne prouverait rien"

    nombre, blanc, premier, second = compte_rendu["deja_sous_le_blanc"]
    assert nombre == len(deja)
    assert blanc == pytest.approx(min(deja.values())) == pytest.approx(60)
    assert (premier, second) in {(sujet.textes[i], sujet.textes[j]) for (i, j), b in deja.items() if b == pytest.approx(blanc)}

    blanc, premier, second = compte_rendu["au_plus_pres"]
    assert blanc == pytest.approx(min(autres.values()))
    assert (premier, second) in {(sujet.textes[i], sujet.textes[j]) for (i, j), b in autres.items() if b == pytest.approx(blanc)}
    assert blanc >= 80  # ce que le crénage rapproche tient le blanc demandé


def test_une_seule_paire_deja_sous_le_blanc_s_affiche_au_singulier(modele, tmp_path, capsys):
    compte_rendu = kern_lab.crene(ecrit(tmp_path, souligne=True), modele, garde_fous=False, vigueur=100, blanc_mini=80)
    compte_rendu["deja_sous_le_blanc"] = (1, 11.0, "Ą", "]")

    kern_lab.affiche(compte_rendu)

    assert (
        "  déjà sous ce blanc sans crénage : 1 paire rapprochée (11 millièmes entre « Ą » et « ] ») ; "
        "le crénage ne change pas son blanc\n"
    ) in capsys.readouterr().out


def test_un_seul_ancien_ecart_tenu_s_affiche_au_singulier(modele, tmp_path, capsys):
    compte_rendu = kern_lab.crene(ecrit(tmp_path), modele, garde_fous=False)
    compte_rendu["ecarts_tenus"] = 1

    kern_lab.affiche(compte_rendu)

    assert (
        "  écarts de l'ancien crénage tenus : 1 paire "
        "(desserrée juste ce qu'il faut : sans ça, ses encres se rapprochaient trop)\n"
    ) in capsys.readouterr().out


def test_sans_paire_deja_sous_le_blanc_le_compte_rendu_n_en_parle_pas(modele, tmp_path):
    compte_rendu = kern_lab.crene(ecrit(tmp_path), modele, garde_fous=False, blanc_mini=80)

    assert "deja_sous_le_blanc" not in compte_rendu
    assert compte_rendu["au_plus_pres"][0] >= 80


def test_sans_rien_demander_le_compte_rendu_donne_le_blanc_minimum_du_studio(modele, tmp_path):
    compte_rendu = kern_lab.crene(ecrit(tmp_path), modele, garde_fous=False)

    blanc, d_ou = compte_rendu["blanc_mini"]
    assert blanc == pytest.approx(18)  # entre deux n de la police d'essai : 90
    assert "un cinquième du blanc entre deux n" in d_ou


# ------------------------------------------------ comme avant : jamais plus près que l'ancien crénage
# Un ancien crénage qui serre là où il y a de la place (60 entre le A et le V,
# il reste 154 de blanc) et se retient ailleurs (20 entre le T et le A, il
# reste 170). Ses habitudes et son plafond ne le disent pas : à −60, permis
# entre deux capitales, le T et le A ne garderaient que 130.
ANCIEN = "pos A V -60; pos V A -60; pos T A -20; pos A T -20;"


def test_comme_avant_ne_passe_pas_sous_le_plus_petit_blanc_de_l_ancien_crenage(modele, tmp_path):
    chemin = ecrit(tmp_path, crenage=ANCIEN)
    avant = Sujet(chemin)
    le_plus_petit = min(avant.blanc(i, j, valeur) for i, j, valeur in avant.rapprochees())
    assert le_plus_petit == pytest.approx(153.8, abs=0.1)  # entre le A et le V

    compte_rendu = kern_lab.crene(chemin, modele, comme_avant=True, garde_fous=False)

    assert sous_le_blanc(Sujet(chemin), le_plus_petit) == {}
    assert compte_rendu["blanc_mini"] == (pytest.approx(le_plus_petit), "le plus petit que laissait l'ancien crénage")
    assert compte_rendu["desserrees"] > 0, "rien n'a été desserré : l'œil ne passait pas sous ce blanc, l'essai ne prouve rien"


def test_un_ancien_crenage_qui_collait_deux_encres_ne_fait_pas_tomber_le_blanc_minimum(modele, tmp_path):
    # deux A rapprochés de 15 : il reste 5 entre leurs pieds, moins que la mesure d'alerte (18)
    chemin = ecrit(tmp_path, crenage=ANCIEN + " pos A A -15;")

    compte_rendu = kern_lab.crene(chemin, modele, comme_avant=True, garde_fous=False)

    blanc, d_ou = compte_rendu["blanc_mini"]
    assert blanc == pytest.approx(18)
    assert "un cinquième du blanc entre deux n" in d_ou


def test_le_blanc_demande_passe_avant_celui_de_l_ancien_crenage(modele, tmp_path):
    chemin = ecrit(tmp_path, crenage=ANCIEN)

    compte_rendu = kern_lab.crene(chemin, modele, comme_avant=True, garde_fous=False, blanc_mini=100)

    assert compte_rendu["blanc_mini"] == (100.0, "demandé")


def test_sans_comme_avant_l_ancien_crenage_ne_donne_pas_le_blanc_minimum(modele, tmp_path):
    compte_rendu = kern_lab.crene(ecrit(tmp_path, crenage=ANCIEN), modele, garde_fous=False)

    assert compte_rendu["blanc_mini"][0] == pytest.approx(18)


def test_la_lecon_d_une_police_porte_son_plus_petit_blanc(tmp_path):
    lecon = kern_lab.lecon_d_une_police(ecrit(tmp_path, crenage=ANCIEN))

    # en millièmes de cadratin, avec le blanc entre deux n pour le rapporter à une autre graisse
    assert lecon["blanc_mini"] == pytest.approx(153.8, abs=0.1)
    assert lecon["blanc_des_n"] == pytest.approx(90)


def test_le_blanc_d_une_autre_police_se_reprend_tel_quel():
    lecon = dict(police="reference.ttf", blanc_mini=30.0, blanc_des_n=90.0)

    # une police de 2048 unités au cadratin, qui a le même blanc entre deux n : 90 millièmes
    assert kern_lab.blanc_mini_d_apres(lecon, 90 * 2.048, 2.048) == (
        pytest.approx(30 * 2.048), "le plus petit que laisse reference.ttf"
    )


def test_le_blanc_d_une_autre_police_se_rapporte_au_blanc_entre_deux_n_d_une_police_plus_serree():
    lecon = dict(police="reference.ttf", blanc_mini=30.0, blanc_des_n=90.0)

    # une graisse plus forte : 60 entre deux n, au lieu de 90. Les deux tiers de 30.
    assert kern_lab.blanc_mini_d_apres(lecon, 60.0, 1.0) == (
        pytest.approx(20.0), "le plus petit que laisse reference.ttf, rapporté au blanc entre deux n"
    )


def test_le_blanc_d_une_autre_police_ne_grandit_pas_dans_une_police_plus_large():
    lecon = dict(police="reference.ttf", blanc_mini=30.0, blanc_des_n=90.0)

    # une graisse plus légère : 180 entre deux n. On ne demande pas 60 pour autant.
    assert kern_lab.blanc_mini_d_apres(lecon, 180.0, 1.0) == (pytest.approx(30.0), "le plus petit que laisse reference.ttf")


def test_une_lecon_sans_rapprochement_ne_donne_pas_de_blanc_minimum():
    lecon = dict(police="reference.ttf", blanc_mini=None, blanc_des_n=90.0)

    assert kern_lab.blanc_mini_d_apres(lecon, 90.0, 1.0) == (None, None)


def test_une_lecon_d_avant_qui_ne_porte_pas_de_blanc_ne_donne_pas_de_blanc_minimum():
    assert kern_lab.blanc_mini_d_apres(dict(police="reference.ttf"), 90.0, 1.0) == (None, None)


def test_comme_une_police_plus_large_le_blanc_minimum_suit_le_blanc_entre_deux_n(modele, tmp_path):
    lecon = kern_lab.lecon_d_une_police(ecrit(tmp_path, "reference.ttf", crenage=ANCIEN))
    # la même leçon, venue d'une police plus large : 200 de blanc au plus près, pour 100 entre deux n
    lecon = dict(lecon, blanc_mini=200.0, blanc_des_n=100.0)
    autre = ecrit(tmp_path, "autre.ttf")  # 90 entre deux n : les neuf dixièmes de 200

    compte_rendu = kern_lab.crene(autre, modele, comme=lecon, garde_fous=False)

    assert compte_rendu["blanc_mini"] == (
        pytest.approx(180.0), "le plus petit que laisse reference.ttf, rapporté au blanc entre deux n"
    )
    assert sous_le_blanc(Sujet(autre), 180.0) == {}
    assert compte_rendu["desserrees"] > 0, "rien n'a été desserré : l'essai ne prouve rien"


def test_comme_une_autre_police_ne_passe_pas_sous_son_plus_petit_blanc(modele, tmp_path):
    lecon = kern_lab.lecon_d_une_police(ecrit(tmp_path, "reference.ttf", crenage=ANCIEN))
    autre = ecrit(tmp_path, "autre.ttf")  # le même dessin, sans crénage

    compte_rendu = kern_lab.crene(autre, modele, comme=lecon, garde_fous=False)

    assert sous_le_blanc(Sujet(autre), lecon["blanc_mini"]) == {}
    assert compte_rendu["blanc_mini"] == (pytest.approx(lecon["blanc_mini"]), "le plus petit que laisse reference.ttf")
    assert compte_rendu["desserrees"] > 0, "rien n'a été desserré : l'œil ne passait pas sous ce blanc, l'essai ne prouve rien"


def test_le_blanc_releve_sur_un_crenage_se_tient_a_la_poussiere_pres(modele, tmp_path):
    # Le blanc minimum vient ici d'un crénage qu'on imite : la paire qui le
    # tenait peut le tenir encore. Une paire qui retombe pile dessus y reste.
    lecon = kern_lab.lecon_d_une_police(ecrit(tmp_path, "reference.ttf", crenage=ANCIEN))
    libre, tenue = ecrit(tmp_path, "libre.ttf"), ecrit(tmp_path, "tenue.ttf")
    kern_lab.crene(libre, modele, comme=dict(lecon, blanc_mini=None), garde_fous=False)
    sujet = Sujet(libre)
    i, j, valeur = min((paire for paire in sujet.rapprochees() if paire[2] <= -30), key=lambda paire: sujet.blanc(*paire))
    pile = sujet.blanc(i, j, valeur + PAS)
    assert sujet.blanc(i, j, valeur) < pile

    compte_rendu = kern_lab.crene(tenue, modele, comme=dict(lecon, blanc_mini=pile), garde_fous=False)

    assert compte_rendu["blanc_mini"] == (pytest.approx(pile), "le plus petit que laisse reference.ttf")
    assert Sujet(tenue).crenage[i, j] == valeur + PAS, sujet.nom(i, j)


# ------------------------------------------------ ce que l'ancien crénage tenait écarté
def serree(dossier):
    """Une police aux capitales resserrées, dont les fûts portent des rivets :
    entre deux H, les rivets ne laissent que 10 de blanc."""
    sujet = Sujet(ecrit(dossier, rivets=True, pas=-15))
    h = sujet.rang["H"]
    assert sujet.blanc(h, h) == pytest.approx(10)
    return sujet, h


def test_un_ancien_ecart_est_tenu_juste_ce_qu_il_faut(tmp_path):
    sujet, h = serree(tmp_path)
    avant = np.zeros((sujet.nombre, sujet.nombre))
    avant[h, h] = 50  # la police tenait ses H à 60 l'un de l'autre
    crenage = np.zeros((sujet.nombre, sujet.nombre))  # le nouveau crénage n'en dit rien : il reste 10

    corrige, tenus = kern_lab.tient_les_ecarts(crenage, avant, sujet.vue, sujet.encre, 1.0, 18.0)

    assert tenus == [(h, h)]
    assert corrige[h, h] == 10  # 20 de blanc ; un cran de moins, 15 : sous le blanc minimum. Et non les 50 d'avant.
    assert not crenage.any()  # la matrice donnée n'est pas modifiée


def test_un_ancien_ecart_n_est_jamais_depasse(tmp_path):
    sujet, h = serree(tmp_path)
    avant = np.zeros((sujet.nombre, sujet.nombre))
    avant[h, h] = 7  # la police ne les tenait qu'à 17 : on ne fait pas mieux qu'elle
    crenage = np.zeros((sujet.nombre, sujet.nombre))

    corrige, tenus = kern_lab.tient_les_ecarts(crenage, avant, sujet.vue, sujet.encre, 1.0, 18.0)

    assert tenus == [(h, h)]
    assert corrige[h, h] == 7


def test_un_ancien_ecart_tient_le_blanc_minimum_qu_on_lui_donne(tmp_path):
    sujet, h = serree(tmp_path)
    avant = np.zeros((sujet.nombre, sujet.nombre))
    avant[h, h] = 50
    crenage = np.zeros((sujet.nombre, sujet.nombre))

    corrige, _ = kern_lab.tient_les_ecarts(crenage, avant, sujet.vue, sujet.encre, 1.0, 40.0)

    assert corrige[h, h] == 30  # 40 de blanc


def test_un_ancien_ecart_que_le_nouveau_crenage_resserre_sans_gener_reste_au_nouveau(tmp_path):
    sujet = Sujet(ecrit(tmp_path))
    h = sujet.rang["H"]
    avant = np.zeros((sujet.nombre, sujet.nombre))
    avant[h, h] = 30  # 190 de blanc
    crenage = np.zeros((sujet.nombre, sujet.nombre))  # 160 de blanc : bien assez

    corrige, tenus = kern_lab.tient_les_ecarts(crenage, avant, sujet.vue, sujet.encre, 1.0, 18.0)

    assert tenus == []
    assert not corrige.any()


# Un seul blanc minimum. La règle des anciens écarts avait le sien, un cinquième
# du fût à fût : 18 dans la police d'essai. Une paire que l'ancien crénage
# écartait, resserrée entre les deux, était desserrée jusqu'à une valeur
# négative ou nulle. Au second passage, plus rien ne disait qu'elle avait été
# écartée : elle revenait à la valeur jugée, et deux passages de l'outil ne
# donnaient pas le même crénage.
def test_un_ancien_ecart_ne_se_tient_qu_au_blanc_minimum(tmp_path):
    sujet = Sujet(ecrit(tmp_path))
    t, a = sujet.rang["T"], sujet.rang["A"]
    assert 0.2 * sujet.vue["d"] == pytest.approx(18)
    avant = np.zeros((sujet.nombre, sujet.nombre))
    avant[t, a] = 40
    crenage = np.zeros((sujet.nombre, sujet.nombre))
    crenage[t, a] = -175  # il reste 15 : plus que le blanc minimum, 12

    corrige, tenus = kern_lab.tient_les_ecarts(crenage, avant, sujet.vue, sujet.encre, 1.0, 12.0)

    assert tenus == []
    assert corrige[t, a] == -175


def test_une_paire_que_l_ancien_crenage_ecartait_ressort_pareille_au_second_passage(tmp_path):
    sujet = Sujet(ecrit(tmp_path))
    t, a = sujet.rang["T"], sujet.rang["A"]
    avant = np.zeros((sujet.nombre, sujet.nombre))
    avant[t, a] = 40
    juge = np.zeros((sujet.nombre, sujet.nombre))
    juge[t, a] = -175  # le jugement de l'œil, le même aux deux passages : il reste 15

    premier, _ = kern_lab.tient_les_ecarts(juge, avant, sujet.vue, sujet.encre, 1.0, 12.0)
    second, _ = kern_lab.tient_les_ecarts(juge, premier, sujet.vue, sujet.encre, 1.0, 12.0)  # l'ancien crénage, c'est le premier passage

    assert np.array_equal(second, premier)


def test_un_ecart_tenu_ressort_pareil_au_second_passage(tmp_path):
    sujet, h = serree(tmp_path)
    avant = np.zeros((sujet.nombre, sujet.nombre))
    avant[h, h] = 50
    juge = np.zeros((sujet.nombre, sujet.nombre))

    premier, tenus = kern_lab.tient_les_ecarts(juge, avant, sujet.vue, sujet.encre, 1.0, 18.0)
    second, _ = kern_lab.tient_les_ecarts(juge, premier, sujet.vue, sujet.encre, 1.0, 18.0)

    assert tenus == [(h, h)] and premier[h, h] == 10
    assert np.array_equal(second, premier)


# Cette règle ne fait qu'écarter. Quand la paire, sans aucun crénage, a déjà le
# blanc que donnait l'ancien écart, il n'y a rien à tenir : ce qui reste est un
# rapprochement, et le blanc minimum a déjà tranché. Sans ça, la règle
# desserrait le rapprochement pour un demi-millième de blanc, jusqu'à zéro, et
# le passage suivant, qui ne voyait plus d'ancien écart, le remettait.
def test_un_ancien_ecart_ne_se_tient_que_par_un_ecart(tmp_path):
    sujet = Sujet(ecrit(tmp_path, souligne="marche"))
    a, souligne = sujet.rang["A"], sujet.rang["underscore"]
    assert sujet.blanc(a, souligne) == pytest.approx(61)  # sans crénage : sous le blanc minimum, 80
    assert sujet.blanc(a, souligne, 30) == pytest.approx(61)  # l'ancien écart ne donnait pas plus de blanc
    assert sujet.blanc(a, souligne, -15) == pytest.approx(60.53, abs=0.01)  # le rapprochement n'en ôte pas une demi-unité
    avant = np.zeros((sujet.nombre, sujet.nombre))
    avant[a, souligne] = 30
    crenage = np.zeros((sujet.nombre, sujet.nombre))
    crenage[a, souligne] = -15

    corrige, tenus = kern_lab.tient_les_ecarts(crenage, avant, sujet.vue, sujet.encre, 1.0, 80.0)

    assert tenus == []
    assert corrige[a, souligne] == -15


def test_un_second_passage_de_l_outil_ne_change_aucune_paire(modele, tmp_path):
    # des capitales resserrées à rivets, que l'ancien crénage tenait écartées ; un n à trait de sortie :
    # 40 entre deux n, le blanc minimum vaut 10, loin des 18 du fût à fût
    ancien = "pos H H 50; pos H I 50; pos I H 50; pos I I 50; pos N N 50; pos T A 40; pos A T 40; pos V A 30;"
    chemin = ecrit(tmp_path, rivets=True, pas=-15, sortie=50, crenage=ancien)

    kern_lab.crene(chemin, modele, garde_fous=False)
    premier = Sujet(chemin).crenage
    kern_lab.crene(chemin, modele, garde_fous=False)

    assert premier.any()
    assert np.array_equal(Sujet(chemin).crenage, premier)


def test_deux_polices_presque_pareilles_ne_ressortent_pas_a_trente_milliemes_l_une_de_l_autre(modele, tmp_path):
    # Le même ancien crénage (les H tenus écartés de 50) sur deux dessins qui ne
    # diffèrent que de deux unités d'approche : entre deux H, 16 de blanc dans
    # l'un, juste sous le seuil, et 20 dans l'autre, juste au-dessus.
    entre_deux_h = []
    for nom, pas, blanc in (("a.ttf", -12, 16), ("b.ttf", -10, 20)):
        chemin = ecrit(tmp_path, nom, crenage="pos H H 50;", rivets=True, pas=pas)
        h = Sujet(chemin).rang["H"]
        assert Sujet(chemin).blanc(h, h) == pytest.approx(blanc)
        kern_lab.crene(chemin, modele, garde_fous=False)
        entre_deux_h.append(Sujet(chemin).crenage[h, h])
    assert abs(entre_deux_h[0] - entre_deux_h[1]) <= PAS


# ------------------------------------------------ dans le dépôt, derrière les garde-fous du studio
DEPOT = os.path.normpath(os.path.join(KERN_LAB, "..", ".."))
DU_DEPOT = os.path.join(DEPOT, "shkval", "fonts", "otf", "SHKVAL-Shtil.otf")


def test_le_garde_fou_des_collisions_ne_trouve_plus_rien_a_desserrer_derriere_l_outil(modele, tmp_path):
    # Le garde-fou du studio desserre d'un coup jusqu'au double de sa mesure
    # d'alerte. L'outil tient ce blanc avant lui, juste ce qu'il faut : il ne
    # lui reste rien à retoucher, et la marche disparaît aussi dans le dépôt.
    if not os.path.exists(DU_DEPOT):
        pytest.skip("il faut les polices du dépôt : shkval")
    if not kern_lab.garde_fous_du_depot():
        pytest.skip("il faut les garde-fous du dépôt, à côté de l'outil")
    import shutil

    copie = shutil.copyfile(DU_DEPOT, str(tmp_path / "copie.otf"))

    compte_rendu = kern_lab.crene(copie, modele, vigueur=100, table_rase=True)

    assert compte_rendu["desserrees"] > 0, "l'outil n'a rien eu à desserrer : l'essai ne prouve rien"
    assert "collisions : 0 paires desserrées" in compte_rendu["garde_fous"]


# ------------------------------------------------ à la ligne de commande
def lance(*arguments):
    return subprocess.run(
        [sys.executable, os.path.join(KERN_LAB, "kern_lab.py"), *arguments], capture_output=True, text=True, timeout=600
    )


def test_blanc_mini_se_demande_a_la_ligne_de_commande(tmp_path):
    chemin = ecrit(tmp_path)

    sortie = lance("--blanc-mini", "130", "--sans-garde-fous", chemin)

    assert sortie.returncode == 0, sortie.stderr
    assert "blanc minimum : 130 millièmes de cadratin entre deux encres rapprochées (demandé)" in sortie.stdout
    assert "paires desserrées pour tenir ce blanc : " in sortie.stdout
    assert "au plus près : 13" in sortie.stdout  # entre 130 et 135 : un cran de plus, c'était trop
    assert sous_le_blanc(Sujet(chemin), 130) == {}


def test_un_blanc_mini_qui_n_est_pas_une_mesure_est_refuse(tmp_path):
    chemin = ecrit(tmp_path)
    for valeur in ("-5", "nan", "inf"):
        sortie = lance("--blanc-mini", valeur, "--essai", chemin)
        assert sortie.returncode == 2, valeur
        assert "--blanc-mini attend un nombre de millièmes de cadratin, zéro ou plus" in sortie.stderr


def test_l_aide_annonce_le_blanc_minimum_que_l_outil_tient_sans_reglage():
    sortie = lance("--help")

    assert sortie.returncode == 0, sortie.stderr
    aide = " ".join(sortie.stdout.split())  # l'aide est repliée selon la largeur du terminal
    assert "un cinquième du blanc entre deux n, de 10 à 20" in aide


def test_le_compte_rendu_affiche_les_paires_deja_sous_le_blanc(tmp_path):
    chemin = ecrit(tmp_path, souligne=True)

    sortie = lance("--blanc-mini", "80", "--vigueur", "100", "--sans-garde-fous", chemin)

    assert sortie.returncode == 0, sortie.stderr
    lignes = [ligne.strip() for ligne in sortie.stdout.splitlines()]
    au_plus_pres = [ligne for ligne in lignes if ligne.startswith("au plus près : ")]
    deja = [ligne for ligne in lignes if ligne.startswith("déjà sous ce blanc sans crénage : ")]
    assert len(au_plus_pres) == 1 and len(deja) == 1, sortie.stdout
    assert int(au_plus_pres[0].split()[4]) >= 80, au_plus_pres[0]
    assert re.fullmatch(
        r"déjà sous ce blanc sans crénage : 3 paires rapprochées \(au plus près, 60 millièmes entre « . » et « . »\) ; "
        r"le crénage ne change pas leur blanc",
        deja[0],
    ), deja[0]
    assert lignes.index(deja[0]) == lignes.index(au_plus_pres[0]) + 1
