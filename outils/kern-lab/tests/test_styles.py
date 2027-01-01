"""Les styles de Kern Lab (--style, --plafond, --comme), vérifiés sur le programme lui-même.

    python3 -m pytest outils/kern-lab/tests -q

Le sujet est une petite police du dépôt, copiée dans un dossier temporaire :
elle ne sert qu'à faire tourner l'outil. Rien n'est appris de son crénage, et
les crénages de référence dont les essais ont besoin sont fabriqués par Kern
Lab lui-même. Dans un dépôt pris sans ses polices (le seul dossier outils/),
les essais qui ont besoin du sujet sont sautés.
"""
import json
import os
import shutil
import sys

import numpy as np
import pytest
from fontTools.ttLib import TTFont

ICI = os.path.dirname(os.path.abspath(__file__))
KERN_LAB = os.path.normpath(os.path.join(ICI, ".."))
sys.path.insert(0, KERN_LAB)
sys.dont_write_bytecode = True
import kern_lab  # noqa: E402
import nouveau_style  # noqa: E402
import styles  # noqa: E402
from modele import Modele  # noqa: E402

FAMILLE = os.path.normpath(os.path.join(KERN_LAB, "..", "..", "shkval", "fonts", "otf"))


def police_du_depot(graisse="Shtil"):
    """Le fichier du sujet (ou d'une autre graisse de sa famille). Sans lui, l'essai est sauté."""
    chemin = os.path.join(FAMILLE, f"SHKVAL-{graisse}.otf")
    if not os.path.exists(chemin):
        pytest.skip("il faut les polices du dépôt : shkval/fonts/otf")
    return chemin


HABITUDES = dict(part=0.30, ampleur=0.040, profondeur=0.26)


@pytest.fixture(scope="session")
def modele():
    return Modele()


@pytest.fixture
def dossier(tmp_path, monkeypatch):
    """Un dossier de styles vide, à la place de celui de l'outil."""
    monkeypatch.setattr(styles, "DOSSIER", str(tmp_path))
    return str(tmp_path)


@pytest.fixture
def copie(tmp_path):
    return shutil.copyfile(police_du_depot(), str(tmp_path / "sujet.otf"))


def pose(dossier, nom, **champs):
    """Écrit le fichier d'un style, tel qu'on l'écrirait à la main."""
    contenu = dict(en_bref="pour l'essai", **HABITUDES)
    contenu.update(champs)
    chemin = os.path.join(dossier, nom + ".json")
    with open(chemin, "w", encoding="utf-8") as fichier:
        json.dump(contenu, fichier)
    return chemin


# ------------------------------------------------ un style : trois habitudes qui portent un nom
def test_un_style_se_lit_par_son_nom(dossier):
    pose(dossier, "essai")
    style = styles.lis("essai")
    assert (style.nom, style.en_bref) == ("essai", "pour l'essai")
    assert (style.part, style.ampleur, style.profondeur) == (0.30, 0.040, 0.26)
    assert style.plafond is None


def test_un_style_se_lit_aussi_par_son_fichier(tmp_path):
    chemin = pose(str(tmp_path), "ailleurs")
    assert styles.lis(chemin).nom == "ailleurs"


def test_le_plafond_d_un_style_est_toujours_un_rapprochement(dossier):
    pose(dossier, "a", plafond=110)
    pose(dossier, "b", plafond=-110)
    assert styles.lis("a").plafond == styles.lis("b").plafond == -110


def test_un_style_inconnu_dit_lesquels_existent(dossier):
    pose(dossier, "sobre")
    pose(dossier, "franc")
    with pytest.raises(ValueError) as refus:
        styles.lis("grunge")
    assert "grunge" in str(refus.value) and "franc, sobre" in str(refus.value)


