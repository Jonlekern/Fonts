"""Le pont entre la page et la version pure.

    python3 -m pytest kern-lab/source/tests -q

Les polices du dépôt ne servent qu'à faire tourner l'outil, sur des copies.
"""
import io
import json
import os
import subprocess
import sys

import numpy as np
import pytest
from fontTools import subset
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.abspath(os.path.join(ICI, "..", "..", ".."))
PURE = os.path.join(DEPOT, "outils", "kern-lab")
sys.path[:0] = [os.path.join(ICI, ".."), PURE, os.path.join(DEPOT, "outils")]
import cuisine  # noqa: E402
import kern_lab as K  # noqa: E402

PILATUS = os.path.join(DEPOT, "escapement/fonts/otf/Escapement-Pilatus.otf")
TRAP = os.path.join(DEPOT, "trap/fonts/otf/Trap-ff.otf")


def lis(chemin):
    with open(chemin, "rb") as f:
        return f.read()


def matrice(octets):
    return K.ancien_crenage(TTFont(io.BytesIO(octets)))


def par_la_version_pure(dossier, octets, *options):
    copie = os.path.join(str(dossier), "Escapement-Pilatus.otf")
    with open(copie, "wb") as f:
        f.write(octets)
    subprocess.run([sys.executable, "-B", os.path.join(PURE, "kern_lab.py"), copie, *options], check=True, capture_output=True)
    return lis(copie)


def reduite(chemin, signes):
    """Une copie de la police, réduite à ces signes : les essais vont dix fois plus vite."""
    police = TTFont(chemin)
    choix = subset.Options()
    choix.glyph_names, choix.layout_features, choix.name_IDs = True, ["kern", "mark"], ["*"]
    coupe = subset.Subsetter(choix)
    coupe.populate(text=signes)
    coupe.subset(police)
    sortie = io.BytesIO()
    police.save(sortie)
    return sortie.getvalue()


SIGNES = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,-'’ÀÂÉÈÎàâéèêîïôùç¶"


@pytest.fixture(scope="module")
def pilatus():
    return reduite(PILATUS, SIGNES)


@pytest.fixture(scope="module")
def trap():
    return reduite(TRAP, SIGNES)


@pytest.fixture(scope="module")
def nue(pilatus):
    """La même sans crénage."""
    police = TTFont(io.BytesIO(pilatus))
    for r in police["GPOS"].table.FeatureList.FeatureRecord:
        if r.FeatureTag == "kern":
            r.Feature.LookupListIndex, r.Feature.LookupCount = [], 0
    sortie = io.BytesIO()
    police.save(sortie)
    return sortie.getvalue()


@pytest.fixture(scope="module")
def cuite(pilatus):
    return cuisine.cuit(pilatus, "Escapement-Pilatus.otf", {"id": "special"})


# --- la règle du jeu -------------------------------------------------------
@pytest.mark.parametrize("recette, options", [
    ({"id": "special"}, []),
    ({"id": "profond"}, ["--style", "profond"]),
    ({"id": "grandma"}, ["--comme-avant"]),
    ({"id": "sobre", "vigueur": 80, "plafond": 60, "blanc_mini": 30}, ["--style", "sobre", "--vigueur", "80", "--plafond", "60", "--blanc-mini", "30"]),
])
def test_sans_retouche_c_est_la_version_pure(tmp_path, pilatus, recette, options):
    octets, note = cuisine.cuit(pilatus, "Escapement-Pilatus.otf", recette)
    assert note["refus"] is None
    assert np.array_equal(matrice(octets), matrice(par_la_version_pure(tmp_path, pilatus, *options)))


def test_sans_retouche_sur_une_police_entiere(tmp_path):
    octets, _ = cuisine.cuit(lis(PILATUS), "Escapement-Pilatus.otf", {"id": "special"})
    assert np.array_equal(matrice(octets), matrice(par_la_version_pure(tmp_path, lis(PILATUS))))


