"""
L'entraînement de l'œil.

    python3 entraine.py exemples DOSSIER   le jeu d'exemples, à partir de DOSSIER/maitres.pkl
    python3 entraine.py epreuve  DOSSIER   l'épreuve : chaque famille est jugée par un œil qui ne l'a jamais vue
    python3 entraine.py rapport  DOSSIER   le bilan de l'épreuve, recompté sans rien réentraîner
    python3 entraine.py final    DOSSIER   l'œil définitif, entraîné sur toutes les familles → ../modele.npz
    python3 entraine.py styles   DOSSIER   les styles livrés avec l'outil, tirés des habitudes des maîtres → ../styles/

Quatre choix comptent plus que le reste.

1. Chaque police pèse autant qu'une autre, quel que soit le nombre de paires
   que son dessinateur a crénées.

2. Un zéro n'est pas toujours un jugement. Quatre polices sur dix n'ont aucun
   crénage entre une minuscule et une capitale : personne n'a regardé « aT ».
   On range donc les paires en 16 blocs (minuscule, capitale, chiffre ou
   ponctuation, pour chacun des deux signes) et, police par police, on ne
   retient que les blocs que le dessinateur a travaillés.

3. Les maîtres n'ont pas les mêmes habitudes : l'un crène 7 % des paires,
   l'autre 37 % ; l'un prend un cinquième du creux sous la barre d'un T,
   l'autre neuf dixièmes. L'œil reçoit ces habitudes comme trois réglages
   (voir ../modele.py). À l'usage, c'est nous qui les choisissons.

4. Le creux pour unité. Devant un creux (oeil.creux), les forêts n'apprennent
   pas des millièmes mais la part du creux que le maître a prise : chez eux
   elle bouge peu, de 30 à 38 %, que le creux fasse 0,15 ou 0,5 hauteur
   d'x. La perte reste comptée sur le crénage lui-même : seule change la
   façon dont la forêt l'écrit. C'est ce qui permet à l'œil de créner profond
   quand le dessin est profond.
"""
import json
import os
import pickle
import sys
import time

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, ".."))
import modele as le_modele  # noqa: E402
import oeil  # noqa: E402
import styles as les_styles  # noqa: E402

ILLISIBLE = 32767  # voir maitres.py
PART_DES_ZEROS = 0.25  # on garde toutes les paires crénées, et un quart des paires à zéro (qui pèsent 4)
NB_PLIS = 5
CRENAGE_MIN, CRENAGE_MAX = -0.8, 0.5  # en hauteurs d'x
ZONE_MORTE = 12  # millièmes de cadratin : en dessous, l'outil ne crène pas
PAS = 5  # l'outil arrondit à 5 millièmes
PROFOND = 120  # millièmes de cadratin : à partir de là, un crénage est dit profond
POLICE_PROFONDE = 20  # une police compte parmi les profondes à partir de vingt crénages profonds

# LightGBM. Tout a été mesuré sur des familles mises de côté : des arbres deux
# ou quatre fois plus gros ne font pas mieux, et au-delà de 400 arbres l'erreur
# ne bouge plus. La perte de Huber, pour que les quelques crénages extravagants
# ne pèsent pas trop.
# La retenue (lambda_l2) se compte en exemples : les poids sont ramenés à un
# de moyenne avant l'entraînement (voir entraine). Laissés tels quels, une
# police entière pèse 1 et la retenue étouffe tout ce qui ne concerne que
# quelques polices, les crénages profonds en premier.
ARBRES_PAR_FORET = 500
HUBER = 0.06  # en hauteurs d'x : au-delà, un écart pèse en proportion et non plus au carré
REGLAGES = dict(
    learning_rate=0.1,
    num_leaves=63,
    max_depth=8,
    max_bin=63,
    min_data_in_leaf=150,
    feature_fraction=0.6,
    bagging_fraction=0.5,
    bagging_freq=1,
    lambda_l2=5.0,
    num_threads=os.cpu_count(),
    verbose=-1,
    seed=1,
)


