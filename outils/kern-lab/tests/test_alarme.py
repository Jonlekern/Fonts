"""L'outil dit quand un dessin sort de ce que l'œil a appris.

    python3 -m pytest outils/kern-lab/tests -q

L'œil juge d'après ce qu'il a vu chez les maîtres. Devant une police dont le
contraste, la pente ou le rythme sortent de ce qu'il a vu, il répond quand
même : le compte rendu doit alors le dire, mesure par mesure, avec les bornes
des maîtres.

Les sujets sont les petites polices de polices_d_essai.py.
"""
import json
import os
import sys
from types import SimpleNamespace

import numpy as np
import pytest

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..")))
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..", "entrainement")))
sys.dont_write_bytecode = True
import entraine  # noqa: E402
import kern_lab  # noqa: E402
import modele as le_modele  # noqa: E402
import oeil  # noqa: E402
from polices_d_essai import APPROCHE_DES_FUTS, APPROCHE_DU_N, HAUTEUR_D_X, HAUTEUR_DES_CAPITALES, police_d_essai  # noqa: E402

LARGE = (-1e9, 1e9)


def modele_qui_connait(dossier, **bornes):
    """Un modèle sans forêts, qui ne sait que les bornes qu'on lui donne."""
    infos = {} if bornes.pop("rien_du_tout", False) else {"connu": {nom.replace("_", " "): b for nom, b in bornes.items()}}
    chemin = str(dossier / "modele.npz")
    vides = np.zeros(21, np.float32)
    np.savez(chemin, centiles_part=vides, centiles_ampleur=vides, centiles_profondeur=vides, infos=json.dumps(infos))
    return le_modele.Modele(chemin)


def test_les_neuf_mesures_d_une_police():
    mesures = le_modele.mesures_d_une_police(oeil.regarde(police_d_essai()))

    assert list(mesures) == list(le_modele.MESURES_D_UNE_POLICE)
    assert len(mesures) == 9
    assert mesures["hauteur des capitales"] == pytest.approx(HAUTEUR_DES_CAPITALES / HAUTEUR_D_X)
    assert mesures["blanc entre deux n"] == pytest.approx(sum(APPROCHE_DU_N) / HAUTEUR_D_X)
    assert mesures["pente"] == pytest.approx(0)
    # ce que deux capitales droites laissent entre elles, de plus que deux n
    assert mesures["blanc entre deux capitales"] == pytest.approx((2 * APPROCHE_DES_FUTS - sum(APPROCHE_DU_N)) / HAUTEUR_D_X)


def test_la_pente_se_compte_en_degres():
    vue = dict(oeil.regarde(police_d_essai()), pente=1.0)  # une tangente de 1 : 45°
    vue["police"] = vue["police"].copy()
    vue["police"][7] = 1.0

    assert le_modele.mesures_d_une_police(vue)["pente"] == pytest.approx(45)


def test_ecarter_les_capitales_se_lit_dans_leur_mesure():
    telle_quelle = le_modele.mesures_d_une_police(oeil.regarde(police_d_essai()))
    ecartee = le_modele.mesures_d_une_police(oeil.regarde(police_d_essai(pas=90)))

    assert ecartee["blanc entre deux capitales"] - telle_quelle["blanc entre deux capitales"] == pytest.approx(2 * 90 / HAUTEUR_D_X)
    for nom in le_modele.MESURES_D_UNE_POLICE[:-1]:
        assert ecartee[nom] == pytest.approx(telle_quelle[nom]), nom


def test_ce_que_l_oeil_connait_va_du_plus_petit_au_plus_grand_des_polices_apprises():
    vue = oeil.regarde(police_d_essai())
    vues = []
    for contraste in np.linspace(0, 1, 101):
        une = dict(vue, police=vue["police"].copy())
        une["police"][5] = contraste
        vues.append(une)

    connu = le_modele.ce_que_connait(vues)

    assert list(connu) == list(le_modele.MESURES_D_UNE_POLICE)
    assert connu["contraste"] == pytest.approx((0.0, 1.0))
    assert connu["hauteur des capitales"] == pytest.approx((1.4, 1.4))


def test_le_modele_qu_on_entraine_garde_les_bornes_des_polices_apprises(tmp_path):
    vue = oeil.regarde(police_d_essai())
    vues = []
    for contraste in list(np.linspace(0, 1, 101)) + [5.0]:  # la dernière police n'est pas apprise
        une = dict(vue, police=vue["police"].copy())
        une["police"][5] = contraste
        vues.append(une)
    jeu = SimpleNamespace(
        part=np.full(102, 0.2),
        ampleur=np.full(102, 0.05),
        profondeur=np.full(102, 0.3),
        fiches=[dict(fam=f"famille {k}") for k in range(102)],
    )
    sortie = str(tmp_path / "modele.npz")

    entraine.ecrit_le_modele({}, jeu, np.arange(101), 0, sortie, vues)

    assert le_modele.Modele(sortie).connu["contraste"] == pytest.approx((0.0, 1.0))