def test_secret_sauce_c_est_comme_une_autre(tmp_path, pilatus, trap):
    (tmp_path / "Trap-ff.otf").write_bytes(trap)
    octets, _ = cuisine.cuit(pilatus, "Escapement-Pilatus.otf", {"id": "sauce"}, trap, "Trap-ff.otf")
    assert np.array_equal(matrice(octets), matrice(par_la_version_pure(tmp_path, pilatus, "--comme", str(tmp_path / "Trap-ff.otf"))))


def test_le_pont_remet_la_version_pure_comme_il_l_a_trouvee(pilatus):
    avant = (K.inventaire, K.tient_les_ecarts, K.oeil.regarde)
    cuisine.apercu(pilatus, "AV", {"id": "special"})
    with pytest.raises(Exception):
        cuisine.apercu(b"rien", "AV", {"id": "special"})
    assert (K.inventaire, K.tient_les_ecarts, K.oeil.regarde) == avant


# --- l'accueil -------------------------------------------------------------
def test_accueille_dit_ce_qu_est_la_police(pilatus):
    a = cuisine.accueille(pilatus, "Escapement-Pilatus.otf")
    assert a["refus"] is None
    assert a["famille"] == "Escapement" and a["style"] == "Pilatus" and a["poids"] == 700 and a["italique"] is False
    assert a["paires"] > 0 and "A" in a["signes"] and "é" in a["signes"]


def test_accueille_compte_les_signes_a_juger(pilatus):
    """La page s'en sert pour annoncer un temps : deux fois plus de signes, trois à quatre fois plus long."""
    assert 60 < cuisine.accueille(pilatus, "p.otf")["glyphes"] <= 84


def test_accueille_refuse_avec_la_vraie_raison(nue):
    assert "illisible" in cuisine.accueille(b"pas une police", "x.otf")["refus"]
    police = TTFont(io.BytesIO(nue))
    police.flavor = "woff2"
    s = io.BytesIO()
    police.save(s)
    assert "WOFF" in cuisine.accueille(s.getvalue(), "x.woff2")["refus"]
    fixe = TTFont(io.BytesIO(nue))
    for g in fixe["hmtx"].metrics:
        fixe["hmtx"].metrics[g] = (600, fixe["hmtx"].metrics[g][1])
    s = io.BytesIO()
    fixe.save(s)
    assert "chasse fixe" in cuisine.accueille(s.getvalue(), "x.otf")["refus"]


def test_cuit_une_police_refusee_la_rend_intacte():
    octets, note = cuisine.cuit(b"pas une police", "x.otf", {"id": "special"})
    assert octets == b"pas une police" and "illisible" in note["refus"]


def test_la_note_de_cuisson(cuite):
    note = cuite[1]
    assert note["avant"] > 0 and note["apres"] > 0
    assert "paires crénées" in note["texte"]


# --- l'aperçu en direct ----------------------------------------------------
@pytest.mark.parametrize("recette", [{"id": "special"}, {"id": "profond"}])
def test_l_apercu_dit_comme_la_cuisson(pilatus, recette):
    octets, _ = cuisine.cuit(pilatus, "p.otf", recette)
    vraies = cuisine.crenage(octets, "AVOCTarte")
    vite = cuisine.apercu(pilatus, "AVOCTarte", recette)
    for paire in ("AV", "VO", "OC", "CA", "AT", "Ta", "ar", "rt", "te"):
        assert abs(vraies.get(paire, 0) - vite.get(paire, 0)) <= 5, paire


def test_l_apercu_des_recettes_qui_comptent(pilatus):
    """Comme avant : les grandes valeurs sont justes, une petite peut sauter."""
    vraies = cuisine.crenage(cuisine.cuit(pilatus, "p.otf", {"id": "grandma"})[0], cuisine.LATIN)
    vite = cuisine.apercu(pilatus, cuisine.LATIN, {"id": "grandma"})
    faux = [p for p in vite if len(p) == 2 and abs(vite[p] - vraies.get(p, 0)) > 5]
    assert len(faux) <= 0.02 * len(vite)
    assert not [p for p in faux if min(vite[p], vraies.get(p, 0)) < -40]