# ---------------------------------------------------------------------------
# Le jeu d'exemples
# ---------------------------------------------------------------------------
MOTS_DE_VARIANTE = {
    "condensed", "semi", "extra", "expanded", "narrow", "display", "text", "sans", "serif",
    "slab", "flex", "pro", "plus", "book", "sc", "exa", "giga", "mega", "black",
}


def groupe(famille):
    """Les familles sœurs (Roboto, Roboto Slab, Roboto Condensed…) restent
    ensemble : aucune ne sert à juger l'autre."""
    if famille.startswith("im-fell"):
        return "im-fell"
    mots = [m for m in famille.split("-") if not m.isdigit()]
    while len(mots) > 1 and mots[-1] in MOTS_DE_VARIANTE:
        mots.pop()
    return "cormorant" if mots[0] == "cormorant" else "-".join(mots)


def part_des_lettres_crenees(police):
    casses = police["V"]["cat"]
    lettres = casses < 2
    crenage = police["K"][np.ix_(lettres, lettres)]
    lisible = crenage != ILLISIBLE
    return (crenage[lisible] != 0).mean() if lisible.any() else 0.0


def exemples(travail):
    with open(os.path.join(travail, "maitres.pkl"), "rb") as entree:
        polices = pickle.load(entree)

    # On écarte les familles sans vrai crénage (moins de 1,5 % des paires de
    # lettres), et les styles qui n'ont presque rien.
    bonnes_familles = {p["fam"] for p in polices if part_des_lettres_crenees(p) >= 0.015}
    polices = [
        p
        for p in polices
        if p["fam"] in bonnes_familles and ((p["K"] != ILLISIBLE) & (p["K"] != 0)).sum() >= 20
    ]

    hasard = np.random.default_rng(7)
    groupes = sorted({groupe(p["fam"]) for p in polices})
    pli_du_groupe = {g: int(k % NB_PLIS) for k, g in zip(hasard.permutation(len(groupes)), groupes)}

    frequences = None
    chemin_frequences = os.path.join(travail, "frequences.json")
    if os.path.exists(chemin_frequences):
        import frequences as module_frequences

        with open(chemin_frequences, encoding="utf-8") as entree:
            frequences = (module_frequences, json.load(entree))

    place = sum(
        int(((p["K"] != ILLISIBLE) & (p["K"] != 0)).sum() + PART_DES_ZEROS * 1.05 * (p["K"] == 0).sum())
        for p in polices
    ) + 10000
    X = np.lib.format.open_memmap(
        os.path.join(travail, "X.npy"), mode="w+", dtype=np.float32, shape=(place, oeil.NB_TRAITS)
    )
    y = np.zeros(place, np.float32)  # le crénage du dessinateur, en hauteurs d'x
    creux = np.zeros(place, np.float32)  # le creux de la paire, en hauteurs d'x (oeil.creux)
    poids = np.zeros(place, np.float32)
    police_de = np.zeros(place, np.int32)
    echelle = np.zeros(place, np.float32)  # pour passer des hauteurs d'x aux millièmes de cadratin
    premier = np.zeros(place, np.int16)
    second = np.zeros(place, np.int16)
    bloc_de = np.zeros(place, np.int8)
    frequence = np.ones(place, np.float32)
    n = 0
    fiches = []

    for numero, p in enumerate(polices):
        vue, crenage = p["V"], p["K"]
        nombre = len(vue["chars"])
        lisible = crenage != ILLISIBLE
        crenee = lisible & (crenage != 0)
        bloc = vue["cat"][:, None] * 4 + vue["cat"][None, :]
        table = frequences[0].table(vue["chars"], frequences[1]) if frequences else None

        debut = n
        for i in range(nombre):
            gardee = lisible[i] & ((crenage[i] != 0) | (hasard.random(nombre) < PART_DES_ZEROS))
            m = int(gardee.sum())
            if not m:
                continue
            X[n: n + m] = oeil.traits(vue, i)[gardee]
            creux[n: n + m] = oeil.creux(X[n: n + m])
            y[n: n + m] = np.clip(crenage[i][gardee] / vue["xh"], CRENAGE_MIN, CRENAGE_MAX)
            poids[n: n + m] = np.where(crenage[i][gardee] != 0, 1, 1 / PART_DES_ZEROS)
            premier[n: n + m] = i
            second[n: n + m] = np.where(gardee)[0]
            bloc_de[n: n + m] = bloc[i][gardee]
            if table is not None:
                frequence[n: n + m] = table[i][gardee]
            n += m
        police_de[debut:n] = numero
        echelle[debut:n] = vue["xh"] / p["upm"] * 1000
        # chaque police pèse autant qu'une autre (un cyrillique, deux fois plus petit, pèse moitié moins)
        poids[debut:n] *= (0.5 if p["ecr"] == "cyrillic" else 1.0) / poids[debut:n].sum()

        # Les blocs que le dessinateur a travaillés, et ses habitudes.
        crenees_par_bloc = np.array([int(crenee[bloc == b].sum()) for b in range(16)])
        paires_par_bloc = np.array([int(lisible[bloc == b].sum()) for b in range(16)])
        vu = (crenees_par_bloc >= 3) & (crenees_par_bloc >= 0.005 * paires_par_bloc)
        des_blocs_vus = vu[bloc_de[debut:n]]
        fiches.append(
            dict(
                fam=p["fam"],
                groupe=groupe(p["fam"]),
                pli=pli_du_groupe[groupe(p["fam"])],
                ecr=p["ecr"],
                poids=p["poids"],
                style=p["style"],
                upm=int(p["upm"]),
                xh=vue["xh"],
                chars="".join(vue["chars"]),
                vu=[bool(v) for v in vu],
                part=float(crenees_par_bloc[vu].sum() / max(1, paires_par_bloc[vu].sum())),
                ampleur=float(np.abs(crenage[crenee]).mean() / vue["xh"]),
                # None quand le dessinateur a créné moins de dix creux
                profondeur=le_modele.profondeur_de(y[debut:n][des_blocs_vus], creux[debut:n][des_blocs_vus]),
            )
        )
        if numero % 100 == 0:
            print(numero, "/", len(polices), flush=True)

    X.flush()
    np.savez(
        os.path.join(travail, "exemples.npz"),
        n=n,
        y=y[:n],
        creux=creux[:n],
        poids=poids[:n],
        police=police_de[:n],
        echelle=echelle[:n],
        premier=premier[:n],
        second=second[:n],
        bloc=bloc_de[:n],
        frequence=frequence[:n],
    )
    with open(os.path.join(travail, "polices.json"), "w", encoding="utf-8") as sortie:
        json.dump(fiches, sortie, ensure_ascii=False)
    print(
        f"exemples : {n} | polices : {len(polices)} | familles : {len(bonnes_familles)} | "
        f"groupes de familles : {len(groupes)} | texte courant : {'oui' if frequences else 'non'}"
    )