@pytest.mark.parametrize(
    "champs, mot",
    [
        (dict(part=29.5), "part"),  # un pourcentage à la place d'une part
        (dict(part=0), "part"),
        (dict(ampleur=-0.05), "ampleur"),
        (dict(ampleur="beaucoup"), "ampleur"),
        (dict(ampleur=True), "ampleur"),
        (dict(profondeur=None), "profondeur"),
        (dict(profondeur=float("nan")), "profondeur"),
        (dict(plafond="bas"), "plafond"),
    ],
)
def test_un_style_mal_ecrit_est_refuse_en_disant_quoi(dossier, champs, mot):
    pose(dossier, "essai", **champs)
    with pytest.raises(ValueError) as refus:
        styles.lis("essai")
    assert mot in str(refus.value) and "essai" in str(refus.value)


def test_il_manque_une_habitude(dossier):
    chemin = pose(dossier, "essai")
    with open(chemin, "w", encoding="utf-8") as fichier:
        json.dump(dict(part=0.3, profondeur=0.3), fichier)
    with pytest.raises(ValueError) as refus:
        styles.lis("essai")
    assert "ampleur" in str(refus.value)


@pytest.mark.parametrize("contenu", ["{", "[1, 2, 3]", ""])
def test_un_fichier_qui_n_est_pas_un_style(dossier, contenu):
    with open(os.path.join(dossier, "essai.json"), "w", encoding="utf-8") as fichier:
        fichier.write(contenu)
    with pytest.raises(ValueError) as refus:
        styles.lis("essai")
    assert "essai.json" in str(refus.value)


def test_la_liste_des_styles(dossier):
    pose(dossier, "sobre")
    pose(dossier, "franc")
    with open(os.path.join(dossier, "LISEZ-MOI.txt"), "w") as fichier:
        fichier.write("pas un style")
    assert [style.nom for style in styles.connus()] == ["franc", "sobre"]


def test_ecrire_un_style_puis_le_relire(dossier):
    style = styles.Style("maison", "le mien", 0.22, 0.061, 0.39, plafond=-150, source="trois polices")
    chemin = styles.ecris(style)
    assert chemin == os.path.join(dossier, "maison.json")
    assert styles.lis("maison") == style


def test_on_n_ecrase_pas_un_style_sans_le_dire(dossier):
    pose(dossier, "maison")
    nouveau = styles.Style("maison", "", 0.22, 0.061, 0.39)
    with pytest.raises(ValueError) as refus:
        styles.ecris(nouveau)
    assert "existe déjà" in str(refus.value)
    assert styles.lis("maison").part == 0.30  # l'ancien est toujours là
    styles.ecris(nouveau, remplace=True)
    assert styles.lis("maison").part == 0.22


@pytest.mark.parametrize("nom", ["../ailleurs", "Mon Style", "", "style.json", "été"])
def test_un_nom_de_style_est_un_mot_simple(dossier, nom):
    with pytest.raises(ValueError):
        styles.ecris(styles.Style(nom, "", 0.22, 0.061, 0.39))
    assert os.listdir(dossier) == []


# ------------------------------------------------ les habitudes à imiter : réglages, style, ou les deux
def test_sans_style_les_reglages_sont_ceux_d_avant(modele):
    assert kern_lab.habitudes_a_imiter(modele)[:3] == modele.habitudes(50, 50, None)
    assert kern_lab.habitudes_a_imiter(modele, minutie=75, vigueur=90)[:3] == modele.habitudes(75, 90, None)
    assert kern_lab.habitudes_a_imiter(modele, profondeur=100)[:3] == modele.habitudes(50, 50, 100)
    assert kern_lab.habitudes_a_imiter(modele, minutie=75, vigueur=90, profondeur=20)[3] == "minutie 75, vigueur 90, profondeur 20"
    assert kern_lab.habitudes_a_imiter(modele)[3] == "minutie 50, vigueur 50"


def test_un_style_donne_ses_trois_habitudes(modele):
    style = styles.Style("essai", "", **HABITUDES)
    part, ampleur, profondeur, source = kern_lab.habitudes_a_imiter(modele, style=style)
    assert (part, ampleur, profondeur) == (0.30, 0.040, 0.26)
    assert source == "style « essai »"