def test_l_apercu_ne_prend_pas_deux_lettres_pour_une_chasse_fixe(pilatus):
    assert cuisine.apercu(pilatus, "AV", {"id": "special"})["AV"] < 0


def test_l_apercu_suit_les_curseurs(pilatus):
    doux = cuisine.apercu(pilatus, "AV", {"id": "special", "vigueur": 10})["AV"]
    fort = cuisine.apercu(pilatus, "AV", {"id": "special", "vigueur": 90})["AV"]
    assert fort < doux < 0
    assert cuisine.apercu(pilatus, "AV", {"id": "special", "plafond": 40})["AV"] >= -40


def test_les_recettes_et_la_maison(pilatus):
    r = {x["id"]: x for x in cuisine.recettes()}
    assert r["special"]["curseurs"] == [50, 50, 50]
    assert set(r) >= {"special", "sobre", "minutieux", "franc", "genereux", "profond"}
    maison = {"id": "maison", "habitudes": r["profond"]["habitudes"]}
    assert cuisine.apercu(pilatus, "AVOT", maison) == cuisine.apercu(pilatus, "AVOT", {"id": "profond"})


# --- ce qu'on montre -------------------------------------------------------
def test_les_dessins_sont_en_milliemes(pilatus):
    d = cuisine.dessins(pilatus, "AV¶\u4e2d")
    assert set(d["lettres"]) >= {"A", "V"} and "\u4e2d" not in d["lettres"]
    chasse, chemin, gauche, droite, haut, bas = d["lettres"]["A"]
    assert 300 < chasse < 1000 and chemin.startswith("M") and len(gauche) == len(droite)
    assert 650 < haut < 800 and -20 <= bas <= 0


def test_le_blanc_est_celui_de_la_version_pure(pilatus):
    b = cuisine.blanc(pilatus, "A", "V")
    assert b["de"] == -300 and b["pas"] == 5 and len(b["blancs"]) == 81
    assert b["blancs"][0] <= b["blancs"][-1]
    assert b["mini"] >= 10


def test_ou_regarder(nue, cuite, pilatus):
    liste = cuisine.a_gouter(pilatus, cuite[0], ["AVOCAT", "Tarte", "Tomate", "Yaourt"])
    assert 5 <= len(liste) <= 10
    for x in liste:
        assert x["paire"] in x["mot"] and x["pourquoi"]
        assert x["mot"][x["place"]:x["place"] + 2] == x["paire"]
    assert any(x["pourquoi"] == "Gros changement" for x in liste)


def test_le_chef_sait_ou_et_dans_quel_sens(nue):
    liste = cuisine.ou_regarder(nue, ["AVOCAT", "Tarte", "Tomate", "Yaourt"])
    av = next(x for x in liste if x["paire"] == "AV")
    assert av["pourquoi"] == "Trop de blanc"
    assert "valeur" not in av  # il montre où, pas combien


# --- les retouches ---------------------------------------------------------
def test_une_retouche_touche_la_paire_et_ses_accents_seulement(pilatus):
    octets, note = cuisine.sert(pilatus, {"AV": -30, "Te": -44})
    avant, apres = cuisine.crenage(pilatus, None), cuisine.crenage(octets, None)
    assert apres["AV"] == -30 and apres["Te"] == -44
    d = -30 - avant.get("AV", 0)
    assert apres.get("ÀV", 0) == avant.get("ÀV", 0) + d
    change = {p for p in set(avant) | set(apres) if avant.get(p, 0) != apres.get(p, 0)}
    nu = lambda c: __import__("unicodedata").normalize("NFD", c)[0]  # noqa: E731
    assert {nu(a) + nu(b) for a, b in change} <= {"AV", "Te"}