class Jeu:
    """Le jeu d'exemples relu depuis le dossier de travail."""

    def __init__(self, travail):
        with np.load(os.path.join(travail, "exemples.npz")) as f:
            self.n = int(f["n"])
            self.y = f["y"]
            self.creux = f["creux"]
            self.poids = f["poids"]
            self.police = f["police"]
            self.echelle = f["echelle"]
            self.premier = f["premier"]
            self.second = f["second"]
            self.bloc = f["bloc"].astype(int)
            self.frequence = f["frequence"]
        self.X = np.load(os.path.join(travail, "X.npy"), mmap_mode="r")[: self.n]
        with open(os.path.join(travail, "polices.json"), encoding="utf-8") as entree:
            self.fiches = json.load(entree)
        self.pli = np.array([f["pli"] for f in self.fiches])[self.police]
        self.part = np.array([f["part"] for f in self.fiches])
        self.ampleur = np.array([f["ampleur"] for f in self.fiches])
        # la profondeur d'une police dont le dessinateur n'a presque pas créné de creux : celle du maître médian
        mesuree = np.array([np.nan if f["profondeur"] is None else f["profondeur"] for f in self.fiches])
        self.profondeur = np.where(np.isnan(mesuree), np.nanmedian(mesuree), mesuree)
        self.echelle_du_creux = le_modele.echelle_du_creux(self.creux)
        # le dessinateur a-t-il travaillé le bloc de cette paire ?
        self.vu = np.array([f["vu"] for f in self.fiches])[self.police, self.bloc]

    def avec_habitudes(self, lignes, part=None, ampleur=None, profondeur=None):
        """Ce que reçoit une forêt pour les lignes demandées : les traits, les
        trois réglages (ceux du dessinateur de chaque police, ou bien ceux
        qu'on impose) et le creux de la paire."""
        if part is None:
            part = self.part[self.police[lignes]]
            ampleur = self.ampleur[self.police[lignes]]
            profondeur = self.profondeur[self.police[lignes]]
        else:
            part = np.full(len(lignes), part)
            ampleur = np.full(len(lignes), ampleur)
            profondeur = np.full(len(lignes), profondeur)
        return np.hstack(
            [self.X[lignes], np.column_stack([part, ampleur, profondeur, self.creux[lignes]]).astype(np.float32)]
        )

    def habitudes_medianes(self, polices):
        """Les trois réglages du maître médian parmi ces polices."""
        return tuple(float(np.median(h[polices])) for h in (self.part, self.ampleur, self.profondeur))


