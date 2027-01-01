"""
Le jugement de Kern Lab : de ce que l'œil voit à une valeur de crénage.

Le modèle tient dans modele.npz et se lit avec numpy seul. Il est fait de trois
forêts d'arbres de décision, entraînées sur le crénage des maîtres
(voir entrainement/) :

  direct    « de combien crénerait un maître ? »            (réponse d'un coup)
  faut_il   « un maître crénerait-il cette paire ? »        (une probabilité)
  combien   « s'il la crène, de combien ? »

Deux regards votent, à parts égales :

  crénage = ½ × direct  +  ½ × faut_il × combien

« direct » et « combien » ne répondent pas en millièmes, mais en parts du
creux. Devant une paire ordinaire, leur réponse est une hauteur d'x. Devant un
creux (la barre d'un T, le flanc d'un V, voir oeil.creux), elle est multipliée
par la taille du creux : la réponse grandit avec lui, et l'œil suit un creux
plus grand que tous ceux qu'il a vus chez les maîtres. Sans cela il plafonnait :
un arbre de décision ne dépasse jamais les valeurs qu'on lui a montrées.

Chaque forêt reçoit les 164 nombres de oeil.traits() et le creux de la paire,
plus trois réglages qui décrivent les habitudes du dessinateur qu'on veut
imiter :

  part        la part des paires qu'il crène      (un maître sur deux : entre 11 % et 31 %)
  ampleur     de combien il les crène en moyenne, en hauteurs d'x
  profondeur  la part du creux qu'il prend         (un maître sur deux : entre 26 % et 45 %)

Le résultat est en hauteurs d'x.

Une quatrième forêt ne sert que pour les paires dont l'encre se touche
(voir encre.py et entrainement/cogne.py) :

  ecarter   « ces deux signes se cognent : un maître les écarterait-il ? »

Le modèle garde aussi les bornes de ce que l'œil a vu chez les maîtres : neuf
mesures de la police entière (proportions, rythme, graisse, contraste,
empattement, pente). Une police qui en sort est jugée quand même, mais l'œil
n'a rien appris de tel : l'outil le signale (voir hors_du_connu).
"""
import json
import math
import os

import numpy as np

import oeil

FORETS = ("direct", "faut_il", "combien")
FORET_DE_CE_QUI_SE_COGNE = "ecarter"
CREUX_ORDINAIRE = 0.15  # en hauteurs d'x : jusque-là, les forêts répondent en hauteurs d'x ; au-delà, en parts du creux
CREUX_MAX = 1.0
PAIRES_POUR_LA_PROFONDEUR = 10  # en dessous, on ne dit rien de la profondeur d'un crénage
ARBRES_PAR_LOT = 32
LIGNES_PAR_LOT = 20000

# Ce que l'œil regarde d'une police entière : ses huit mesures d'ensemble
# (oeil.regarde), puis le rythme de ses capitales.
MESURES_D_UNE_POLICE = (
    "hauteur des capitales",  # en hauteurs d'x, comme les quatre suivantes
    "blanc entre deux n",
    "graisse du fût",
    "chasse du n",
    "chasse du o",
    "contraste",  # le délié du o sur son plein
    "empattement",  # de combien le n s'élargit sur la ligne de base, en hauteurs d'x
    "pente",  # en degrés
    "blanc entre deux capitales",  # ce que deux capitales droites laissent de plus que deux n, en hauteurs d'x
)


def echelle_du_creux(creux):
    """Par combien multiplier la réponse de « direct » et de « combien ».

    1 devant une paire ordinaire ou deux signes qui ne se font pas face ;
    devant un creux, sa taille comptée en creux ordinaires (2 pour un creux de
    0,3 hauteur d'x)."""
    return np.where(creux >= oeil.SANS_VIS_A_VIS, 1.0, np.clip(creux, CREUX_ORDINAIRE, CREUX_MAX) / CREUX_ORDINAIRE)


