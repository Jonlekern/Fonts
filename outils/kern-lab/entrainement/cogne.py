"""
Ce qui se cogne : quand l'encre de deux signes se touche, un maître les écarte-t-il ?

    python3 cogne.py DOSSIER     en dernier, après « entraine.py final » et « entraine.py epreuve »

Les trois forêts de entraine.py n'écartent presque jamais : les maîtres
écartent rarement, et pas tous les mêmes paires, si bien que la moyenne reste
près de zéro. Mais quand deux signes se touchent, la question se pose
autrement. Elle a sa propre forêt, « ecarter », apprise ici en trois temps :

1. Le relevé. Dans chaque police des maîtres, toutes les paires dont l'encre
   se touche quand on ne crène pas (mesure en deux dimensions, ../encre.py),
   et ce que le dessinateur en a fait. Comme dans entraine.py, on ne regarde
   que les blocs de casses qu'il a travaillés.

2. L'épreuve. Les mêmes cinq passes que entraine.py : la forêt dit si elle
   écarterait des paires de familles qu'elle n'a jamais vues, et on compare
   avec ce qu'a fait leur dessinateur.

3. La forêt définitive, apprise sur toutes les familles, rangée dans
   ../modele.npz à côté des trois autres. Celle de la première passe va dans
   DOSSIER/modele_passe1.npz, pour « banc.py outil ».

Une police qui se cogne partout (une écriture liée, un dessin très serré) ne
pèse pas plus que 200 paires : sans cela, dix polices feraient la loi.

La forêt est la moyenne de six forêts, apprises avec six graines. Une seule
tranche les cas limites au hasard de son tirage : sur des familles jamais vues,
deux forêts qui ne diffèrent que par leur graine ne sont pas du même avis pour
3 % des paires, et « fh », « fl », « fk » et « fb », que les maîtres laissent
fondus, sont écartés à tort de 4 à 24 fois selon la graine (douze graines
essayées). La moyenne de six : 10 fois, et deux moyennes de six ne diffèrent
plus que pour 1,4 % des paires. Ce qu'elle écarte a été écarté par le
dessinateur 57 fois sur 100 ; pour une forêt seule, 55 à 57,5 selon la graine.
"""
import json
import os
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from fontTools.ttLib import TTFont

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.join(ICI, ".."))
import encre  # noqa: E402
import entraine  # noqa: E402
import modele as le_modele  # noqa: E402
import oeil  # noqa: E402

PLAFOND_PAR_POLICE = 200
ARBRES = 300
GRAINES = (1, 2, 3, 4, 5, 6)  # une forêt par graine ; l'avis est la moyenne des leurs
REGLAGES = dict(
    objective="binary",
    learning_rate=0.05,
    num_leaves=31,
    max_depth=7,
    max_bin=63,
    min_data_in_leaf=40,
    feature_fraction=0.6,
    bagging_fraction=0.7,
    bagging_freq=1,
    lambda_l2=5.0,
    num_threads=os.cpu_count(),
    verbose=-1,
)
SEUILS = (0.3, 0.4, 0.5, 0.6, 0.7)


# ---------------------------------------------------------------------------
# 1. Le relevé
# ---------------------------------------------------------------------------
def fichier_de(travail, fiche):
    return os.path.join(
        travail, "x", fiche["fam"], "package", "files",
        f"{fiche['fam']}-{fiche['ecr']}-{fiche['poids']}-{fiche['style']}.woff2",
    )


def _releve_une_police(tache):
    """Les paires d'une police dont l'encre se touche sans crénage : leurs
    traits, et le crénage que le dessinateur leur a donné (millièmes de cadratin)."""
    travail, maitre, fiche = tache
    vue, pose = maitre["V"], maitre["K"]
    unite = maitre["upm"] / 1000
    nombre = len(vue["noms"])
    bloc = vue["cat"][:, None] * 4 + vue["cat"][None, :]
    regardees = (pose != entraine.ILLISIBLE) & np.array(fiche["vu"])[bloc] & ~np.eye(nombre, dtype=bool)

    de_l_encre = encre.Encre(vue, TTFont(fichier_de(travail, fiche)).getGlyphSet())
    cognent = de_l_encre.qui_se_cognent(np.zeros((nombre, nombre)), encre.alerte(vue, unite), parmi=regardees)
    traits_de = {i: oeil.traits(vue, i) for i in sorted({i for i, _ in cognent})}
    return dict(
        traits=np.array([traits_de[i][j] for i, j in cognent], np.float32).reshape(len(cognent), oeil.NB_TRAITS),
        premier=np.array([i for i, _ in cognent], np.int16),
        second=np.array([j for _, j in cognent], np.int16),
        pose=np.array([pose[i, j] / unite for i, j in cognent], np.float32),
    )