# ---------------------------------------------------------------------------
# Les trois forêts
# ---------------------------------------------------------------------------
def huber_en_parts_du_creux(y, poids, echelle):
    """La perte de Huber sur le crénage (en hauteurs d'x), pour une forêt qui
    répond en parts du creux : crénage = échelle × réponse de la forêt."""

    def objectif(reponse, _):
        ecart = np.clip(echelle * reponse - y, -HUBER, HUBER)
        return poids * echelle * ecart, poids * echelle * echelle

    return objectif


def entraine(X, y, poids, echelle):
    """Entraîne les trois forêts sur les lignes de X.

    `echelle` : pour chaque ligne, par combien se multiplie la réponse de
    « direct » et de « combien » (modele.echelle_du_creux)."""
    import lightgbm as lgb

    y = y.astype(np.float64)
    echelle = echelle.astype(np.float64)
    poids = poids * (len(poids) / poids.sum())  # un de moyenne : la retenue se compte en exemples
    crenee = y != 0
    lignes_de = dict(direct=slice(None), faut_il=slice(None), combien=crenee)  # combien : les seules paires crénées
    forets = {}
    for nom in le_modele.FORETS:
        lignes = lignes_de[nom]
        if nom == "faut_il":
            donnees = lgb.Dataset(X, crenee.astype(int), weight=poids, params=dict(max_bin=REGLAGES["max_bin"]))
            objectif = "binary"
        else:
            donnees = lgb.Dataset(X[lignes], y[lignes], params=dict(max_bin=REGLAGES["max_bin"]))
            objectif = huber_en_parts_du_creux(y[lignes], poids[lignes], echelle[lignes])
        forets[nom] = lgb.train({**REGLAGES, "objective": objectif}, donnees, num_boost_round=ARBRES_PAR_FORET)
    return forets


def juge(forets, X, echelle):
    """Le crénage que les trois forêts donnent à chaque ligne, en hauteurs d'x."""
    direct = forets["direct"].predict(X) * echelle
    faut_il = forets["faut_il"].predict(X)
    combien = forets["combien"].predict(X) * echelle
    return 0.5 * direct + 0.5 * faut_il * combien


# ---------------------------------------------------------------------------
# Le bilan
# ---------------------------------------------------------------------------
def comme_l_outil(valeurs):
    """Ce que l'outil écrirait : rien sous la zone morte, le reste arrondi à 5.
    `valeurs` en millièmes de cadratin."""
    return np.where(np.abs(valeurs) < ZONE_MORTE, 0, np.round(valeurs / PAS) * PAS)


def correlation(a, b, poids):
    moyenne_a = np.average(a, weights=poids)
    moyenne_b = np.average(b, weights=poids)
    variance_a = np.average((a - moyenne_a) ** 2, weights=poids)
    variance_b = np.average((b - moyenne_b) ** 2, weights=poids)
    if variance_a <= 0 or variance_b <= 0:
        return float("nan")
    return float(np.average((a - moyenne_a) * (b - moyenne_b), weights=poids) / np.sqrt(variance_a * variance_b))