def profondeur_de(crenage, creux):
    """La part du creux que prend un dessinateur : la somme de ce qu'il a
    posé dans les creux, rapportée à la somme de ces creux.

    `crenage` et `creux` : deux tableaux de même forme, en hauteurs d'x. On ne
    regarde que les paires crénées dont le creux dépasse le creux ordinaire.
    None s'il y en a moins de dix."""
    dans_un_creux = (crenage != 0) & (creux >= CREUX_ORDINAIRE) & (creux < oeil.SANS_VIS_A_VIS)
    if dans_un_creux.sum() < PAIRES_POUR_LA_PROFONDEUR:
        return None
    return float(-crenage[dans_un_creux].sum() / creux[dans_un_creux].sum())


def mesures_d_une_police(vue):
    """Les neuf mesures d'une police (oeil.regarde), chacune sous son nom."""
    valeurs = [float(valeur) for valeur in vue["police"]]
    valeurs[7] = math.degrees(math.atan(vue["pente"]))
    valeurs.append((vue["lsb_cap"] + vue["rsb_cap"] - vue["d"]) / vue["xh"])
    return dict(zip(MESURES_D_UNE_POLICE, valeurs))


def ce_que_connait(vues):
    """Les bornes de chaque mesure parmi des polices apprises : la plus petite
    valeur et la plus grande. Au-delà, l'œil n'a rien vu."""
    mesures = [mesures_d_une_police(vue) for vue in vues]
    return {nom: (min(m[nom] for m in mesures), max(m[nom] for m in mesures)) for nom in MESURES_D_UNE_POLICE}


class Foret:
    """Une forêt d'arbres de décision, rangée dans des tableaux numpy.

    Chaque arbre occupe une ligne de `taille` cases. Pour un nœud :
      trait    le numéro du nombre qu'il regarde
      nombre   le seuil du nœud (on va à gauche si la valeur est ≤ seuil),
               ou bien la valeur de la feuille
      enfants  le nœud de gauche et le nœud de droite ; une feuille se désigne
               elle-même, si bien qu'on peut descendre `profondeur` fois sans
               se demander où l'on est
    """

    def __init__(self, trait, nombre, gauche, droite, profondeur):
        self.nb_arbres, self.taille = trait.shape
        self.profondeur = int(profondeur)
        self.trait = trait.reshape(-1).astype(np.intp)
        self.nombre = nombre.reshape(-1)
        self.enfants = np.stack([gauche.reshape(-1), droite.reshape(-1)], axis=1).reshape(-1).astype(np.intp)

    def somme(self, X):
        """La somme des feuilles atteintes par chaque ligne de X."""
        X = np.ascontiguousarray(X, dtype=np.float32)
        total = np.zeros(len(X), dtype=np.float64)
        for debut_lignes in range(0, len(X), LIGNES_PAR_LOT):
            bloc = X[debut_lignes: debut_lignes + LIGNES_PAR_LOT]
            lignes = np.arange(len(bloc))[:, None]
            somme = np.zeros(len(bloc), dtype=np.float64)
            for debut in range(0, self.nb_arbres, ARBRES_PAR_LOT):
                fin = min(debut + ARBRES_PAR_LOT, self.nb_arbres)
                base = (np.arange(debut, fin) * self.taille)[None, :]
                noeud = np.zeros((len(bloc), fin - debut), dtype=np.intp)
                for _ in range(self.profondeur):
                    case = base + noeud
                    a_droite = bloc[lignes, self.trait[case]] > self.nombre[case]
                    noeud = self.enfants[2 * case + a_droite]
                somme += self.nombre[base + noeud].sum(axis=1)
            total[debut_lignes: debut_lignes + LIGNES_PAR_LOT] = somme
        return total