def releve(travail):
    with open(os.path.join(travail, "polices.json"), encoding="utf-8") as entree:
        fiches = json.load(entree)
    with open(os.path.join(travail, "maitres.pkl"), "rb") as entree:
        maitres = {(p["fam"], p["ecr"], p["poids"], p["style"]): p for p in pickle.load(entree)}
    taches = [(travail, maitres[(f["fam"], f["ecr"], f["poids"], f["style"])], f) for f in fiches]
    with ProcessPoolExecutor() as fils:
        resultats = []
        for numero, resultat in enumerate(fils.map(_releve_une_police, taches)):
            resultats.append(resultat)
            if numero % 100 == 0:
                print(numero, "/", len(taches), flush=True)
    np.savez_compressed(
        os.path.join(travail, "cogne.npz"),
        traits=np.concatenate([r["traits"] for r in resultats]),
        premier=np.concatenate([r["premier"] for r in resultats]),
        second=np.concatenate([r["second"] for r in resultats]),
        pose=np.concatenate([r["pose"] for r in resultats]),
        police=np.concatenate([np.full(len(r["pose"]), numero, np.int32) for numero, r in enumerate(resultats)]),
    )


# ---------------------------------------------------------------------------
# 2. La forêt, l'épreuve, la forêt définitive
# ---------------------------------------------------------------------------
def apprend(X, ecartee, poids):
    """Les forêts « ecarter » : la même leçon, apprise une fois par graine."""
    import lightgbm as lgb

    forets = []
    for graine in GRAINES:
        donnees = lgb.Dataset(X, ecartee.astype(int), weight=poids, params=dict(max_bin=REGLAGES["max_bin"]))
        forets.append(lgb.train(dict(REGLAGES, seed=graine), donnees, num_boost_round=ARBRES))
    return forets


def avis(forets, X):
    """La probabilité qu'un maître écarte, d'après ces forêts : la moyenne de
    leurs avis, prise avant de les ramener entre 0 et 1, comme la forêt rangée
    dans le modèle la calcule (modele.moyenne_de_forets)."""
    return 1.0 / (1.0 + np.exp(-np.mean([foret.predict(X, raw_score=True) for foret in forets], axis=0)))


def range_la_foret(chemin, forets, paires):
    """Ajoute la forêt « ecarter », moyenne de ces forêts, au modèle rangé dans `chemin`."""
    with np.load(chemin) as fichier:
        contenu = {cle: fichier[cle] for cle in fichier.files}
    nom = le_modele.FORET_DE_CE_QUI_SE_COGNE
    trait, nombre, gauche, droite, profondeur = le_modele.moyenne_de_forets(
        [le_modele.depuis_lightgbm(foret.model_to_string()) for foret in forets]
    )
    contenu[nom + "_trait"] = trait
    contenu[nom + "_nombre"] = nombre
    contenu[nom + "_gauche"] = gauche
    contenu[nom + "_droite"] = droite
    contenu[nom + "_profondeur"] = profondeur
    infos = json.loads(str(contenu["infos"]))
    infos["paires_qui_se_cognent"] = int(paires)
    contenu["infos"] = json.dumps(infos)
    np.savez_compressed(chemin, **contenu)


def compte(ecartee, avis, seuil):
    """Ce que donnerait la règle « on écarte si la forêt dit au moins `seuil` »."""
    proposee = avis >= seuil
    return dict(
        seuil=seuil,
        proposees=int(proposee.sum()),
        dont_ecartees_par_le_maitre=float(ecartee[proposee].mean()) if proposee.any() else 0.0,
        part_retrouvee=float(proposee[ecartee].mean()) if ecartee.any() else 0.0,
    )