def test_un_reglage_donne_avec_un_style_remplace_la_sienne(modele):
    style = styles.Style("essai", "", **HABITUDES)
    part, ampleur, profondeur, source = kern_lab.habitudes_a_imiter(modele, vigueur=90, style=style)
    assert ampleur == modele.habitudes(50, 90)[1]
    assert (part, profondeur) == (0.30, 0.26)  # avec un style, la profondeur ne suit pas --vigueur : elle reste la sienne
    assert source == "style « essai », vigueur 90"
    part, ampleur, profondeur, source = kern_lab.habitudes_a_imiter(modele, minutie=10, profondeur=100, style=style)
    assert part == modele.habitudes(10, 50)[0] and ampleur == 0.040
    assert profondeur == modele.habitudes(50, 50, 100)[2]
    assert source == "style « essai », minutie 10, profondeur 100"


# ------------------------------------------------ sur une police : le style, le plafond
def test_un_style_qui_crene_beaucoup_de_paires_en_crene_plus(modele, copie):
    peu = kern_lab.crene(copie, modele, style=styles.Style("peu", "", 0.10, 0.05, 0.30), essai=True)
    beaucoup = kern_lab.crene(copie, modele, style=styles.Style("beaucoup", "", 0.35, 0.05, 0.30), essai=True)
    assert beaucoup["paires_apres"] > 1.5 * peu["paires_apres"]
    assert peu["imite"] == (0.10, 0.05, 0.30)
    assert "style « peu »" in peu["habitudes"]


def test_un_style_profond_serre_plus_sous_le_t(modele, copie):
    en_surface = kern_lab.crene(copie, modele, style=styles.Style("surface", "", 0.19, 0.05, 0.20), essai=True)
    au_fond = kern_lab.crene(copie, modele, style=styles.Style("fond", "", 0.19, 0.05, 0.60), essai=True)
    assert au_fond["temoins"]["To"][1] < en_surface["temoins"]["To"][1] < 0
    assert au_fond["plus_serre"] < en_surface["plus_serre"] < 0


def test_le_plafond_tient(modele, copie):
    libre = kern_lab.crene(copie, modele, vigueur=100, essai=True)
    assert libre["plus_serre"] <= -200  # à pleine vigueur, l'outil descend bien plus bas que 110…
    retenu = kern_lab.crene(copie, modele, vigueur=100, plafond=110, essai=True)
    assert retenu["plus_serre"] == -110  # … sauf si on le retient
    assert retenu["retenues_au_plafond"][0] > 0
    assert kern_lab.crene(copie, modele, vigueur=100, plafond=-110, essai=True)["plus_serre"] == -110


def test_le_plafond_tient_dans_le_fichier_ecrit(modele, copie):
    compte_rendu = kern_lab.crene(copie, modele, vigueur=100, plafond=110, garde_fous=False, table_rase=True)
    assert compte_rendu["plus_serre"] == -110
    relu = kern_lab.crene(copie, modele, garde_fous=False, essai=True)
    assert min(avant for avant, _ in relu["temoins"].values()) >= -110


def test_le_plafond_d_un_style_et_celui_qu_on_donne_en_plus(modele, copie):
    style = styles.Style("retenu", "", 0.19, 0.185, 1.0, plafond=-110)
    assert kern_lab.crene(copie, modele, style=style, essai=True)["plus_serre"] == -110
    assert kern_lab.crene(copie, modele, style=style, plafond=60, essai=True)["plus_serre"] == -60
    assert kern_lab.crene(copie, modele, style=style, plafond=150, essai=True)["plus_serre"] == -150


# ------------------------------------------------ en ligne de commande
def lance(*arguments):
    import subprocess

    return subprocess.run([sys.executable, os.path.join(KERN_LAB, "kern_lab.py"), *arguments], capture_output=True, text=True)