class Modele:
    def __init__(self, chemin=None):
        if chemin is None:
            chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), "modele.npz")
        with np.load(chemin) as fichier:
            self.forets = {
                nom: Foret(
                    fichier[nom + "_trait"],
                    fichier[nom + "_nombre"],
                    fichier[nom + "_gauche"],
                    fichier[nom + "_droite"],
                    fichier[nom + "_profondeur"],
                )
                for nom in FORETS + (FORET_DE_CE_QUI_SE_COGNE,)
                if nom + "_trait" in fichier
            }
            # ce que font les maîtres : les centiles 0, 5, 10 … 100 de leurs trois habitudes
            self.centiles_part = fichier["centiles_part"]
            self.centiles_ampleur = fichier["centiles_ampleur"]
            self.centiles_profondeur = fichier["centiles_profondeur"]
            self.infos = json.loads(str(fichier["infos"]))
        # les bornes de ce que l'œil a vu chez les maîtres (un modèle d'avant n'en garde pas)
        self.connu = {nom: tuple(bornes) for nom, bornes in self.infos.get("connu", {}).items()}

    def habitudes(self, minutie=50.0, vigueur=50.0, profondeur=None):
        """Les trois réglages d'un maître situé à tel centile parmi les maîtres.

        minutie 50 : il crène autant de paires que le maître médian ; 90 : il
        en crène plus que neuf maîtres sur dix. vigueur : pareil pour l'ampleur.
        profondeur : pareil pour la part du creux qu'il prend ; sans elle, la
        profondeur suit la vigueur.
        """
        echelle = np.linspace(0, 100, len(self.centiles_part))
        return (
            float(np.interp(minutie, echelle, self.centiles_part)),
            float(np.interp(vigueur, echelle, self.centiles_ampleur)),
            float(np.interp(vigueur if profondeur is None else profondeur, echelle, self.centiles_profondeur)),
        )

    def rangs(self, part, ampleur, profondeur):
        """Le chemin inverse de habitudes : où ces trois habitudes placent un
        dessinateur parmi les maîtres, en centiles (minutie, vigueur, profondeur)."""
        echelle = np.linspace(0, 100, len(self.centiles_part))
        return (
            float(np.interp(part, self.centiles_part, echelle)),
            float(np.interp(ampleur, self.centiles_ampleur, echelle)),
            float(np.interp(profondeur, self.centiles_profondeur, echelle)),
        )

    def avec_habitudes(self, traits, *habitudes):
        """Les traits, suivis des réglages donnés (un par colonne)."""
        return np.concatenate(
            [traits, np.tile(np.array(habitudes, dtype=np.float32), (len(traits), 1))],
            axis=1,
        )

    def juge(self, traits, part, ampleur, profondeur):
        """Le crénage de chaque paire, en hauteurs d'x.

        `traits` : les lignes de oeil.traits() ; `part`, `ampleur`,
        `profondeur` : les habitudes à imiter.
        """
        creux = oeil.creux(traits)
        X = np.concatenate([self.avec_habitudes(traits, part, ampleur, profondeur), creux[:, None]], axis=1)
        echelle = echelle_du_creux(creux)
        direct = self.forets["direct"].somme(X) * echelle
        probabilite = 1.0 / (1.0 + np.exp(-self.forets["faut_il"].somme(X)))
        combien = self.forets["combien"].somme(X) * echelle
        return 0.5 * direct + 0.5 * probabilite * combien

    def hors_du_connu(self, vue):
        """Les mesures d'une police qui sortent de ce que l'œil a appris :
        une liste de (nom, valeur, borne basse, borne haute), vide si tout est connu."""
        mesures = mesures_d_une_police(vue)
        return [
            (nom, mesures[nom], bas, haut)
            for nom, (bas, haut) in self.connu.items()
            if nom in mesures and not bas <= mesures[nom] <= haut
        ]

    def ecarterait(self, traits, part, ampleur):
        """Pour des paires dont l'encre se touche : la probabilité qu'un maître
        les écarte. None si le modèle n'a pas appris à le dire."""
        if FORET_DE_CE_QUI_SE_COGNE not in self.forets:
            return None
        X = self.avec_habitudes(traits, part, ampleur)
        return 1.0 / (1.0 + np.exp(-self.forets[FORET_DE_CE_QUI_SE_COGNE].somme(X)))