def test_un_accent_ne_se_cogne_pas_pour_suivre_sa_lettre(pilatus):
    octets, note = cuisine.sert(pilatus, {"Ti": -140})
    assert cuisine.crenage(octets, "Ti")["Ti"] == -140  # ce que la main a demandé est respecté
    for c in "ïî":
        v = cuisine.crenage(octets, "T" + c).get("T" + c, 0)
        b = cuisine.blanc(octets, "T", c)
        i = (v - b["de"]) / b["pas"]
        assert np.interp(i, range(len(b["blancs"])), b["blancs"]) >= 9 or v == cuisine.crenage(pilatus, "T" + c).get("T" + c, 0)


def test_sans_retouche_le_fichier_sort_tel_quel(pilatus):
    assert cuisine.sert(pilatus, {})[0] == pilatus


def test_les_restes_gardent_ce_qui_existe(pilatus):
    """Leftovers : le crénage du dessinateur reste, Kern-Lab complète."""
    avant = matrice(pilatus)
    octets, note = cuisine.cuit(pilatus, "p.otf", {"id": "left"})
    apres, special = matrice(octets), matrice(cuisine.cuit(pilatus, "p.otf", {"id": "special"})[0])
    assert np.array_equal(apres[avant != 0], avant[avant != 0])
    assert np.array_equal(apres[avant == 0], special[avant == 0])
    assert note["refus"] is None


# --- le critique -----------------------------------------------------------
def test_le_critique_voit_un_crenage_abime(pilatus, cuite):
    bon = cuisine.critique(cuite[0])
    abime = matrice(cuite[0])
    ou = np.nonzero(abime)
    valeurs = abime[ou]
    np.random.default_rng(3).shuffle(valeurs)
    abime[ou] = valeurs
    mauvais = cuisine.critique(cuisine.ecris(cuite[0], abime))
    assert bon["etoiles"] == 3 and mauvais["etoiles"] == 0
    assert mauvais["plats"] and {"paire", "valeur", "attendue"} <= set(mauvais["plats"][0])


def test_le_critique_parle_d_abord_des_paires_qu_on_ecrit(pilatus):
    """« YJ » est peut-être le plus gros écart, mais personne ne l'écrit."""
    mots = ["LAVANDE", "Tarte", "Vanille", "Yaourt", "PATATE", "Poivre", "Fromage", "AVOCAT"]
    ecrites = {m[i:i + 2] for m in mots for i in range(len(m) - 1)}
    sans, avec = cuisine.critique(pilatus), cuisine.critique(pilatus, mots)
    compte = lambda c: sum(x["paire"] in ecrites for x in c["plats"])  # noqa: E731
    assert compte(avec) > compte(sans)
    assert avec["note"] == sans["note"]  # la note, elle, compte toutes les paires


def test_le_critique_ne_note_pas_une_police_crue(nue):
    c = cuisine.critique(nue)
    assert c["etoiles"] is None and "pas assez de crénage" in c["raison"]


# --- le contrôle sanitaire -------------------------------------------------
@pytest.fixture(scope="module")
def truetype():
    """Une copie en TrueType, avec des lettres composées, à 2048 unités par em."""
    from fontTools.ttLib.scaleUpem import scale_upem
    police = TTFont(io.BytesIO(reduite(os.path.join(DEPOT, "alti-dante/fonts/ttf/AltiDante-Regular.ttf"), SIGNES)))
    scale_upem(police, 2048)
    sortie = io.BytesIO()
    police.save(sortie)
    return sortie.getvalue()


def test_l_inspection_range_les_signes_par_sorte(pilatus):
    signes = {s["texte"]: s for s in cuisine.etal(pilatus)}
    sortes = {c: signes[c]["sorte"] for c in "AzÉç7.¶’"}
    assert sortes == {"A": "cap", "z": "bas", "É": "accent", "ç": "accent", "7": "chiffre", ".": "special", "¶": "special", "’": "special"}
    assert " " not in signes  # rien à inspecter dans une espace
    assert list(signes)[:3] == ["A", "B", "C"]


def test_l_inspection_montre_aussi_les_lettres_sans_touche():
    """Ligatures et lettres alternatives n'ont pas de code, mais elles ont des défauts aussi."""
    police = TTFont(PILATUS)
    etal = cuisine.etal(lis(PILATUS))
    sans = [s for s in etal if s["sorte"] == "autre"]
    assert sans and all(s["texte"] == "" and s["nom"] in police.getGlyphOrder() for s in sans)
    assert ".notdef" not in {s["nom"] for s in etal}
    assert len({s["nom"] for s in etal}) == len(etal)