def test_les_styles_livres_viennent_des_maitres(modele):
    livres = {style.nom: style for style in styles.connus()}
    assert set(livres) == {"sobre", "minutieux", "franc", "genereux", "profond"}
    for style in livres.values():
        # chacun reste dans ce que font les maîtres, et dit en clair ce qu'il fait et d'où il vient
        assert modele.centiles_part[0] <= style.part <= modele.centiles_part[-1]
        assert modele.centiles_ampleur[0] <= style.ampleur <= modele.centiles_ampleur[-1]
        assert modele.centiles_profondeur[0] <= style.profondeur <= modele.centiles_profondeur[-1]
        assert style.plafond is None
        assert style.en_bref and "maîtres" in style.source
    # peu ou beaucoup de paires, peu ou beaucoup de creux : les quatre familles se distinguent
    part_mediane, _, creux_median = modele.habitudes(50, 50, 50)
    assert livres["sobre"].part < part_mediane < livres["minutieux"].part
    assert livres["franc"].part < part_mediane < livres["genereux"].part
    assert max(livres["sobre"].profondeur, livres["minutieux"].profondeur) < creux_median
    assert creux_median < min(livres["franc"].profondeur, livres["genereux"].profondeur) < livres["profond"].profondeur


def test_la_liste_en_ligne_de_commande():
    sortie = lance("--styles")
    assert sortie.returncode == 0
    for style in styles.connus():
        assert style.nom in sortie.stdout and style.en_bref in sortie.stdout


def test_un_style_en_ligne_de_commande(copie):
    sortie = lance("--style", "franc", "--plafond", "110", "--essai", copie)
    assert sortie.returncode == 0, sortie.stderr
    assert "style « franc »" in sortie.stdout
    assert "plafond : jamais plus serré que -110" in sortie.stdout


@pytest.mark.parametrize("valeur", ["nan", "inf", "-inf"])
def test_un_plafond_qui_n_est_pas_un_nombre_est_refuse_en_clair(copie, valeur):
    with open(copie, "rb") as fichier:
        avant = fichier.read()
    sortie = lance(f"--plafond={valeur}", copie)
    assert sortie.returncode == 2
    assert "--plafond" in sortie.stderr and "millièmes" in sortie.stderr and "Traceback" not in sortie.stderr
    with open(copie, "rb") as fichier:
        assert fichier.read() == avant


def test_un_style_inconnu_arrete_tout_avant_de_toucher_aux_polices(copie):
    with open(copie, "rb") as fichier:
        avant = fichier.read()
    sortie = lance("--style", "grunge", copie)
    assert sortie.returncode == 2
    assert "grunge" in sortie.stderr and "Styles connus" in sortie.stderr and "franc" in sortie.stderr
    with open(copie, "rb") as fichier:
        assert fichier.read() == avant


def test_il_faut_choisir_d_ou_viennent_les_habitudes(copie):
    sortie = lance("--style", "franc", "--comme-avant", "--essai", copie)
    assert sortie.returncode == 2
    assert "--style et --comme-avant ne vont pas ensemble" in sortie.stderr


def test_sans_police_on_le_dit():
    sortie = lance()
    assert sortie.returncode == 2 and "police" in sortie.stderr


# ------------------------------------------------ créner comme une autre police (--comme)
MARQUE = styles.Style("marque", "", 0.35, 0.08, 0.50)  # beaucoup de paires, de grandes valeurs, du fond
DISCRET = styles.Style("discret", "", 0.10, 0.04, 0.22)


def crenee_par_kern_lab(modele, dossier, graisse, style, **reglages):
    """Une copie d'une graisse de la famille, crénée par Kern Lab dans ce style : (chemin, compte rendu)."""
    chemin = shutil.copyfile(police_du_depot(graisse), os.path.join(str(dossier), f"{graisse}-{style.nom}.otf"))
    return chemin, kern_lab.crene(chemin, modele, style=style, garde_fous=False, table_rase=True, **reglages)


def sans_crenage(dossier):
    chemin = shutil.copyfile(police_du_depot(), os.path.join(str(dossier), "nue.otf"))
    police = TTFont(chemin)
    kern_lab.remplace_le_crenage(police, None)
    police.save(chemin)
    return chemin