# ---------------------------------------------------------------------------
# De LightGBM aux tableaux numpy (sert à l'entraînement seulement)
# ---------------------------------------------------------------------------
def depuis_lightgbm(texte):
    """Range en tableaux une forêt écrite par LightGBM (Booster.model_to_string()).

    Rend (trait, nombre, gauche, droite, profondeur). Les seuils sont ramenés
    au plus grand nombre de 32 bits qui ne les dépasse pas : les décisions
    restent exactement celles de LightGBM sur des données de 32 bits.
    """
    arbres = []
    for bloc in texte.split("\nTree=")[1:]:
        champs = {}
        for ligne in bloc.split("\n"):
            if "=" in ligne:
                cle, valeur = ligne.split("=", 1)
                champs[cle] = valeur
            elif ligne.strip() == "end of trees":
                break
        feuilles = int(champs["num_leaves"])
        valeurs = np.array(champs["leaf_value"].split(), dtype=np.float64)
        if feuilles == 1:
            arbres.append((np.zeros(1, int), valeurs[:1], np.zeros(1, int), np.zeros(1, int), 0))
            continue
        assert int(champs.get("num_cat", 0)) == 0, "le modèle ne doit pas avoir de traits par catégories"
        trait = np.array(champs["split_feature"].split(), dtype=int)
        seuil = np.array(champs["threshold"].split(), dtype=np.float64)
        gauche = np.array(champs["left_child"].split(), dtype=int)
        droite = np.array(champs["right_child"].split(), dtype=int)

        seuil32 = seuil.astype(np.float32)
        trop_haut = seuil32.astype(np.float64) > seuil
        seuil32[trop_haut] = np.nextafter(seuil32[trop_haut], np.float32(-np.inf))

        # numérotation : les nœuds d'abord (0 … feuilles-2), les feuilles ensuite
        interne = feuilles - 1
        vers = lambda enfant: np.where(enfant >= 0, enfant, interne + (-enfant - 1))  # noqa: E731
        moi = np.arange(interne, interne + feuilles)
        t = np.concatenate([trait, np.zeros(feuilles, int)])
        n = np.concatenate([seuil32, valeurs.astype(np.float32)])
        g = np.concatenate([vers(gauche), moi])
        d = np.concatenate([vers(droite), moi])

        profondeur = 0
        niveau = [0]
        while any(k < interne for k in niveau):
            niveau = [e for k in niveau if k < interne for e in (g[k], d[k])]
            profondeur += 1
        arbres.append((t, n, g, d, profondeur))

    taille = max(len(a[0]) for a in arbres)
    assert taille <= 256, "trop de nœuds par arbre pour les ranger sur un octet"

    def range_(k, dtype, defaut=None):
        tableau = np.zeros((len(arbres), taille), dtype=dtype)
        for i, arbre in enumerate(arbres):
            tableau[i, : len(arbre[k])] = arbre[k]
            if defaut == "soi":  # les cases vides se désignent elles-mêmes
                tableau[i, len(arbre[k]):] = np.arange(len(arbre[k]), taille)
        return tableau

    return (
        range_(0, np.uint8),
        range_(1, np.float32),
        range_(2, np.uint8, "soi"),
        range_(3, np.uint8, "soi"),
        max(a[4] for a in arbres),
    )


def moyenne_de_forets(forets):
    """Une seule forêt qui dit la moyenne de plusieurs : tous leurs arbres à la
    suite, chaque feuille divisée par le nombre de forêts.

    `forets` : des forêts rangées par depuis_lightgbm. Rend la même chose
    qu'elle : Foret(*moyenne_de_forets(…)).somme(X) est la moyenne de leurs sommes.
    """
    taille = max(trait.shape[1] for trait, *_ in forets)
    traits, nombres, gauches, droites = [], [], [], []
    for trait, nombre, gauche, droite, _ in forets:
        arbres, cases = trait.shape
        soi = np.tile(np.arange(taille, dtype=np.uint8), (arbres, 1))  # une case vide se désigne elle-même
        feuille = gauche == soi[:, :cases]  # un nœud ne se désigne jamais lui-même
        elargi = [np.zeros((arbres, taille), trait.dtype), np.zeros((arbres, taille), nombre.dtype), soi.copy(), soi.copy()]
        elargi[0][:, :cases] = trait
        elargi[1][:, :cases] = np.where(feuille, nombre / len(forets), nombre)
        elargi[2][:, :cases] = gauche
        elargi[3][:, :cases] = droite
        for liste, tableau in zip((traits, nombres, gauches, droites), elargi):
            liste.append(tableau)
    return (
        np.concatenate(traits),
        np.concatenate(nombres),
        np.concatenate(gauches),
        np.concatenate(droites),
        max(profondeur for *_, profondeur in forets),
    )