def test_la_loupe_dessine_par_nom_en_milliemes(truetype):
    police = TTFont(io.BytesIO(truetype))
    nom = police.getBestCmap()[ord("A")]
    d = cuisine.loupe(truetype, [nom, "pas-la"])
    assert set(d) == {nom}
    chemin, chasse, (gauche, bas, droite, haut) = d[nom]
    assert chemin.startswith("M") and chasse == round(police["hmtx"][nom][0] * 1000 / police["head"].unitsPerEm, 1)
    assert gauche < droite and bas < haut < 1500


def test_le_rapport_donne_les_points_du_trace_dans_le_cercle(truetype):
    """Un cercle est posé en millièmes ; le dessinateur et l'IA veulent les unités de la police."""
    police = TTFont(io.BytesIO(truetype))
    unite, nom = police["head"].unitsPerEm / 1000, police.getBestCmap()[ord("A")]
    assert unite != 1
    points = police["glyf"][nom].getCoordinates(police["glyf"])[0]
    x, y = points[0]
    r = cuisine.rapport(truetype, {nom: [dict(x=x / unite, y=y / unite, d=4, note="bosse")]})
    fiche = r["signes"][nom]
    c = fiche["cercles"][0]
    assert r["unites_par_em"] == police["head"].unitsPerEm and fiche["code"] == "U+0041" and fiche["texte"] == "A"
    assert c["centre"] == [x, y] and c["diametre"] == round(4 * unite) and c["note"] == "bosse"
    assert [x, y] in [q["en"] for q in c["points"]]
    assert all((q["en"][0] - x) ** 2 + (q["en"][1] - y) ** 2 <= (2 * unite + 1) ** 2 for q in c["points"])


def test_le_rapport_dit_de_quelles_pieces_vient_une_lettre_accentuee(truetype):
    """Un défaut du « e » se corrige dans le « e », pas dans chaque « é »."""
    police = TTFont(io.BytesIO(truetype))
    cmap, glyf = police.getBestCmap(), police["glyf"]
    nom = next(cmap[ord(c)] for c in "éàèÉçñ" if ord(c) in cmap and glyf[cmap[ord(c)]].isComposite())
    fiche = cuisine.rapport(truetype, {nom: [dict(x=0, y=0, d=5000, note="")]})["signes"][nom]
    assert fiche["pieces"] == glyf[nom].getComponentNames(glyf)
    assert len(fiche["cercles"][0]["points"]) == len(glyf[nom].getCoordinates(glyf)[0])


def test_le_rapport_donne_les_traits_bleus_dans_les_unites_de_la_police(truetype):
    """Une lettre peut n'avoir qu'un trait, sans cercle."""
    trait = dict(t=[0, 0, 500, 250], g=10, note="arrondir")
    fiche = cuisine.rapport(truetype, {"A": []}, {"A": [trait]})["signes"]["A"]
    assert fiche["cercles"] == [] and fiche["traits"] == [dict(epaisseur=20, note="arrondir", points=[[0, 0], [1024, 512]])]
    assert cuisine.rapport(truetype, {"A": []})["signes"]["A"]["traits"] == []


def test_le_rapport_sur_une_police_cff(pilatus):
    fiche = cuisine.rapport(pilatus, {"A": [dict(x=0, y=0, d=5000, note="")]})["signes"]["A"]
    assert fiche["pieces"] == [] and len(fiche["cercles"][0]["points"]) > 5
    assert {"en", "sorte", "contour"} == set(fiche["cercles"][0]["points"][0])