def test_la_lecon_d_un_crenage_redonne_le_plafond_et_le_compte_de_comme_avant():
    hasard = np.random.default_rng(0)
    casses = hasard.integers(0, 4, 60)
    crenage = np.where(hasard.random((60, 60)) < 0.2, -hasard.integers(10, 400, (60, 60)), 0)
    crenage[casses == 3, :] = 0  # des blocs de casses que le dessinateur n'a pas travaillés
    creux = np.zeros((60, 60))
    for unite in (1.0, 2.048):
        lecon = kern_lab.lecon_de(crenage, casses, unite, 500.0, creux)
        assert np.array_equal(kern_lab.plafond_d_apres(lecon, casses, unite), kern_lab.plafond_de(crenage, casses, unite))
        assert kern_lab.quota_d_apres(lecon, casses)[1] == kern_lab.quota_de(crenage, casses)[1]


def test_une_lecon_passe_d_un_cadratin_a_l_autre():
    # la même police sur 1000 unités, puis sur 2048 : le même plafond, en millièmes
    hasard = np.random.default_rng(1)
    casses = hasard.integers(0, 4, 40)
    crenage = np.where(hasard.random((40, 40)) < 0.3, -5 * hasard.integers(3, 60, (40, 40)), 0)
    lecon = kern_lab.lecon_de(crenage, casses, 1.0, 500.0, np.zeros((40, 40)))
    sur_2048 = kern_lab.plafond_d_apres(lecon, casses, 2.048)
    assert np.array_equal(np.round(sur_2048 / 2.048 / 5) * 5, kern_lab.plafond_de(crenage, casses, 1.0))


def test_crener_comme_soi_meme_c_est_crener_comme_avant(modele, tmp_path):
    a = shutil.copyfile(police_du_depot(), str(tmp_path / "a.otf"))
    b = shutil.copyfile(police_du_depot(), str(tmp_path / "b.otf"))
    kern_lab.crene(a, modele, comme=kern_lab.lecon_d_une_police(police_du_depot()), garde_fous=False)
    kern_lab.crene(b, modele, comme_avant=True, garde_fous=False)
    assert np.array_equal(kern_lab.ancien_crenage(TTFont(a)), kern_lab.ancien_crenage(TTFont(b)))


def test_crener_comme_une_autre_graisse(modele, tmp_path):
    reference, sa_note = crenee_par_kern_lab(modele, tmp_path, "Shtil", MARQUE, plafond=150)
    lecon = kern_lab.lecon_d_une_police(reference)
    autre = shutil.copyfile(police_du_depot("Shtorm"), str(tmp_path / "autre.otf"))
    note = kern_lab.crene(autre, modele, comme=lecon, table_rase=True, essai=True)
    # ses trois habitudes sont celles qu'on relève sur la référence…
    assert note["imite"] == pytest.approx(lecon["habitudes"])
    assert "Shtil-marque.otf" in note["habitudes"]
    # … on ne serre jamais plus qu'elle, et on ne crène pas plus de paires
    assert sa_note["plus_serre"] == -150 and note["plus_serre"] >= -150
    assert note["part_apres"] <= sa_note["part_apres"] + 0.005
    # et ce n'est pas le crénage sans réglage : la leçon a bien servi
    sans_reglage = kern_lab.crene(autre, modele, table_rase=True, essai=True)
    assert note["paires_apres"] > 1.3 * sans_reglage["paires_apres"]


def test_une_reference_sans_crenage_n_apprend_rien(tmp_path):
    with pytest.raises(kern_lab.PasPourMoi) as refus:
        kern_lab.lecon_d_une_police(sans_crenage(tmp_path))
    assert "crénage" in str(refus.value)


def test_comme_en_ligne_de_commande(modele, tmp_path):
    reference, _ = crenee_par_kern_lab(modele, tmp_path, "Shtil", MARQUE)
    autre = shutil.copyfile(police_du_depot("Shtorm"), str(tmp_path / "autre.otf"))
    with open(reference, "rb") as fichier:
        avant = fichier.read()
    sortie = lance("--comme", reference, "--sans-garde-fous", reference, autre)
    assert sortie.returncode == 0, sortie.stderr
    assert "Shtil-marque.otf : c'est la police de référence, on n'y touche pas" in sortie.stdout
    assert "autre.otf" in sortie.stdout and "celles de Shtil-marque.otf" in sortie.stdout
    with open(reference, "rb") as fichier:
        assert fichier.read() == avant