def crenages_profonds(polices):
    """L'œil sait-il créner profond, et le fait-il à bon escient ?

    `polices` : pour chaque police, ce qu'a posé le dessinateur, ce qui est
    proposé (millièmes de cadratin) et le poids de chaque paire.

    Deux mesures, chaque police comptant pour une dès qu'elle a vingt paires
    dans le cas : là où le dessinateur a serré de 120 millièmes ou plus, que
    propose-t-on en moyenne ? Et là où l'on propose de serrer autant,
    qu'avait posé le dessinateur ?"""

    def moyennes(ou):
        relevees = []
        for pose, propose, poids in polices:
            profondes = ou(pose, propose)
            if profondes.sum() >= POLICE_PROFONDE:
                relevees.append(
                    (np.average(pose[profondes], weights=poids[profondes]),
                     np.average(propose[profondes], weights=poids[profondes]))
                )
        if not relevees:
            return dict(polices=0)
        return dict(
            polices=len(relevees),
            dessinateur=float(np.mean([r[0] for r in relevees])),
            propose=float(np.mean([r[1] for r in relevees])),
        )

    return dict(
        la_ou_le_dessinateur_serre=moyennes(lambda pose, propose: pose <= -PROFOND),
        la_ou_l_on_propose_de_serrer=moyennes(lambda pose, propose: propose <= -PROFOND),
    )


def bilan(jeu, lignes, propose):
    """Compare une proposition au crénage des dessinateurs.

    `propose` : des valeurs en millièmes de cadratin, telles que l'outil les
    écrirait, pour les lignes demandées. Rend un dictionnaire de mesures ;
    les erreurs sont des écarts moyens, en millièmes de cadratin.
    """
    pose = jeu.y[lignes] * jeu.echelle[lignes]
    poids = jeu.poids[lignes]
    vu = jeu.vu[lignes]
    police = jeu.police[lignes]
    erreur = np.abs(propose - pose)
    crenee = pose != 0
    poids_vu = poids * vu
    moyenne = lambda valeurs, p: float(np.average(valeurs, weights=p))  # noqa: E731

    par_police = []
    travaillees = []  # police par police, les paires des blocs que le dessinateur a travaillés
    for numero in np.unique(police):
        de_la_police = (police == numero) & vu
        if de_la_police.sum() > 50:
            par_police.append(correlation(propose[de_la_police], pose[de_la_police], poids[de_la_police]))
        travaillees.append((pose[de_la_police], propose[de_la_police], poids[de_la_police]))

    texte = poids_vu * jeu.frequence[lignes]
    return dict(
        polices=int(len(np.unique(police))),
        correlation=correlation(propose, pose, poids_vu),
        correlation_par_police=float(np.nanmedian(par_police)),
        erreur=moyenne(erreur, poids_vu),
        erreur_toutes_paires=moyenne(erreur, poids),
        erreur_paires_crenees=moyenne(erreur[crenee], poids[crenee]),
        erreur_texte_courant=moyenne(erreur, texte),
        crenees_a_tort=moyenne((propose != 0)[~crenee & vu], poids[~crenee & vu]),
        oubliees=moyenne((propose == 0)[np.abs(pose) >= 20], poids[np.abs(pose) >= 20]),
        crenages_profonds=crenages_profonds(travaillees),
    )


def affiche(nom, mesures):
    print(
        f"{nom:34s} corrélation {mesures['correlation']:.3f}, par police {mesures['correlation_par_police']:.3f}"
        f" | erreur {mesures['erreur']:5.2f} | toutes paires {mesures['erreur_toutes_paires']:5.2f}"
        f" | paires crénées {mesures['erreur_paires_crenees']:5.2f} | texte courant {mesures['erreur_texte_courant']:5.2f}"
        f" | crénées à tort {100 * mesures['crenees_a_tort']:4.1f} % | oubliées {100 * mesures['oubliees']:4.1f} %",
        flush=True,
    )
    affiche_les_profonds(mesures["crenages_profonds"])