def principal(travail):
    if not os.path.exists(os.path.join(travail, "cogne.npz")):
        releve(travail)
    with np.load(os.path.join(travail, "cogne.npz")) as fichier:
        traits, pose, police = fichier["traits"], fichier["pose"], fichier["police"]
        premier, second = fichier["premier"], fichier["second"]
    with open(os.path.join(travail, "polices.json"), encoding="utf-8") as entree:
        fiches = json.load(entree)
    part = np.array([f["part"] for f in fiches])
    ampleur = np.array([f["ampleur"] for f in fiches])
    pli_des_polices = np.array([f["pli"] for f in fiches])
    pli = pli_des_polices[police]

    ecartee = pose >= entraine.ZONE_MORTE  # le dessinateur a écarté la paire
    par_police = np.bincount(police, minlength=len(fiches))
    poids = np.minimum(1.0, PLAFOND_PAR_POLICE / par_police[police])

    def avec_habitudes(lignes, la_part=None, l_ampleur=None):
        if la_part is None:
            la_part, l_ampleur = part[police[lignes]], ampleur[police[lignes]]
        else:
            la_part, l_ampleur = np.full(len(lignes), la_part), np.full(len(lignes), l_ampleur)
        return np.hstack([traits[lignes], np.column_stack([la_part, l_ampleur]).astype(np.float32)])

    print(
        f"paires qui se cognent : {len(pose)} dans {int((par_police > 0).sum())} polices sur {len(fiches)}"
        f" | écartées par leur dessinateur : {100 * ecartee.mean():.0f} %"
        f" | rapprochées : {100 * (pose <= -entraine.ZONE_MORTE).mean():.0f} %",
        flush=True,
    )

    aveugle = np.zeros(len(pose))
    informe = np.zeros(len(pose))
    for numero in range(entraine.NB_PLIS):
        apprises = np.where(pli != numero)[0]
        jugees = np.where(pli == numero)[0]
        forets = apprend(avec_habitudes(apprises), ecartee[apprises], poids[apprises])
        if numero == 0:
            range_la_foret(os.path.join(travail, "modele_passe1.npz"), forets, len(apprises))
        informe[jugees] = avis(forets, avec_habitudes(jugees))
        aveugle[jugees] = avis(
            forets,
            avec_habitudes(
                jugees,
                float(np.median(part[pli_des_polices != numero])),
                float(np.median(ampleur[pli_des_polices != numero])),
            ),
        )
        c = compte(ecartee[jugees], aveugle[jugees], 0.5)
        print(
            f"passe {numero + 1}, à l'aveugle : {len(jugees)} paires qui se cognent, la forêt en écarterait"
            f" {c['proposees']}, dont {100 * c['dont_ecartees_par_le_maitre']:.0f} % que le dessinateur a écartées ;"
            f" elle retrouve {100 * c['part_retrouvee']:.0f} % de celles qu'il a écartées",
            flush=True,
        )

    resultats = dict(
        paires=int(len(pose)),
        polices=int((par_police > 0).sum()),
        ecartees_par_le_maitre=float(ecartee.mean()),
        a_l_aveugle=[compte(ecartee, aveugle, seuil) for seuil in SEUILS],
        habitudes_connues=[compte(ecartee, informe, seuil) for seuil in SEUILS],
    )
    print()
    for nom in ("a_l_aveugle", "habitudes_connues"):
        for c in resultats[nom]:
            print(
                f"{nom:18s} seuil {c['seuil']:.1f} : {c['proposees']:6d} paires écartées, dont"
                f" {100 * c['dont_ecartees_par_le_maitre']:3.0f} % que le dessinateur a écartées ;"
                f" {100 * c['part_retrouvee']:3.0f} % de retrouvées"
            )

    # Paire par paire : combien de polices où elle se cogne, combien de
    # dessinateurs l'ont écartée, combien de fois la forêt l'écarterait.
    par_paire = {}
    for k in range(len(pose)):
        signes = fiches[police[k]]["chars"]
        cle = signes[premier[k]] + signes[second[k]]
        cas = par_paire.setdefault(cle, [0, 0, 0])
        cas[0] += 1
        cas[1] += int(ecartee[k])
        cas[2] += int(aveugle[k] >= 0.5)
    frequentes = sorted(par_paire.items(), key=lambda p: -p[1][0])[:80]
    resultats["paire_par_paire"] = {
        cle: dict(se_cogne=cas[0], ecartee_par_le_maitre=cas[1], ecartee_par_la_foret=cas[2]) for cle, cas in frequentes
    }
    print("\npaire : polices où elle se cogne / dessinateurs qui l'écartent / fois où la forêt l'écarterait")
    print("  ".join(f"{cle} {cas[0]}/{cas[1]}/{cas[2]}" for cle, cas in frequentes))
    with open(os.path.join(travail, "cogne.json"), "w", encoding="utf-8") as sortie:
        json.dump(resultats, sortie, ensure_ascii=False, indent=1)

    # La forêt définitive, sur toutes les familles.
    toutes = np.arange(len(pose))
    X = avec_habitudes(toutes)
    forets = apprend(X, ecartee, poids)
    sortie = os.path.join(ICI, "..", "modele.npz")
    range_la_foret(sortie, forets, len(toutes))

    # Vérification : le modèle relu avec numpy seul dit-il la même chose que LightGBM ?
    relu = le_modele.Modele(sortie)
    echantillon = np.sort(np.random.default_rng(0).choice(len(toutes), min(5000, len(toutes)), replace=False))
    brut = relu.forets[le_modele.FORET_DE_CE_QUI_SE_COGNE].somme(X[echantillon])
    ecart = float(np.abs(1 / (1 + np.exp(-brut)) - avis(forets, X[echantillon])).max())
    print(f"\nmodele.npz : {os.path.getsize(sortie) / 1e6:.1f} Mo | plus grand écart avec LightGBM : {ecart:.2e}")
    assert ecart < 1e-5


if __name__ == "__main__":
    principal(sys.argv[1])