@pytest.mark.parametrize("fonte", ["pilatus", "truetype"])
def test_l_extrait_ne_garde_que_les_lettres_demandees(fonte, request):
    """Envoyer ses défauts sans envoyer toute sa police. Ce qui part ne bouge pas d'un point."""
    octets = request.getfixturevalue(fonte)
    avant, apres = TTFont(io.BytesIO(octets)), TTFont(io.BytesIO(cuisine.extrait(octets, ["A", "V"])[0]))
    # une police en couleur garde aussi les couches de ses lettres : A.aplat, A.trait
    assert {n.split(".")[0] for n in apres.getGlyphOrder()} == {"", "A", "V"} and len(apres.getGlyphOrder()) <= 7
    assert apres["head"].unitsPerEm == avant["head"].unitsPerEm and set(apres.getBestCmap()) == {ord("A"), ord("V")}
    assert not {"GPOS", "GSUB", "kern"} & set(apres.keys())
    for nom in "AV":
        a, b = DecomposingRecordingPen(avant.getGlyphSet()), DecomposingRecordingPen(apres.getGlyphSet())
        avant.getGlyphSet()[nom].draw(a), apres.getGlyphSet()[nom].draw(b)
        assert a.value == b.value and avant["hmtx"][nom] == apres["hmtx"][nom]


def test_l_extrait_garde_les_pieces_d_une_lettre_accentuee(truetype):
    """Le défaut du « é » est peut-être dans le « e » : il faut pouvoir le corriger là."""
    police = TTFont(io.BytesIO(truetype))
    cmap, glyf = police.getBestCmap(), police["glyf"]
    nom = next(cmap[ord(c)] for c in "éàèÉçñ" if ord(c) in cmap and glyf[cmap[ord(c)]].isComposite())
    extrait = TTFont(io.BytesIO(cuisine.extrait(truetype, [nom])[0]))
    assert extrait["glyf"][nom].isComposite() and set(glyf[nom].getComponentNames(glyf)) <= set(extrait.getGlyphOrder())


# --- tout passe en JSON ----------------------------------------------------
def test_tout_se_dit_en_json(pilatus, cuite):
    for x in (cuisine.accueille(pilatus, "p.otf"), cuisine.recettes(), cuisine.dessins(pilatus, "AV"), cuisine.blanc(pilatus, "A", "V"),
              cuisine.apercu(pilatus, "AV", {"id": "special"}), cuite[1], cuisine.critique(pilatus),
              cuisine.etal(pilatus), cuisine.loupe(pilatus, ["A"]), cuisine.rapport(pilatus, {"A": [dict(x=0, y=0, d=900, note="")]}),
              cuisine.a_gouter(pilatus, cuite[0], ["AVOCAT"]), cuisine.ou_regarder(pilatus, ["AVOCAT"])):
        json.dumps(x, allow_nan=False)


# --- la police d'essai -----------------------------------------------------
def test_la_police_d_essai_arrive_crue_et_se_cuit(tmp_path, monkeypatch):
    """Overshoot, sans son crénage : sinon on goûterait un plat déjà cuit par Kern-Lab."""
    import fabrique
    for nom, octets in fabrique.essais().items():
        (tmp_path / nom).write_bytes(octets)
    monkeypatch.setattr(cuisine, "ESSAIS", str(tmp_path))
    graisses = [cuisine.essai(nom) for nom in cuisine.essais()]
    assert len(graisses) == 5
    fiches = [cuisine.accueille(octets, reste["nom"]) for octets, reste in graisses]
    assert all(f["famille"] == "Overshoot" and f["refus"] is None and f["paires"] == 0 for f in fiches)
    assert len({f["poids"] for f in fiches}) == 5 and "Gale" in {f["style"] for f in fiches}
    octets, reste = next(g for g, f in zip(graisses, fiches) if f["style"] == "Gale")
    cuite, note = cuisine.cuit(octets, reste["nom"], dict(id="special"), None, None)
    assert note["refus"] is None and cuisine.crenage(cuite, None)["AV"] < -50


def test_deux_fabrications_donnent_la_meme_police_d_essai():
    """Sinon chaque fabrique changerait le paquet, et alourdirait le dépôt pour rien."""
    import fabrique
    assert fabrique.essais() == fabrique.essais()