def affiche_les_profonds(profonds):
    serre, propose = profonds["la_ou_le_dessinateur_serre"], profonds["la_ou_l_on_propose_de_serrer"]
    ligne = f"     crénages profonds (au moins {PROFOND} ‰)"
    if serre["polices"]:
        ligne += (
            f" | là où le dessinateur serre autant ({serre['polices']} polices) : il pose {serre['dessinateur']:.0f},"
            f" on propose {serre['propose']:.0f}"
        )
    if propose["polices"]:
        ligne += (
            f" | là où l'on propose de serrer autant ({propose['polices']} polices) : on propose"
            f" {propose['propose']:.0f}, il avait posé {propose['dessinateur']:.0f}"
        )
    else:
        ligne += " | nulle part on ne propose de serrer autant"
    print(ligne, flush=True)


# ---------------------------------------------------------------------------
# L'épreuve
# ---------------------------------------------------------------------------
def epreuve(travail):
    """Cinq passes. À chaque passe, un cinquième des groupes de familles est
    mis de côté ; l'œil apprend sur le reste et juge ce qu'il n'a jamais vu."""
    jeu = Jeu(travail)
    aveugle = np.zeros(jeu.n, np.float32)  # sans rien savoir du dessinateur : habitudes du maître médian
    informe = np.zeros(jeu.n, np.float32)  # en connaissant ses trois habitudes

    for pli in range(NB_PLIS):
        depart = time.time()
        apprend = np.where((jeu.pli != pli) & jeu.vu)[0]
        juge_sur = np.where(jeu.pli == pli)[0]
        polices_apprises = np.unique(jeu.police[apprend])

        forets = entraine(jeu.avec_habitudes(apprend), jeu.y[apprend], jeu.poids[apprend], jeu.echelle_du_creux[apprend])
        if pli == 0:
            # L'œil de la première passe est gardé : banc.py s'en sert pour
            # essayer l'outil entier sur des polices que cet œil n'a jamais vues.
            ecrit_le_modele(
                forets, jeu, polices_apprises, len(apprend), os.path.join(travail, "modele_passe1.npz"),
                vues_des_maitres(travail, jeu.fiches),
            )
        echelle = jeu.echelle_du_creux[juge_sur]
        informe[juge_sur] = juge(forets, jeu.avec_habitudes(juge_sur), echelle)
        aveugle[juge_sur] = juge(
            forets, jeu.avec_habitudes(juge_sur, *jeu.habitudes_medianes(polices_apprises)), echelle
        )
        affiche(
            f"passe {pli + 1}, à l'aveugle",
            bilan(jeu, juge_sur, comme_l_outil(aveugle[juge_sur] * jeu.echelle[juge_sur])),
        )
        print(f"   {round(time.time() - depart)} s", flush=True)
        np.savez(os.path.join(travail, "epreuve.npz"), aveugle=aveugle, informe=informe, passes_faites=pli + 1)
    rapport(travail, jeu)


def rapport(travail, jeu=None):
    """Le bilan de l'épreuve, d'après les réponses qu'elle a rangées."""
    jeu = jeu or Jeu(travail)
    with np.load(os.path.join(travail, "epreuve.npz")) as reponses:
        aveugle, informe = reponses["aveugle"], reponses["informe"]
        assert int(reponses["passes_faites"]) == NB_PLIS, "l'épreuve n'est pas finie"
    toutes = np.arange(jeu.n)
    resultats = dict(
        aucun_crenage=bilan(jeu, toutes, np.zeros(jeu.n)),
        oeil_a_l_aveugle=bilan(jeu, toutes, comme_l_outil(aveugle * jeu.echelle)),
        oeil_habitudes_connues=bilan(jeu, toutes, comme_l_outil(informe * jeu.echelle)),
    )
    print()
    for nom, mesures in resultats.items():
        affiche(nom, mesures)
    with open(os.path.join(travail, "epreuve.json"), "w", encoding="utf-8") as sortie:
        json.dump(resultats, sortie, ensure_ascii=False, indent=1)