def test_un_dessin_que_l_oeil_connait_ne_signale_rien(tmp_path):
    modele = modele_qui_connait(tmp_path, **{nom.replace(" ", "_"): LARGE for nom in le_modele.MESURES_D_UNE_POLICE})

    assert modele.hors_du_connu(oeil.regarde(police_d_essai())) == []


def test_une_mesure_hors_des_bornes_est_signalee_avec_ses_bornes(tmp_path):
    modele = modele_qui_connait(tmp_path, hauteur_des_capitales=(1.1, 1.3), blanc_entre_deux_n=LARGE)

    hors = modele.hors_du_connu(oeil.regarde(police_d_essai()))

    assert hors == [("hauteur des capitales", pytest.approx(1.4), pytest.approx(1.1), pytest.approx(1.3))]


def test_une_mesure_sur_la_borne_n_est_pas_signalee(tmp_path):
    vue = oeil.regarde(police_d_essai())
    pile = le_modele.mesures_d_une_police(vue)["hauteur des capitales"]
    modele = modele_qui_connait(tmp_path, hauteur_des_capitales=(pile, pile))

    assert modele.hors_du_connu(vue) == []


def test_un_modele_d_avant_l_alarme_ne_signale_rien(tmp_path):
    modele = modele_qui_connait(tmp_path, rien_du_tout=True)

    assert modele.hors_du_connu(oeil.regarde(police_d_essai())) == []


def test_le_modele_livre_connait_ses_bornes():
    connu = le_modele.Modele().connu

    assert list(connu) == list(le_modele.MESURES_D_UNE_POLICE)
    for nom, (bas, haut) in connu.items():
        assert bas < haut, nom


# ---------------------------------------------------------------------------
# Dans le compte rendu de l'outil
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def modele():
    return le_modele.Modele()


@pytest.fixture
def police(tmp_path):
    chemin = str(tmp_path / "Essai-Regular.ttf")
    police_d_essai().save(chemin)
    return chemin


def test_le_compte_rendu_dit_ce_qui_sort_du_connu(modele, police, monkeypatch):
    monkeypatch.setattr(modele, "connu", {"hauteur des capitales": (1.1, 1.3), "contraste": LARGE})

    compte_rendu = kern_lab.crene(police, modele, essai=True)

    assert compte_rendu["hors_du_connu"] == [("hauteur des capitales", pytest.approx(1.4), 1.1, 1.3)]


def test_le_compte_rendu_ne_dit_rien_d_un_dessin_connu(modele, police, monkeypatch):
    monkeypatch.setattr(modele, "connu", {"hauteur des capitales": LARGE})

    compte_rendu = kern_lab.crene(police, modele, essai=True)

    assert compte_rendu["hors_du_connu"] == []


def test_l_alarme_s_affiche_avec_les_bornes_des_maitres(modele, police, monkeypatch, capsys):
    monkeypatch.setattr(modele, "connu", {"hauteur des capitales": (1.1, 1.3), "pente": (-2.0, -1.0)})

    kern_lab.affiche(kern_lab.crene(police, modele, essai=True))

    affiche = capsys.readouterr().out
    assert "hors de ce que l'œil a appris" in affiche
    assert "hauteur des capitales 1.40 (chez les maîtres : de 1.10 à 1.30)" in affiche
    assert "pente 0.0° (chez les maîtres : de -2.0° à -1.0°)" in affiche


def test_une_mesure_tout_juste_hors_des_bornes_s_affiche_assez_finement_pour_s_en_distinguer(modele, police, monkeypatch, capsys):
    monkeypatch.setattr(modele, "connu", {"hauteur des capitales": (1.1, 1.398)})

    kern_lab.affiche(kern_lab.crene(police, modele, essai=True))

    assert "hauteur des capitales 1.400 (chez les maîtres : de 1.100 à 1.398)" in capsys.readouterr().out


def test_sans_alarme_le_compte_rendu_n_en_parle_pas(modele, police, monkeypatch, capsys):
    monkeypatch.setattr(modele, "connu", {})

    kern_lab.affiche(kern_lab.crene(police, modele, essai=True))

    assert "hors de ce que l'œil" not in capsys.readouterr().out