def test_comme_une_reference_qui_n_apprend_rien_arrete_tout(tmp_path, copie):
    sortie = lance("--comme", sans_crenage(tmp_path), "--essai", copie)
    assert sortie.returncode == 2 and "nue.otf" in sortie.stderr and "crénage" in sortie.stderr
    sortie = lance("--comme", str(tmp_path / "absente.otf"), "--essai", copie)
    assert sortie.returncode == 2 and "absente.otf" in sortie.stderr
    sortie = lance("--comme", copie, "--style", "franc", "--essai", copie)
    assert sortie.returncode == 2 and "--style et --comme ne vont pas ensemble" in sortie.stderr


# ------------------------------------------------ fabriquer son style (nouveau_style.py)
def test_un_style_fabrique_d_apres_des_polices_crenees(modele, tmp_path):
    marquees = [crenee_par_kern_lab(modele, tmp_path, graisse, MARQUE)[0] for graisse in ("Shtil", "Shtorm", "Slabyy")]
    style, laissees = nouveau_style.fabrique("maison", marquees, modele)
    releve = np.array([kern_lab.lecon_d_une_police(chemin)["habitudes"] for chemin in marquees])
    assert (style.part, style.ampleur, style.profondeur) == pytest.approx(tuple(np.median(releve, axis=0)), abs=0.0006)
    assert style.nom == "maison" and "3 polices" in style.source and laissees == []
    # deux manières de créner donnent deux styles qu'on distingue
    discretes = [crenee_par_kern_lab(modele, tmp_path, graisse, DISCRET)[0] for graisse in ("Shtil", "Shtorm")]
    autre, _ = nouveau_style.fabrique("discret", discretes, modele)
    assert style.part > 2 * autre.part and style.ampleur > autre.ampleur and style.profondeur > autre.profondeur


def test_les_polices_qui_n_apprennent_rien_sont_laissees_de_cote(modele, tmp_path):
    bonne = crenee_par_kern_lab(modele, tmp_path, "Shtil", MARQUE)[0]
    nue = sans_crenage(tmp_path)
    style, laissees = nouveau_style.fabrique("maison", [bonne, nue], modele)
    assert "1 police" in style.source and [nom for nom, _ in laissees] == ["nue.otf"]
    with pytest.raises(ValueError) as refus:
        nouveau_style.fabrique("maison", [nue], modele)
    assert "aucune" in str(refus.value)


def test_un_style_au_milieu_des_maitres_se_dit_par_rapport_au_maitre_median(modele):
    """La part du creux que prend le maître médian dépend de ce que l'œil appelle un creux :
    un style du milieu se dit par rapport à lui, pas par un chiffre."""
    part, ampleur, profondeur, _ = kern_lab.habitudes_a_imiter(modele)
    assert nouveau_style.en_clair(modele, part, ampleur, profondeur) == (
        "autant de paires que le maître médian, des valeurs moyennes, autant de creux que le maître médian"
    )


def test_nouveau_style_en_ligne_de_commande(modele, tmp_path):
    import subprocess

    police = crenee_par_kern_lab(modele, tmp_path, "Shtil", MARQUE)[0]
    rangement = str(tmp_path / "mes-styles")
    commande = [sys.executable, os.path.join(KERN_LAB, "nouveau_style.py"), "maison", police, "--dans", rangement, "--plafond", "150"]
    sortie = subprocess.run(commande, capture_output=True, text=True)
    assert sortie.returncode == 0, sortie.stderr
    style = styles.lis(os.path.join(rangement, "maison.json"))
    assert style.plafond == -150 and 0.2 < style.part < 0.5
    # on ne remplace pas un style sans le dire
    sortie = subprocess.run(commande, capture_output=True, text=True)
    assert sortie.returncode == 2 and "existe déjà" in sortie.stderr
    assert subprocess.run(commande + ["--remplace"], capture_output=True, text=True).returncode == 0
    # et le style se donne ensuite à l'outil par son fichier
    sortie = lance("--style", os.path.join(rangement, "maison.json"), "--essai", police)
    assert sortie.returncode == 0 and "style « maison »" in sortie.stdout and "jamais plus serré que -150" in sortie.stdout