# ---------------------------------------------------------------------------
# L'œil définitif
# ---------------------------------------------------------------------------
def vues_des_maitres(travail, fiches):
    """Ce que l'œil voit de chaque police du jeu (oeil.regarde), dans l'ordre des fiches."""
    with open(os.path.join(travail, "maitres.pkl"), "rb") as entree:
        vues = {(p["fam"], p["ecr"], p["poids"], p["style"]): p["V"] for p in pickle.load(entree)}
    return [vues[(f["fam"], f["ecr"], f["poids"], f["style"])] for f in fiches]


def ecrit_le_modele(forets, jeu, polices, nombre_d_exemples, sortie, vues):
    """Range les trois forêts dans un fichier que modele.py relit avec numpy seul.
    `polices` : celles sur lesquelles les forêts ont appris (leurs habitudes
    donnent l'échelle des réglages, minutie et vigueur). `vues` : ce que l'œil
    voit de chaque police du jeu ; celles des polices apprises donnent les
    bornes de ce qu'il connaît."""
    contenu = {}
    for nom, foret in forets.items():
        trait, nombre, gauche, droite, profondeur = le_modele.depuis_lightgbm(foret.model_to_string())
        contenu[nom + "_trait"] = trait
        contenu[nom + "_nombre"] = nombre
        contenu[nom + "_gauche"] = gauche
        contenu[nom + "_droite"] = droite
        contenu[nom + "_profondeur"] = profondeur

    centiles = np.arange(0, 101, 5)
    contenu["centiles_part"] = np.percentile(jeu.part[polices], centiles).astype(np.float32)
    contenu["centiles_ampleur"] = np.percentile(jeu.ampleur[polices], centiles).astype(np.float32)
    contenu["centiles_profondeur"] = np.percentile(jeu.profondeur[polices], centiles).astype(np.float32)
    contenu["infos"] = json.dumps(
        dict(
            polices=int(len(polices)),
            familles=len({jeu.fiches[p]["fam"] for p in polices}),
            exemples=int(nombre_d_exemples),
            arbres_par_foret=ARBRES_PAR_FORET,
            traits=oeil.NB_TRAITS + 4,
            connu=le_modele.ce_que_connait([vues[p] for p in polices]),
        )
    )
    np.savez_compressed(sortie, **contenu)


def final(travail):
    jeu = Jeu(travail)
    lignes = np.where(jeu.vu)[0]
    X = jeu.avec_habitudes(lignes)
    echelle = jeu.echelle_du_creux[lignes]
    forets = entraine(X, jeu.y[lignes], jeu.poids[lignes], echelle)

    sortie = os.path.join(ICI, "..", "modele.npz")
    ecrit_le_modele(forets, jeu, np.arange(len(jeu.fiches)), len(lignes), sortie, vues_des_maitres(travail, jeu.fiches))

    # Vérification : le modèle relu avec numpy seul dit-il la même chose que LightGBM ?
    relu = le_modele.Modele(sortie)
    echantillon = np.sort(np.random.default_rng(0).choice(len(lignes), 20000, replace=False))
    attendu = juge(forets, X[echantillon], echelle[echantillon])
    obtenu = np.zeros(len(echantillon))
    traits, habitudes = X[echantillon][:, : oeil.NB_TRAITS], X[echantillon][:, oeil.NB_TRAITS: oeil.NB_TRAITS + 3]
    for reglages in {tuple(float(v) for v in ligne) for ligne in habitudes}:
        memes = (habitudes == np.array(reglages, dtype=np.float32)).all(axis=1)
        obtenu[memes] = relu.juge(traits[memes], *reglages)
    ecart = float(np.abs(attendu - obtenu).max())
    print(f"modele.npz : {os.path.getsize(sortie) / 1e6:.1f} Mo | plus grand écart avec LightGBM : {ecart:.2e} hauteur d'x")
    assert ecart < 1e-5


# ---------------------------------------------------------------------------
# Les styles
# ---------------------------------------------------------------------------
# Quatre familles de maîtres, d'après deux questions : crène-t-il plus de paires
# que le maître médian ? prend-il plus de creux que lui ?
FAMILLES_DE_MAITRES = (
    # nom, plus de paires, plus de creux, ce que ça donne
    ("sobre", False, False, "peu de paires, des valeurs moyennes, peu de creux"),
    ("minutieux", True, False, "beaucoup de paires, de petites valeurs, peu de creux"),
    ("franc", False, True, "peu de paires, de grandes valeurs, du fond"),
    ("genereux", True, True, "beaucoup de paires, des valeurs moyennes, du fond"),
)
PART_DES_PROFONDS = 0.2  # « profond » : le cinquième des maîtres qui prend le plus de creux


def styles_des_maitres(jeu, polices):
    """Les styles que dessinent les habitudes de ces polices de maîtres : chacun
    est la médiane d'un groupe de maîtres, rien d'autre.

    Mesuré sur 130 polices que l'œil n'avait jamais vues, avec des styles
    tirés des 578 autres (erreur en millièmes de cadratin : sans réglage, puis
    avec le style, chez les maîtres de la famille ; enfin le style donné à
    toutes les polices, où sans réglage fait 4,74) :

      sobre      3,39 → 3,58    à tous : 4,96
      minutieux  4,65 → 4,54             4,83
      franc      3,76 → 3,54             4,77
      genereux   7,07 → 6,28             5,51
      profond    6,02 → 5,85             5,00

    Un style bien choisi fait gagner près des deux tiers de ce qu'on gagne à
    connaître les habitudes du dessinateur (4,74 → 4,50, contre 4,36) ; mal
    choisi, il fait perdre. Quatre à six familles trouvées par k-moyennes
    font pareil (4,46 à 4,53) ; huit et douze gagnent peu (4,40 et 4,42) et
    ne se disent plus en une phrase."""
    mesurees = np.array([p for p in polices if jeu.fiches[p]["profondeur"] is not None])
    habitudes = np.column_stack([jeu.part, jeu.ampleur, jeu.profondeur])[mesurees]
    part_mediane, _, creux_median = np.median(habitudes, axis=0)
    plus_de_paires = habitudes[:, 0] > part_mediane
    plus_de_creux = habitudes[:, 2] > creux_median
    nombre = len(mesurees)

    def style(nom, en_bref, groupe, lesquelles):
        part, ampleur, profondeur = (round(float(v), 3) for v in np.median(habitudes[groupe], axis=0))
        source = f"la médiane de {int(groupe.sum())} polices de maîtres sur {nombre} : {lesquelles}"
        return les_styles.Style(nom, en_bref, part, ampleur, profondeur, None, source)

    dit = {
        (False, False): "moins de paires que le maître médian, et moins de creux",
        (True, False): "plus de paires que le maître médian, et moins de creux",
        (False, True): "moins de paires que le maître médian, et plus de creux",
        (True, True): "plus de paires que le maître médian, et plus de creux",
    }
    resultat = [
        style(nom, en_bref, (plus_de_paires == paires) & (plus_de_creux == creux), dit[paires, creux])
        for nom, paires, creux, en_bref in FAMILLES_DE_MAITRES
    ]
    seuil = np.quantile(habitudes[:, 2], 1 - PART_DES_PROFONDS)
    resultat.append(
        style(
            "profond",
            "autant de paires que le maître médian, de grandes valeurs, plus de la moitié du creux",
            habitudes[:, 2] >= seuil,
            f"le cinquième qui prend le plus de creux, {100 * seuil:.0f} % et plus",
        )
    )
    return resultat


def styles(travail):
    jeu = Jeu(travail)
    for style in styles_des_maitres(jeu, np.arange(len(jeu.fiches))):
        chemin = les_styles.ecris(style, remplace=True)
        print(f"{style.nom:10s} {100 * style.part:4.1f} % des paires | ampleur {style.ampleur:.3f} | {100 * style.profondeur:2.0f} % du creux | {style.source} → {os.path.relpath(chemin)}")


if __name__ == "__main__":
    commande, dossier = sys.argv[1], sys.argv[2]
    {"exemples": exemples, "epreuve": epreuve, "rapport": rapport, "final": final, "styles": styles}[commande](dossier)
