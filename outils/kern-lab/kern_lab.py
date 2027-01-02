#!/usr/bin/env python3
"""
Kern Lab — le crénage d'une police, d'après le dessin de ses signes.

    python3 outils/kern-lab/kern_lab.py police/fonts/otf/*.otf

L'outil regarde chaque signe comme il est (oeil.py), demande à un modèle
entraîné sur le crénage de 183 familles libres ce qu'un maître aurait posé
entre deux signes (modele.py), desserre ce qu'il a trop rapproché, écarte
les signes dont l'encre se touche (encre.py), et écrit ce crénage dans la
police, à la place de l'ancien.
Seule chose qu'il garde de l'ancien : les écarts qui tenaient deux encres
séparées.

Réglages :
    --style NOM      les trois habitudes d'un coup : un des styles de styles/
                     (sobre, minutieux, franc, genereux, profond), ou le
                     fichier d'un style à soi ; --styles en montre la liste.
                     Un réglage donné en plus remplace l'habitude du style.
    --minutie 50     la part des paires crénées : 50 = comme le maître médian,
                     75 = comme un maître minutieux, 25 = comme un maître sobre
    --vigueur 50     l'ampleur des valeurs, sur la même échelle
    --profondeur 50  la part du creux qu'on prend sous la barre d'un T, contre
                     le flanc d'un V : 50 = comme le maître médian (37 % du
                     creux) ; 100 = comme le maître qui crène le plus profond.
                     Sans ce réglage, la profondeur suit la vigueur.
    --plafond 110    aucune paire n'est serrée de plus de 110 millièmes
    --comme-avant    reprend les habitudes du crénage que la police porte déjà,
                     sans jamais serrer plus que lui ni créner plus de paires
    --comme POLICE   la même chose, d'après le crénage d'une autre police :
                     une autre graisse de la même famille
    --table-rase     ne garde rien de l'ancien crénage, pas même les écarts
                     qui tenaient deux encres séparées
    --vers DOSSIER   écrit des copies dans DOSSIER au lieu de modifier sur place
    --essai          n'écrit rien : montre seulement ce qui changerait
    --sans-garde-fous
                     saute outils/something_in_the_way.py et outils/stay_away.py

Ce que l'outil ne sait pas juger, il n'y touche pas : symboles, chiffres en
exposant ou en indice, polices variables, polices à chasse fixe, écritures
liées et gothiques serrées. Le positionnement des accents (mark, mkmk) reste
tel quel.

Dans ce dépôt, ensuite, comme pour toute retouche : outils/breed.py (WOFF2,
version, zips).

Gratuit, pour tout usage, à condition de créditer : voir LICENCE.txt.
"""
import argparse
import math
import os
import shutil
import sys
import unicodedata
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from fontTools import agl
from fontTools.otlLib.builder import buildLookup, buildPairPosClassesSubtable, buildValue
from fontTools.ttLib import TTFont, TTLibError, newTable
from fontTools.ttLib.tables import otTables as ot

import fontTools.subset  # noqa: F401  (donne prune_lookups aux tables OpenType)

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import encre  # noqa: E402
import oeil  # noqa: E402
import styles  # noqa: E402
from modele import Modele, profondeur_de  # noqa: E402

ZONE_MORTE = 12  # millièmes de cadratin : en dessous, on ne crène pas
PAS = 5  # les valeurs sont arrondies à 5 millièmes
TOLERANCE_DE_FORME = 0.015  # en hauteurs d'x : deux flancs plus proches que ça sont le même flanc
IGNORE_LES_ACCENTS = 8  # drapeau OpenType « IgnoreMarks »
GARDE_CORPS = 0.5  # on ne rapproche jamais de plus de la moitié de la chasse du plus étroit des deux signes…
GARDE_CORPS_PROFOND = 0.8  # … ou de ses quatre cinquièmes, quand on imite un dessinateur profond :
PROFONDEUR_QUI_DESSERRE = (0.64, 0.78)  # du 95e au 99e centile des maîtres : de 64 % à 78 % du creux, comme l'œil le mesure
ECARTEMENT_DU_JUGEMENT = 0.15  # en hauteurs d'x : le jugement n'écarte jamais plus

# Ce qui se cogne (voir ecarte_ce_qui_se_cogne) :
SEUIL_POUR_ECARTER = 0.5  # on écarte si la forêt « ecarter » dit qu'un maître sur deux au moins le ferait
BLANC_A_RENDRE = 0.15  # en fûts à fût : le blanc que les maîtres laissent quand ils écartent…
BLANC_A_RENDRE_MAX = 25  # … sans dépasser 25 millièmes de cadratin
ECARTEMENT_MAX = 120  # millièmes : on n'écarte jamais plus
ACCENT_QUI_DEPASSE = 40  # un accent qui touche au moins 40 voisins du même côté : on le signale
# Ce que le crénage rapproche trop (voir blanc_mini_par_defaut et desserre_ce_qui_est_trop_pres).
TROP_PRES = 0.20  # en blancs entre deux n : sous ce blanc, deux signes rapprochés se gênent…
TROP_PRES_MIN = 10  # … jamais sous 10 millièmes de cadratin (stay_away.py, lui, descend à 6)…
TROP_PRES_MAX = 20  # … ni au-dessus de 20. C'est le blanc minimum d'une police, à moins qu'on en donne un autre.
POUSSIERE = 1e-6  # en unités de la police : sous cette différence, deux blancs sont le même, au reste de calcul près
TROP_TIMIDE = 0.40  # sans réglage, garder moins de cette part du rapprochement que portait la police vaut un conseil
SERRE_EXPRES = 0.15  # plus de 15 % des paires de minuscules se touchent sans crénage : c'est voulu, on n'écarte rien
LETTRES_LIEES = 0.30  # plus de 30 % : une écriture liée ou une gothique serrée, l'outil la refuse
LETTRES_SONDEES = 40  # le nombre de minuscules nues qu'on sonde pour le savoir

# Suffixes des chiffres et lettres hors ligne (exposants, indices, fractions) :
# l'œil n'en a jamais vu, il les laisse comme ils sont.
HORS_LIGNE = {"dnom", "numr", "sups", "subs", "sinf", "frac", "ordn", "superior", "inferior"}

PAIRES_TEMOINS = "AV To Ty LT r. f) ’a L’ F, Va Te P. y, Yo «A ТА Го".split()


class PasPourMoi(Exception):
    """La police sort de ce que l'outil sait traiter."""


# ---------------------------------------------------------------------------
# 1. Quels glyphes juger
# ---------------------------------------------------------------------------
def se_juge(caractere):
    """Lettres, chiffres et ponctuation : ce que l'œil a appris à regarder."""
    categorie = unicodedata.category(caractere)
    return categorie[0] in "LP" or categorie == "Nd"


def inventaire(police):
    """Les glyphes que l'œil va juger : {nom du glyphe: texte qu'il représente}.

    Ceux qui ont un code, et ceux qui n'en ont pas mais dont le nom dit ce
    qu'ils sont : « a.ss01 » est un a, « f_f_i » se lit ffi.
    """
    cmap = police.getBestCmap()
    glyphes = {}
    for code in sorted(cmap):
        if se_juge(chr(code)) and cmap[code] not in glyphes:
            glyphes[cmap[code]] = chr(code)
    codes = set(cmap.values())
    for nom in police.getGlyphOrder():
        if nom in codes:
            continue
        texte = agl.toUnicode(nom)
        suffixes = set(nom.split(".")[1:])
        if texte and all(se_juge(c) for c in texte) and not (suffixes & HORS_LIGNE):
            glyphes[nom] = texte
    return glyphes


# ---------------------------------------------------------------------------
# 2. Le crénage que la police porte déjà
# ---------------------------------------------------------------------------
def listes_du_crenage(police):
    """Les tables de crénage de la police : [(lookups, écritures qui s'en servent)].

    Le plus souvent il n'y en a qu'une. Une police qui range son crénage par
    écriture (une feature kern pour le latin, une autre pour le cyrillique) en
    a plusieurs : on les rend toutes, celles des écritures nommées d'abord,
    celle de l'écriture par défaut (« DFLT ») seule en dernier.
    """
    if "GPOS" not in police or not police["GPOS"].table.FeatureList:
        return []
    table = police["GPOS"].table
    features = table.FeatureList.FeatureRecord
    ecritures = {}
    for ecriture in table.ScriptList.ScriptRecord if table.ScriptList else []:
        langues = [ecriture.Script.DefaultLangSys] + [l.LangSys for l in ecriture.Script.LangSysRecord]
        for langue in langues:
            for index in langue.FeatureIndex if langue else []:
                if features[index].FeatureTag == "kern":
                    liste = tuple(features[index].Feature.LookupListIndex)
                    ecritures.setdefault(liste, set()).add(ecriture.ScriptTag)
    if not ecritures:  # aucune écriture ne cite le crénage : on prend les features kern comme elles viennent
        for record in features:
            if record.FeatureTag == "kern":
                ecritures.setdefault(tuple(record.Feature.LookupListIndex), set())
    return sorted(ecritures.items(), key=lambda liste: liste[1] == {"DFLT"})


def crenage_des_lookups(police, liste):
    """Le crénage que donne une liste de lookups : une matrice glyphe × glyphe,
    en unités.

    Lit les tables de paires comme un logiciel de composition : dans un lookup,
    la première sous-table qui connaît la paire l'emporte ; d'un lookup à
    l'autre, les valeurs s'ajoutent.
    """
    ordre = police.getGlyphOrder()
    numero = {nom: i for i, nom in enumerate(ordre)}
    total = np.zeros((len(ordre), len(ordre)), dtype=np.int32)

    for index in liste:
        lookup = police["GPOS"].table.LookupList.Lookup[index]
        reglee = np.zeros(total.shape, dtype=bool)
        for sous_table in lookup.SubTable:
            sous_table = getattr(sous_table, "ExtSubTable", sous_table)
            if (
                sous_table.LookupType != 2
                or sous_table.ValueFormat1 not in (0, 4)
                or sous_table.ValueFormat2 != 0
            ):
                raise PasPourMoi("le crénage de la police n'est pas fait de simples paires")
            premiers = [numero[nom] for nom in sous_table.Coverage.glyphs]

            if sous_table.Format == 1:  # une liste de paires
                for premier, paires in zip(premiers, sous_table.PairSet):
                    for paire in paires.PairValueRecord:
                        second = numero[paire.SecondGlyph]
                        if not reglee[premier, second]:
                            reglee[premier, second] = True
                            total[premier, second] += paire.Value1.XAdvance if paire.Value1 else 0
            else:  # des classes : pour un premier glyphe connu, toute paire est réglée
                classe_du_second = np.zeros(len(ordre), dtype=int)
                for nom, classe in sous_table.ClassDef2.classDefs.items():
                    classe_du_second[numero[nom]] = classe
                valeurs = np.array(
                    [
                        [c2.Value1.XAdvance if c2.Value1 else 0 for c2 in c1.Class2Record]
                        for c1 in sous_table.Class1Record
                    ]
                )
                classes_du_premier = sous_table.ClassDef1.classDefs
                for premier in premiers:
                    ligne = valeurs[classes_du_premier.get(ordre[premier], 0)][classe_du_second]
                    libre = ~reglee[premier]
                    total[premier, libre] += ligne[libre]
                    reglee[premier] = True
    return total


def ancien_crenage(police):
    """Le crénage que porte la police : une matrice glyphe × glyphe, en unités.

    Quand la police range son crénage par écriture, on réunit le tout : chaque
    paire prend la valeur de l'écriture qui la crène. Si deux écritures crènent
    la même paire autrement, l'outil ne saurait pas laquelle garder : il
    refuse. Seule l'écriture par défaut cède sans discuter aux écritures
    nommées (dans Inter, elle compte chaque table deux fois).
    """
    nombre = len(police.getGlyphOrder())
    total = np.zeros((nombre, nombre), dtype=np.int32)
    for liste, ecritures in listes_du_crenage(police):
        matrice = crenage_des_lookups(police, liste)
        desaccord = (total != 0) & (matrice != 0) & (total != matrice)
        if desaccord.any() and ecritures != {"DFLT"}:
            raise PasPourMoi("une même paire n'a pas le même crénage d'une écriture à l'autre")
        total = np.where(total != 0, total, matrice)
    return total


def blocs_travailles(crenage, casses):
    """Les blocs de casses (capitale puis minuscule, minuscule puis ponctuation…)
    que le dessinateur d'un crénage a travaillés : au moins trois paires
    crénées, et une sur deux cents. Rend le bloc de chaque paire et la liste
    des blocs travaillés."""
    bloc = casses[:, None] * 4 + casses[None, :]
    travailles = []
    for b in range(16):
        dans_le_bloc = bloc == b
        n = int((crenage[dans_le_bloc] != 0).sum())
        if n >= 3 and n >= 0.005 * dans_le_bloc.sum():
            travailles.append(b)
    return bloc, travailles


def habitudes_de(crenage, casses, hauteur_x, creux):
    """Les trois habitudes d'un crénage existant, mesurées comme chez les maîtres :
    la part des paires crénées (dans les blocs de casses qui ont été travaillés),
    l'ampleur moyenne, en hauteurs d'x, et la profondeur : la part du creux que
    le dessinateur a prise (None s'il n'a presque pas créné de creux).
    None s'il n'y a presque rien.

    `creux` : le creux de chaque paire, en hauteurs d'x (creux_des_paires)."""
    bloc, travailles = blocs_travailles(crenage, casses)
    travaillee = np.isin(bloc, travailles)
    if not travaillee.any():
        return None
    return (
        float((crenage[travaillee] != 0).mean()),
        float(np.abs(crenage[crenage != 0]).mean() / hauteur_x),
        profondeur_de(crenage[travaillee] / hauteur_x, creux[travaillee]),
    )


def plafond_de(crenage, casses, unite):
    """Jusqu'où le dessinateur d'un crénage existant a serré : pour chaque
    paire, le rapprochement le plus fort qu'il ait posé dans le même bloc de
    casses s'il a travaillé ce bloc, sinon son rapprochement le plus fort tout
    court. Arrondi vers le large, au pas de l'outil.

    Qui refait un crénage « comme avant » ne va pas plus loin (voir crene).
    Les trois habitudes ne disent pas tout d'un dessinateur : il y a celui qui
    prend une grande part des petits creux et s'arrête net à −110 sous ses T,
    et l'œil qui l'imite, lui, continue de descendre avec le creux. Sur des
    polices qu'il n'a jamais vues, l'œil qui connaît les habitudes dépasse ce
    plafond sur 12 000 paires, dans 530 polices sur 708 : l'y retenir ramène
    son erreur, sur ces paires, de 17,7 à 9,3 millièmes de cadratin."""
    bloc, travailles = blocs_travailles(crenage, casses)
    pas = PAS * unite
    vers_le_large = lambda valeur: int(np.ceil(min(0, valeur) / pas) * pas)  # noqa: E731
    plafond = np.full(crenage.shape, vers_le_large(crenage.min()) if crenage.size else 0)
    for b in travailles:
        plafond[bloc == b] = vers_le_large(crenage[bloc == b].min())
    return plafond


def quota_de(crenage, casses):
    """Combien de paires le dessinateur d'un crénage existant a crénées : le
    bloc de casses de chaque paire et, bloc par bloc, le nombre de paires
    qu'on ne dépasse pas en refaisant son crénage « comme avant ». Dans un bloc
    qu'il a travaillé, le nombre de paires qu'il y a crénées ; ailleurs, la
    part qu'il crène dans toute la police.

    La part des paires qu'on donne à l'œil est une moyenne sur toute la
    police : elle ne dit pas que ce dessinateur n'a créné que trois paires
    entre un chiffre et une capitale. Sur des polices qu'il n'a jamais vues,
    l'œil qui connaît les habitudes crène plus de paires que le dessinateur
    dans un bloc ou l'autre de 566 polices sur 708 ; s'y tenir à son compte
    ramène l'erreur de 4,22 à 4,03 millièmes de cadratin, et la part des
    paires crénées à tort de 4,0 à 2,5 %."""
    bloc, travailles = blocs_travailles(crenage, casses)
    part_partout = float((crenage != 0).mean()) if crenage.size else 0.0
    permis = {}
    for b in range(16):
        dans_le_bloc = bloc == b
        permis[b] = int((crenage[dans_le_bloc] != 0).sum()) if b in travailles else int(part_partout * dans_le_bloc.sum())
    return bloc, permis


def pas_plus_de_paires(crenage, bloc, permis):
    """Dans chaque bloc où l'on crène plus de paires que permis, remet à zéro
    les plus petites valeurs. Deux valeurs égales ont le même sort : on monte
    le seuil jusqu'à tenir dans le compte, on ne tire pas au sort."""
    crenage = crenage.copy()
    for b, nombre in permis.items():
        dans_le_bloc = bloc == b
        force = np.abs(crenage[dans_le_bloc])
        if (force > 0).sum() <= nombre:
            continue
        valeurs, effectifs = np.unique(force[force > 0], return_counts=True)
        au_moins_aussi_fortes = effectifs[::-1].cumsum()[::-1]  # le nombre de paires de force ≥ valeurs[k]
        qui_tiennent = np.where(au_moins_aussi_fortes <= nombre)[0]
        seuil = valeurs[qui_tiennent[0]] if len(qui_tiennent) else valeurs[-1] + 1
        crenage[dans_le_bloc & (np.abs(crenage) < seuil)] = 0
    return crenage


def lecon_de(crenage, casses, unite, hauteur_x, creux):
    """Ce qu'un crénage apprend à qui veut créner une autre police de la même
    main : ses trois habitudes (habitudes_de) et, bloc de casses par bloc de
    casses, jusqu'où il serre (plafond_de) et la part des paires qu'il crène
    (quota_de). Rien n'y dépend des glyphes de la police : le plafond est
    compté en crans de l'outil (PAS millièmes de cadratin), le compte en part
    des paires du bloc. Voir plafond_d_apres et quota_d_apres.

    Sur des polices de maîtres que l'œil n'a jamais vues, prendre tout cela à
    une autre police de la même famille (la police droite dont la graisse est
    la plus proche du normal) : erreur de 4,25 millièmes de cadratin, contre
    4,76 sans rien savoir et 4,13 en le relevant sur la police elle-même (127
    polices). Les habitudes seules donnent 4,46, avec le plafond 4,42, avec le
    compte de paires 4,25. D'une famille à sa voisine de nom (Alegreya et
    Alegreya Sans), en revanche, les habitudes empruntées font pire que rien :
    5,83 contre 5,20 (55 polices)."""
    bloc, travailles = blocs_travailles(crenage, casses)
    pas = PAS * unite
    cran = lambda valeur: int(np.ceil(min(0, valeur) / pas))  # noqa: E731
    return dict(
        habitudes=habitudes_de(crenage, casses, hauteur_x, creux),
        crans={b: cran(crenage[bloc == b].min()) for b in travailles},
        cran_partout=cran(crenage.min()) if crenage.size else 0,
        parts={b: float((crenage[bloc == b] != 0).mean()) for b in travailles},
        part_partout=float((crenage != 0).mean()) if crenage.size else 0.0,
    )


def plafond_d_apres(lecon, casses, unite):
    """Le plafond de plafond_de, pour une police dont on donne les casses,
    d'après la leçon d'une autre (lecon_de)."""
    bloc = casses[:, None] * 4 + casses[None, :]
    pas = PAS * unite
    plafond = np.full(bloc.shape, int(lecon["cran_partout"] * pas))
    for b, cran in lecon["crans"].items():
        plafond[bloc == b] = int(cran * pas)
    return plafond


def quota_d_apres(lecon, casses):
    """Le compte de quota_de, pour une police dont on donne les casses,
    d'après la leçon d'une autre (lecon_de) : dans un bloc que l'autre a
    travaillé, la même part des paires."""
    bloc = casses[:, None] * 4 + casses[None, :]
    permis = {}
    for b in range(16):
        taille = int((bloc == b).sum())
        permis[b] = int(round(lecon["parts"][b] * taille)) if b in lecon["parts"] else int(lecon["part_partout"] * taille)
    return bloc, permis


# ---------------------------------------------------------------------------
# 3. Le jugement, puis la mise au propre
# ---------------------------------------------------------------------------
def creux_des_paires(vue):
    """Le creux de toutes les paires de la vue, en hauteurs d'x (oeil.creux)."""
    return np.stack([oeil.creux(oeil.traits(vue, i)) for i in range(len(vue["noms"]))])


def juge(vue, modele, part, ampleur, profondeur):
    """Le crénage de toutes les paires de la vue, en unités de la police."""
    nombre = len(vue["noms"])
    crenage = np.zeros((nombre, nombre))
    par_lot = max(1, 60000 // nombre)
    for debut in range(0, nombre, par_lot):
        fin = min(debut + par_lot, nombre)
        traits = np.concatenate([oeil.traits(vue, i) for i in range(debut, fin)])
        crenage[debut:fin] = modele.juge(traits, part, ampleur, profondeur).reshape(fin - debut, nombre)
    return crenage * vue["xh"]


def memes_flancs(profils, casses, tolerance):
    """Range les glyphes en classes de même flanc : même casse, de l'encre aux
    mêmes hauteurs, et jamais plus de `tolerance` d'écart. Rend le numéro de
    classe de chaque glyphe."""
    vide = np.isnan(profils)
    plein = np.where(vide, 0.0, profils)
    chefs = []
    classe = np.zeros(len(profils), dtype=int)
    for g in range(len(profils)):
        for c, chef in enumerate(chefs):
            if (
                casses[g] == casses[chef]
                and np.array_equal(vide[g], vide[chef])
                and np.abs(plein[g] - plein[chef]).max() <= tolerance
            ):
                classe[g] = c
                break
        else:
            chefs.append(g)
            classe[g] = len(chefs) - 1
    return classe


def moyenne_par_classes(crenage, classes_des_lignes, classes_des_colonnes):
    """Chaque case prend la moyenne de son bloc (classe de ligne × classe de colonne)."""
    lignes = np.eye(classes_des_lignes.max() + 1)[classes_des_lignes]  # glyphe × classe
    colonnes = np.eye(classes_des_colonnes.max() + 1)[classes_des_colonnes]
    somme = lignes.T @ crenage @ colonnes
    effectif = np.outer(lignes.sum(axis=0), colonnes.sum(axis=0))
    return (somme / effectif)[np.ix_(classes_des_lignes, classes_des_colonnes)]


def lettres_nues(vue, textes):
    """Pour chaque glyphe, le numéro de sa lettre nue dans la vue (é → e,
    « eacute.ss01 » → « e.ss01 »), ou son propre numéro s'il n'a pas d'accent,
    si sa lettre nue manque, ou si elle n'est pas de la même casse."""
    index = {}
    for g, (nom, texte) in enumerate(zip(vue["noms"], textes)):
        index.setdefault((texte, nom.partition(".")[2]), g)
    nues = np.arange(len(textes))
    for g, (nom, texte) in enumerate(zip(vue["noms"], textes)):
        if len(texte) != 1:
            continue
        nue = unicodedata.normalize("NFD", texte)[0]
        base = index.get((nue, nom.partition(".")[2]))
        if nue != texte and base is not None and vue["cat"][base] == vue["cat"][g]:
            nues[g] = base
    return nues


def garde_corps_pour(profondeur):
    """La part de la chasse du plus étroit des deux signes qu'un rapprochement
    ne dépasse jamais, selon la profondeur qu'on imite.

    Sur des polices qu'il n'a jamais vues, quand l'œil veut rapprocher de plus
    de la moitié de cette chasse, leur dessinateur s'était arrêté en moyenne à
    la moitié : on borne là. Les dessinateurs les plus profonds, eux, vont
    plus loin, et l'œil qui les imite est plus près d'eux sans cette borne :
    on la desserre pour eux, jusqu'aux quatre cinquièmes."""
    debut, fin = PROFONDEUR_QUI_DESSERRE
    return GARDE_CORPS + (GARDE_CORPS_PROFOND - GARDE_CORPS) * float(np.clip((profondeur - debut) / (fin - debut), 0, 1))


def chiffres_tabulaires(vue):
    """Les chiffres faits pour s'aligner en colonnes : ceux qui ont la chasse
    la plus courante parmi les chiffres, s'ils sont huit au moins à l'avoir.
    Rend leurs numéros dans la vue (aucun si la police n'en a pas)."""
    chiffres = np.where(vue["cat"] == oeil.CHIFFRE)[0]
    if len(chiffres) >= 8:
        largeurs, effectifs = np.unique(vue["adv"][chiffres], return_counts=True)
        if effectifs.max() >= 8:
            return chiffres[vue["adv"][chiffres] == largeurs[effectifs.argmax()]]
    return chiffres[:0]


def met_au_propre(crenage, vue, textes, unite, garde_corps=GARDE_CORPS, plafond=None, quota=None):
    """Du jugement brut au crénage qu'on écrit.

    `textes` : ce que représente chaque glyphe (« é », « ffi »…) ; `unite` : un
    millième de cadratin, en unités de la police ; `garde_corps` : voir
    garde_corps_pour ; `plafond` : pour chaque paire, le rapprochement qu'on ne
    dépasse pas (voir plafond_de) ; `quota` : le nombre de paires qu'on ne
    dépasse pas, bloc de casses par bloc de casses (voir quota_de).
    """
    crenage = crenage.copy()
    xh = vue["xh"]
    casses = vue["cat"]
    chasses = vue["adv"]

    # Garde-corps contre un jugement aberrant : jamais plus qu'une part de la
    # chasse du plus étroit des deux signes (la moitié, sauf à imiter un
    # dessinateur profond), jamais plus de 0,15 hauteur d'x d'écartement.
    plus_etroit = np.minimum(chasses[:, None], chasses[None, :])
    crenage = np.clip(crenage, -garde_corps * plus_etroit, ECARTEMENT_DU_JUGEMENT * xh)

    # Même flanc, même crénage : o, c et e se présentent pareil à la lettre
    # qui les précède, ils reçoivent la même valeur.
    tolerance = TOLERANCE_DE_FORME * xh
    flancs_droits = memes_flancs(vue["D"], casses, tolerance)
    flancs_gauches = memes_flancs(vue["G"], casses, tolerance)
    crenage = moyenne_par_classes(crenage, flancs_droits, flancs_gauches)

    # Une lettre accentuée suit sa lettre nue, côté par côté, tant que l'accent
    # ne change rien au flanc de la lettre (é suit e ; ï et ľ gardent leur
    # propre jugement, leur accent déborde).
    for g, base in enumerate(lettres_nues(vue, textes)):
        if base == g:
            continue
        for profils, axe in ((vue["D"], 0), (vue["G"], 1)):
            encre_de_la_base = ~np.isnan(profils[base])
            ecart = np.abs(profils[g][encre_de_la_base] - profils[base][encre_de_la_base])
            if np.isnan(ecart).any() or (len(ecart) and ecart.max() > tolerance):
                continue
            if axe == 0:
                crenage[g, :] = crenage[base, :]
            else:
                crenage[:, g] = crenage[:, base]

    # Des chiffres tous de même chasse sont faits pour s'aligner en colonnes :
    # on ne crène pas entre eux. Ce zéro se pose après les moyennes : un
    # chiffre tabulaire et son pendant proportionnel ont souvent le même flanc,
    # et posé avant, il se mêlait à la moyenne de leur classe, qui en rendait
    # une part aux chiffres tabulaires et en ôtait autant aux autres.
    tabulaires = chiffres_tabulaires(vue)
    crenage[np.ix_(tabulaires, tabulaires)] = 0

    # Rien sous la zone morte, le reste arrondi.
    crenage = np.where(np.abs(crenage) < ZONE_MORTE * unite, 0, crenage)
    crenage = (np.round(crenage / (PAS * unite)) * PAS * unite).astype(int)
    if plafond is not None:
        crenage = np.maximum(crenage, plafond)
    return crenage if quota is None else pas_plus_de_paires(crenage, *quota)


# ---------------------------------------------------------------------------
# 4. Ce qui se cogne
# ---------------------------------------------------------------------------
def minuscules_qui_se_touchent(vue, textes, de_l_encre, unite):
    """La part des paires de minuscules dont l'encre se touche sans aucun crénage.

    On sonde les minuscules nues (sans accent), quarante au plus. Chez les
    maîtres (708 polices), cette part est nulle dans la plupart des polices
    et ne dépasse pas 20 % dans la plus serrée ; dans une gothique, elle
    passe 40 %, et dans une écriture liée presque tout se touche.
    """
    sondees, deja = [], set()
    for g, texte in enumerate(textes):
        if (
            vue["cat"][g] == oeil.MINUSCULE
            and len(texte) == 1
            and texte not in deja
            and not unicodedata.decomposition(texte)
        ):
            deja.add(texte)
            sondees.append(g)
    if len(sondees) < 10:
        return 0.0
    return de_l_encre.part_qui_se_touche(sondees[:LETTRES_SONDEES], encre.alerte(vue, unite))


def ecarte_ce_qui_se_cogne(crenage, vue, textes, de_l_encre, modele, part, ampleur, unite, accents=True):
    """Écarte les paires dont l'encre se touche, quand il le faut.

    Le jugement de l'œil est une moyenne de ce que font les maîtres, et sur
    ces paires les maîtres ne sont pas d'accord : devant « fh », presque tous
    laissent le crochet du f se fondre dans le h, quelques-uns écartent de
    cent millièmes. La moyenne est une demi-mesure, qui rouvre la fusion sans
    séparer les encres, et laisse « f) » ou « (j » à moitié collés. Ici la
    question est donc posée autrement, pour les seules paires dont l'encre se
    touche sans crénage (mesurée en deux dimensions, encre.py) : on y oublie
    l'écart que proposait le jugement, et l'on écarte franchement ou pas du
    tout. Deux raisons d'écarter :

      1. La forêt « ecarter » dit qu'un maître sur deux au moins le ferait.
         Elle a appris que « f) », « fT » ou « (j » s'écartent, et que « fh »
         ou « fl » se laissent : le crochet du f s'y fond dans la lettre
         suivante, c'est voulu.
      2. C'est un accent qui cogne : sans leurs accents, les deux lettres ne se
         toucheraient pas (« ľk », « ďk », « Tï »). Là on écarte toujours.
         La forêt ne suffit pas ici : les maîtres n'ont été lus qu'avec les
         accents du français, de l'allemand et de l'espagnol, elle ne sait
         rien de ľ, ď ou ī ; et sur les accents qu'elle connaît, elle a
         surtout vu des paires qui n'existent dans aucun mot (« ïY »), que
         les maîtres laissent. Or un accent posé sur la lettre voisine est
         une faute dans toutes les langues.

    Quand on écarte, on rend le blanc que les maîtres laissent en pareil cas :
    15 % du fût à fût, 25 millièmes de cadratin au plus.

    `crenage` : la matrice des signes de la vue, en unités de la police.
    `accents` faux : la règle 2 est coupée (le banc d'essai s'en sert pour
    mesurer ce que chaque règle apporte).
    Rend (le crénage corrigé, les paires écartées, la raison de n'avoir rien
    fait). Une paire écartée : (premier, second, vrai si c'est un accent).

    Une police dont les minuscules se touchent d'un bout à l'autre n'arrive
    pas jusqu'ici : crene() la refuse (voir minuscules_qui_se_touchent).
    """
    nombre = len(vue["noms"])
    cogne = encre.alerte(vue, unite)
    cible = min(BLANC_A_RENDRE * vue["d"], BLANC_A_RENDRE_MAX * unite)
    pas = PAS * unite
    crenage = crenage.copy()

    # Les demi-mesures du jugement : là où les encres se touchent sans
    # crénage, on repart de zéro. (Les garde-fous du dépôt n'écartent jamais :
    # une valeur positive, ici, vient toujours du jugement.)
    sans_crenage = np.zeros((nombre, nombre))
    for i, j in de_l_encre.qui_se_cognent(sans_crenage, cogne, parmi=(crenage > 0) & ~np.eye(nombre, dtype=bool)):
        crenage[i, j] = 0

    # Un titrage serré, des empattements qui se chevauchent : quand plus de
    # 15 % des minuscules se touchent sans crénage, c'est voulu, on n'écarte rien.
    minuscules = vue["cat"] == oeil.MINUSCULE
    if minuscules.sum() >= 10:
        entre_elles = minuscules[:, None] & minuscules[None, :]
        collees = de_l_encre.qui_se_cognent(sans_crenage, cogne, parmi=entre_elles)
        if len(collees) > SERRE_EXPRES * minuscules.sum() ** 2:
            return crenage, [], "ses minuscules se touchent souvent sans crénage : c'est voulu"

    # Deux fois le même signe : des tirets qui se suivent doivent se toucher.
    # Deux chiffres tabulaires : les écarter casserait leur colonne.
    a_regarder = ~np.eye(nombre, dtype=bool)
    tabulaires = chiffres_tabulaires(vue)
    a_regarder[np.ix_(tabulaires, tabulaires)] = False
    cognent = de_l_encre.qui_se_cognent(crenage, cogne, parmi=a_regarder)
    if not cognent:
        return crenage, [], None
    traits_de = {i: oeil.traits(vue, i) for i in sorted({i for i, _ in cognent})}
    avis = modele.ecarterait(np.array([traits_de[i][j] for i, j in cognent]), part, ampleur)
    if avis is None:
        return crenage, [], "ce modèle n'a pas appris à écarter"
    nues = lettres_nues(vue, textes)

    ecartees = []
    for (i, j), probabilite in zip(cognent, avis):
        valeur = crenage[i, j]
        un_accent = (
            accents
            and (nues[i] != i or nues[j] != j)
            and de_l_encre.blanc_sans_accents(i, j, nues[i], nues[j], valeur) >= cogne
        )
        if probabilite < SEUIL_POUR_ECARTER and not un_accent:
            continue
        essai = max(0.0, math.ceil(valeur / pas) * pas)
        while essai < ECARTEMENT_MAX * unite and de_l_encre.blanc(i, j, essai) < cible:
            essai += pas
        if int(round(essai)) > valeur:
            crenage[i, j] = int(round(essai))
            ecartees.append((i, j, bool(un_accent)))
    return crenage, ecartees, None


def blanc_entre_deux_n(vue, de_l_encre, codes):
    """Le blanc entre l'encre de deux n qui se suivent (deux H si la police
    n'a pas de n), en unités de la police : la mesure du contact des garde-fous
    du studio. C'est le plus petit blanc entre les deux dessins, empattements
    compris : il est plus étroit que le fût à fût de l'œil, pris à mi-hauteur.

    `codes` : la table des caractères de la police (code → nom du glyphe).
    Faute de n et de H parmi les signes de la vue, on rend le fût à fût.
    """
    rang = {nom: g for g, nom in enumerate(vue["noms"])}
    for lettre in "nH":
        g = rang.get(codes.get(ord(lettre)))
        if g is not None:
            return float(de_l_encre.blanc(g, g))
    return float(vue["d"])


def blanc_mini_par_defaut(blanc_des_n, unite):
    """Le blanc sous lequel deux encres rapprochées se gênent, en unités de la
    police : un cinquième du blanc entre deux n, jamais sous 10 millièmes de
    cadratin, jamais au-dessus de 20.

    C'est la mesure d'alerte de stay_away.py, le garde-fou du studio, à son
    plancher près : lui descend à 6 millièmes dans les graisses fortes, où
    deux encres presque collées passaient alors sans que rien ne les desserre.
    Le plancher à 10 vient des maîtres. Dans leurs polices grasses (moins de
    50 millièmes entre deux n), tenir 10 plutôt que 6 rapproche de ce que le
    dessinateur avait posé trois fois sur quatre ; à 12, les paires qu'on
    ajoute s'en éloignent plus souvent qu'elles ne s'en rapprochent. Les
    comptes sont au README."""
    return min(max(TROP_PRES_MIN * unite, TROP_PRES * blanc_des_n), TROP_PRES_MAX * unite)


def deja_aussi_pres(de_l_encre, i, j, valeur, blanc_mini):
    """La police tient déjà ces deux encres sous le blanc minimum, et le
    crénage n'y change rien, à une demi-unité près : un souligné qui passe
    sous le pied de la lettre, un ogonek sous sa voisine. Desserrer une telle
    paire ne lui rendrait aucun blanc."""
    sans_crenage = de_l_encre.blanc(i, j)
    return sans_crenage < blanc_mini and de_l_encre.blanc(i, j, valeur) >= sans_crenage - 0.5


def desserre_ce_qui_est_trop_pres(crenage, de_l_encre, unite, blanc_mini):
    """Desserre les paires que le crénage rapproche jusqu'à ce que leurs encres se gênent.

    Pour chaque paire rapprochée (une valeur négative) : si le blanc entre les
    deux encres passe sous le blanc minimum, on desserre, cran par cran, juste
    ce qu'il faut pour le retrouver, sans jamais demander plus que le blanc de
    la police sans crénage. On n'écarte pas : au pire, la paire revient à
    zéro, et elle y revient aussi quand il ne lui resterait qu'une valeur sous
    la zone morte. Deux encres qui se chevauchent déjà sans crénage ne bougent
    pas, c'est l'affaire de ecarte_ce_qui_se_cogne.

    Juste ce qu'il faut : l'outil revenait d'un coup au double de la mesure
    d'alerte, comme le fait stay_away.py. Une paire tombée juste sous l'alerte
    ressortait alors jusqu'à vingt millièmes plus large que sa voisine restée
    juste au-dessus. Sur des polices de maîtres que l'œil n'a jamais vues, ce
    retour au double éloignait du dessinateur plus souvent qu'il n'en
    rapprochait ; s'arrêter au blanc minimum fait un peu mieux, et ne laisse
    plus de marche.

    L'outil passe avant les garde-fous du studio. stay_away.py mesure le blanc
    de la même façon : derrière un blanc minimum au moins égal à sa mesure
    d'alerte, il ne trouve plus rien à retoucher entre deux signes jugés.

    `crenage` : la matrice des signes de la vue, en unités de la police.
    `blanc_mini` : le blanc à tenir, en unités (voir blanc_mini_par_defaut, et
    crene pour celui qu'on donne ou qu'on relève sur l'ancien crénage).
    Rend (le crénage corrigé, les paires desserrées).
    """
    pas = PAS * unite
    crenage = crenage.copy()
    desserrees = []
    blanc_mini = blanc_mini - POUSSIERE
    for i, j in de_l_encre.qui_se_frolent(crenage, blanc_mini, np.argwhere(crenage < 0)):
        valeur = float(crenage[i, j])
        if deja_aussi_pres(de_l_encre, i, j, valeur, blanc_mini):
            continue
        besoin = min(de_l_encre.blanc(i, j), blanc_mini)
        cran = math.floor(valeur / pas) + 1
        while cran < 0 and de_l_encre.blanc(i, j, int(round(cran * pas))) < besoin:
            cran += 1
        essai = int(round(cran * pas))
        crenage[i, j] = essai if essai <= -ZONE_MORTE * unite else 0
        desserrees.append((int(i), int(j)))
    return crenage, desserrees


def au_plus_pres(crenage, de_l_encre, blanc_mini):
    """Où les encres que le crénage rapproche finissent le plus près.

    Rend deux choses :
    - (le blanc, la paire) de la paire rapprochée la plus proche, parmi
      celles que le crénage rapproche vraiment ; (None, None) s'il n'y en a
      aucune ;
    - (leur nombre, le blanc, la paire) des paires rapprochées que la police
      tient déjà sous le blanc minimum sans crénage (voir deja_aussi_pres) :
      leur nombre, et la plus proche ; (0, None, None) s'il n'y en a aucune.
      desserre_ce_qui_est_trop_pres les laisse, et sans ce tri la première
      réponse parlerait d'elles : on lirait un blanc plus petit que le blanc
      minimum, sans que le crénage y soit pour rien.

    `crenage` : la matrice des signes de la vue, en unités de la police.
    `blanc_mini` : le blanc tenu, tel qu'on l'a donné à
    desserre_ce_qui_est_trop_pres.
    """
    blanc_mini = blanc_mini - POUSSIERE
    rapprochees = [(int(i), int(j)) for i, j in np.argwhere(crenage < 0)]
    deja = [
        (i, j)
        for i, j in de_l_encre.qui_se_frolent(crenage, blanc_mini, rapprochees)
        if deja_aussi_pres(de_l_encre, i, j, float(crenage[i, j]), blanc_mini)
    ]
    if not deja:
        return de_l_encre.le_plus_petit_blanc(crenage, rapprochees), (0, None, None)
    a_part = set(deja)
    le_plus_pres = de_l_encre.le_plus_petit_blanc(crenage, [paire for paire in rapprochees if paire not in a_part])
    return le_plus_pres, (len(deja), *de_l_encre.le_plus_petit_blanc(crenage, deja))


def tient_les_ecarts(crenage, avant, vue, de_l_encre, unite, blanc_mini):
    """Ce que l'ancien crénage tenait écarté ne se rapproche pas trop.

    Quand la police écartait deux signes (une valeur positive) et que le
    nouveau crénage les laisse plus près, on regarde le blanc qui reste. S'il
    passe sous le blanc minimum, on desserre la paire, cran par cran, juste ce
    qu'il faut pour le retrouver, sans jamais dépasser l'ancienne valeur ni
    demander plus de blanc qu'elle n'en donnait. Le dessinateur avait vu que
    ces deux encres se gênaient, et rien dans le jugement de l'œil ne dit le
    contraire. Sans cette règle, une police dont le crénage sert à tenir les
    lettres séparées (une gothique, un titrage très gras) ressortait soudée :
    la forêt de ce qui se cogne laisse les fusions que les maîtres laissent.

    Juste ce qu'il faut : l'outil reprenait l'ancienne valeur en entier. Entre
    une paire tombée juste sous le seuil et sa voisine restée juste au-dessus,
    il y avait alors tout l'ancien écart : le même « LA », jugé à −15 dans
    deux graisses d'une famille, ressortait à +20 dans l'une et à −15 dans
    l'autre, pour trois dixièmes de millième de blanc.

    Un seul seuil, le blanc minimum. La règle a eu le sien : un cinquième du
    fût à fût, de 6 à 20 millièmes. Dans une gothique, il dépasse le blanc
    minimum (20 contre 14 dans Toteninsel Black). Une paire que le dessinateur
    écartait, jugée entre les deux, était desserrée juste ce qu'il faut, et
    finissait à zéro ou en dessous. Au second passage, plus rien ne disait
    qu'elle avait été écartée : elle revenait à la valeur jugée, et l'outil
    passé deux fois ne rendait pas le même crénage. Sous le blanc minimum,
    les paires rapprochées sont déjà desserrées (desserre_ce_qui_est_trop_pres).

    Cette règle ne fait donc qu'écarter. Quand la paire, sans aucun crénage, a
    déjà le blanc que donnait l'ancien écart, il n'y a rien à tenir : ce qui
    reste est un rapprochement que le blanc minimum a laissé exprès (la police
    tient déjà ces deux encres aussi près). Une paire tenue ressort ainsi avec
    une valeur positive, et le passage suivant la retrouve.

    Entre deux chiffres tabulaires, on ne fabrique aucune valeur : une colonne
    ne supporte pas de crénage nouveau. L'ancien écart y est repris tel quel.

    `crenage`, `avant` : les matrices des signes de la vue, en unités de la
    police ; `blanc_mini` : le blanc minimum, en unités, tel qu'on l'a donné
    à desserre_ce_qui_est_trop_pres.
    Rend (le crénage corrigé, les paires tenues).
    """
    pas = PAS * unite
    tabulaires = set(chiffres_tabulaires(vue).tolist())
    crenage = crenage.copy()
    tenus = []
    seuil = blanc_mini - POUSSIERE
    for i, j in de_l_encre.qui_se_frolent(crenage, seuil, np.argwhere((avant > 0) & (crenage < avant))):
        ancienne = int(avant[i, j])
        valeur = float(crenage[i, j])
        besoin = min(de_l_encre.blanc(i, j, ancienne) - POUSSIERE, seuil)
        if de_l_encre.blanc(i, j, valeur) >= besoin:
            continue  # l'ancien écart ne donnait pas plus de blanc
        if valeur < 0 and de_l_encre.blanc(i, j) >= besoin:
            continue  # sans aucun crénage, la paire a déjà ce blanc : il n'y a rien à écarter
        if i in tabulaires and j in tabulaires:
            crenage[i, j] = ancienne
        else:
            cran = math.floor(valeur / pas) + 1
            while cran * pas < ancienne and de_l_encre.blanc(i, j, int(round(cran * pas))) < besoin:
                cran += 1
            essai = min(int(round(cran * pas)), ancienne)
            crenage[i, j] = 0 if -ZONE_MORTE * unite < essai < 0 else essai
        tenus.append((int(i), int(j)))
    return crenage, tenus


# ---------------------------------------------------------------------------
# 5. L'écriture dans la police
# ---------------------------------------------------------------------------
def table_de_paires(noms, crenage, casses, glyphes_de_la_police, drapeau):
    """Le crénage rangé en classes, dans un lookup OpenType.

    Les glyphes dont la ligne est la même forment une classe de premiers ;
    ceux dont la colonne est la même, une classe de seconds. Une sous-table
    par casse du premier glyphe : chacune ne cite que les seconds qui lui
    servent.
    """
    sous_tables = []
    for casse in sorted(set(casses.tolist())):
        lignes = np.where((casses == casse) & crenage.any(axis=1))[0]
        if not len(lignes):
            continue
        colonnes = np.where(crenage[lignes].any(axis=0))[0]
        bloc = crenage[np.ix_(lignes, colonnes)]

        premiers = {}
        for k, ligne in enumerate(bloc):
            premiers.setdefault(ligne.tobytes(), []).append(k)
        seconds = {}
        for k, colonne in enumerate(bloc.T):
            seconds.setdefault(colonne.tobytes(), []).append(k)

        paires = {}
        for membres_1 in premiers.values():
            classe_1 = tuple(sorted(noms[lignes[k]] for k in membres_1))
            for membres_2 in seconds.values():
                valeur = int(bloc[membres_1[0], membres_2[0]])
                if valeur:
                    classe_2 = tuple(sorted(noms[colonnes[k]] for k in membres_2))
                    paires[(classe_1, classe_2)] = (buildValue({"XAdvance": valeur}), None)
        sous_tables.append(buildPairPosClassesSubtable(paires, glyphes_de_la_police))
    return buildLookup(sous_tables, flags=drapeau) if sous_tables else None


def ecritures_de(police):
    """Les écritures à déclarer quand la police n'a pas encore de table de positionnement."""
    if "GSUB" in police and police["GSUB"].table.ScriptList:
        etiquettes = {r.ScriptTag for r in police["GSUB"].table.ScriptList.ScriptRecord}
    else:
        etiquettes = {"latn"}
        codes = police.getBestCmap()
        if any(0x0400 <= c <= 0x04FF for c in codes):
            etiquettes.add("cyrl")
        if any(0x0370 <= c <= 0x03FF for c in codes):
            etiquettes.add("grek")
    return sorted(etiquettes | {"DFLT"})


def remplace_le_crenage(police, lookup):
    """Met `lookup` à la place du crénage de la police, sans toucher au reste
    (ancres des accents, autres features). `lookup` None : la police n'a plus de crénage."""
    if "GPOS" not in police:
        if lookup is None:
            return
        # une table toute neuve : une feature kern, servie à chaque écriture
        table = ot.GPOS()
        table.Version = 0x00010000
        table.ScriptList = ot.ScriptList()
        table.ScriptList.ScriptRecord = []
        for etiquette in ecritures_de(police):
            langue = ot.DefaultLangSys()
            langue.ReqFeatureIndex = 0xFFFF
            langue.FeatureIndex = [0]
            langue.FeatureCount = 1
            langue.LookupOrder = None
            ecriture = ot.ScriptRecord()
            ecriture.ScriptTag = etiquette
            ecriture.Script = ot.Script()
            ecriture.Script.DefaultLangSys = langue
            ecriture.Script.LangSysRecord = []
            ecriture.Script.LangSysCount = 0
            table.ScriptList.ScriptRecord.append(ecriture)
        table.ScriptList.ScriptCount = len(table.ScriptList.ScriptRecord)
        feature = ot.FeatureRecord()
        feature.FeatureTag = "kern"
        feature.Feature = ot.Feature()
        feature.Feature.FeatureParams = None
        feature.Feature.LookupListIndex = [0]
        feature.Feature.LookupCount = 1
        table.FeatureList = ot.FeatureList()
        table.FeatureList.FeatureRecord = [feature]
        table.FeatureList.FeatureCount = 1
        table.LookupList = ot.LookupList()
        table.LookupList.Lookup = [lookup]
        table.LookupList.LookupCount = 1
        police["GPOS"] = newTable("GPOS")
        police["GPOS"].table = table
        return

    table = police["GPOS"].table
    features_kern = [r for r in table.FeatureList.FeatureRecord if r.FeatureTag == "kern"]
    if not features_kern:
        if lookup is None:
            return
        raise PasPourMoi("la police positionne ses accents mais n'a pas de feature kern où ranger le crénage")

    nouveaux = []
    if lookup is not None:
        table.LookupList.Lookup.append(lookup)
        table.LookupList.LookupCount = len(table.LookupList.Lookup)
        nouveaux = [table.LookupList.LookupCount - 1]
    for record in features_kern:
        record.Feature.LookupListIndex = list(nouveaux)
        record.Feature.LookupCount = len(nouveaux)
    police["GPOS"].prune_lookups()  # les anciennes tables de crénage, que plus rien ne cite, s'en vont


# ---------------------------------------------------------------------------
# 6. Une police, du début à la fin
# ---------------------------------------------------------------------------
def garde_fous_du_depot():
    """Les deux garde-fous rangés à côté, dans outils/ : [(nom, fonction)].
    Une liste vide si le dossier kern-lab a été copié sans eux."""
    sys.path.insert(0, os.path.dirname(ICI))
    try:
        import something_in_the_way as apostrophes
        import stay_away as collisions
    except ImportError:
        return []
    return [("apostrophes", apostrophes.corrige), ("collisions", collisions.corrige)]


def ouvre(chemin):
    """La police du fichier, ou PasPourMoi si l'outil ne sait pas la lire."""
    try:
        police = TTFont(chemin)
    except TTLibError as erreur:
        raise PasPourMoi(f"fichier illisible ({erreur})") from None
    if police.flavor:
        raise PasPourMoi("fichier WOFF : l'outil travaille sur l'OTF ou le TTF")
    if "fvar" in police:
        raise PasPourMoi("police variable : l'œil ne juge qu'un dessin à la fois")
    return police


def lecon_d_une_police(chemin):
    """Ce qu'apprend le crénage que porte une police (lecon_de), son nom, et
    le plus petit blanc que ce crénage laisse entre deux encres qu'il
    rapproche, en millièmes de cadratin (None s'il ne rapproche rien), avec
    le blanc entre deux n pour le rapporter à une autre graisse.
    PasPourMoi si l'outil ne sait pas la lire, ou si elle n'a presque pas de crénage."""
    police = ouvre(chemin)
    unite = police["head"].unitsPerEm / 1000
    numero = police.getReverseGlyphMap()
    glyphes = inventaire(police)
    vue = oeil.regarde(police, glyphes=[(nom, texte[0]) for nom, texte in glyphes.items()])
    juges = np.array([numero[nom] for nom in vue["noms"]], dtype=int)
    crenage = ancien_crenage(police)[np.ix_(juges, juges)]
    lecon = lecon_de(crenage, vue["cat"], unite, vue["xh"], creux_des_paires(vue))
    if lecon["habitudes"] is None:
        raise PasPourMoi(
            "elle n'a pas assez de crénage pour qu'on en relève les habitudes"
            + (" (elle porte une ancienne table kern, que l'outil ne lit pas)" if "kern" in police else "")
        )
    lecon["police"] = os.path.basename(chemin)
    de_l_encre = encre.Encre(vue, police.getGlyphSet())
    le_plus_petit, _ = de_l_encre.le_plus_petit_blanc(crenage, np.argwhere(crenage < 0))
    lecon["blanc_mini"] = None if le_plus_petit is None else float(le_plus_petit / unite)
    lecon["blanc_des_n"] = blanc_entre_deux_n(vue, de_l_encre, police.getBestCmap()) / unite
    return lecon


def blanc_mini_d_apres(lecon, blanc_des_n, unite):
    """Le blanc minimum qu'une leçon donne à une autre police, en unités de
    cette police, et d'où il vient. (None, None) si la leçon n'en porte pas.

    C'est le plus petit blanc que laisse le crénage de la police de référence,
    repris tel quel, en millièmes de cadratin ; ou rapporté au blanc entre
    deux n, si cela donne moins : une graisse plus forte a moins de blanc
    partout. Jamais plus : d'un gras à un maigre, le blanc entre deux n
    triple, et l'on ne demande pas trois fois plus de blanc sous un T.

    Sur des polices de maîtres que l'œil n'a jamais vues, le plus petit blanc
    d'une autre graisse de la famille, pris ainsi, change 25 paires de plus
    que le seul blanc par défaut, dans 8 polices sur 123 : 24 se rapprochent
    de ce que le dessinateur avait posé. Repris toujours tel
    quel : 62 paires, dont 47. Toujours rapporté au blanc entre deux n : 30
    paires, dont 27.

    `blanc_des_n` : le blanc entre deux n de la police qu'on crène, en unités.
    """
    if lecon.get("blanc_mini") is None:
        return None, None
    blanc = lecon["blanc_mini"] * unite
    d_ou = f"le plus petit que laisse {lecon['police']}"
    if lecon.get("blanc_des_n"):
        rapporte = lecon["blanc_mini"] / lecon["blanc_des_n"] * blanc_des_n
        if rapporte < blanc - POUSSIERE:
            return rapporte, d_ou + ", rapporté au blanc entre deux n"
    return blanc, d_ou


def habitudes_a_imiter(modele, minutie=None, vigueur=None, profondeur=None, style=None):
    """Les trois habitudes à donner à l'œil (part, ampleur, profondeur), et
    d'où elles viennent, en clair, pour le compte rendu.

    Sans style : les réglages, en centiles des maîtres (voir Modele.habitudes).
    Qui n'en donne pas a ceux du maître médian, et la profondeur suit la vigueur.

    Avec un style (styles.Style) : ses trois habitudes. Un réglage donné en
    plus remplace la sienne, et elle seule : la profondeur d'un style ne suit
    pas la vigueur."""
    if style is None:
        minutie = 50.0 if minutie is None else minutie
        vigueur = 50.0 if vigueur is None else vigueur
        source = f"minutie {minutie:g}, vigueur {vigueur:g}" + (f", profondeur {profondeur:g}" if profondeur is not None else "")
        return (*modele.habitudes(minutie, vigueur, profondeur), source)
    part, ampleur, fond = style.part, style.ampleur, style.profondeur
    source = f"style « {style.nom} »"
    if minutie is not None:
        part = modele.habitudes(minutie, 50.0)[0]
        source += f", minutie {minutie:g}"
    if vigueur is not None:
        ampleur = modele.habitudes(50.0, vigueur)[1]
        source += f", vigueur {vigueur:g}"
    if profondeur is not None:
        fond = modele.habitudes(50.0, 50.0, profondeur)[2]
        source += f", profondeur {profondeur:g}"
    return part, ampleur, fond, source


def plafond_donne(milliemes, forme, unite):
    """Un plafond dit à la main (« jamais plus serré que 110 millièmes de
    cadratin »), pour toutes les paires : arrondi vers le large, au pas de l'outil."""
    if not math.isfinite(milliemes):
        raise ValueError(f"le plafond vaut {milliemes}, or c'est un nombre de millièmes de cadratin")
    crans = math.ceil(-abs(milliemes) / PAS)
    return np.full(forme, int(crans * PAS * unite))


def crene(
    chemin, modele, minutie=None, vigueur=None, profondeur=None, comme_avant=False, garde_fous=True, essai=False,
    table_rase=False, style=None, plafond=None, comme=None, blanc_mini=None,
):
    """Crène une police sur place. Rend un compte rendu (dictionnaire).

    `minutie`, `vigueur`, `profondeur` : les habitudes à imiter, en centiles
    des maîtres ; `style` : un style (styles.Style), qui les donne toutes les
    trois d'un coup (voir habitudes_a_imiter).

    `comme` : la leçon d'une autre police (lecon_d_une_police), une autre
    graisse de la même famille : on reprend ses habitudes, sans jamais serrer
    plus qu'elle, ni créner plus de paires, ni laisser moins de blanc entre
    deux encres. `comme_avant` fait la même chose avec le crénage que la
    police porte déjà.

    `plafond` : on ne serre jamais plus que ça, en millièmes de cadratin (110
    ou −110, c'est pareil). Il passe avant celui du style, s'il en a un. Il
    tient pour les paires que l'outil juge ; une paire où entre un signe qu'il
    ne juge pas garde sa valeur d'avant.

    `blanc_mini` : le plus petit blanc qu'un rapprochement peut laisser entre
    deux encres, en millièmes de cadratin. Sans ce réglage, c'est un cinquième
    du blanc entre deux n, de 10 à 20 millièmes (blanc_mini_par_defaut) ; avec
    `comme_avant` ou `comme`, c'est le plus petit blanc que laisse le crénage
    qu'on imite, s'il est plus grand. Une paire qui passerait dessous est
    desserrée juste ce qu'il faut pour le tenir (voir
    desserre_ce_qui_est_trop_pres).

    `table_rase` : ne garde rien de l'ancien crénage, pas même les écarts qui
    tenaient deux encres séparées (voir tient_les_ecarts). Le banc d'essai s'en
    sert : il crène des copies qui portent le crénage de leur maître, et sans
    table rase l'outil reprendrait une partie de la réponse qu'on lui demande.
    """
    if blanc_mini is not None and not (math.isfinite(blanc_mini) and blanc_mini >= 0):
        raise ValueError(f"le blanc minimum vaut {blanc_mini}, or c'est un nombre de millièmes de cadratin, zéro ou plus")
    police = ouvre(chemin)
    if "kern" in police:
        raise PasPourMoi("la police porte une ancienne table kern, que l'outil ne sait pas réécrire")
    unite = police["head"].unitsPerEm / 1000
    ordre = police.getGlyphOrder()
    numero = {nom: i for i, nom in enumerate(ordre)}

    glyphes = inventaire(police)
    vue = oeil.regarde(police, glyphes=[(nom, texte[0]) for nom, texte in glyphes.items()])
    chasses = vue["adv"][vue["cat"] != oeil.AUTRE]  # celles des lettres et des chiffres
    if len(chasses) and (chasses == np.median(chasses)).mean() > 0.9:
        raise PasPourMoi("police à chasse fixe : ses signes doivent rester en colonnes, on ne la crène pas")
    textes = [glyphes[nom] for nom in vue["noms"]]
    juges = np.array([numero[nom] for nom in vue["noms"]])
    de_l_encre = encre.Encre(vue, police.getGlyphSet())
    if minuscules_qui_se_touchent(vue, textes, de_l_encre, unite) > LETTRES_LIEES:
        raise PasPourMoi(
            "ses minuscules se touchent d'un bout à l'autre sans aucun crénage (écriture liée, gothique serrée) : "
            "l'œil n'a jamais appris ce genre de dessin"
        )

    ancien = ancien_crenage(police)
    avant = ancien[np.ix_(juges, juges)]

    # Sans aucun réglage, sur une police qui portait déjà son crénage, le
    # compte rendu dira si l'on en a perdu l'essentiel (voir le bilan, plus bas).
    sans_reglage = (
        style is None and comme is None and not comme_avant and not table_rase
        and all(reglage is None for reglage in (minutie, vigueur, profondeur, plafond, blanc_mini))
    )

    # Les habitudes à imiter.
    part, ampleur, profondeur, source = habitudes_a_imiter(modele, minutie, vigueur, profondeur, style)
    limite = quota = relevees = None
    if comme_avant or comme is not None:
        relevees = comme["habitudes"] if comme is not None else habitudes_de(avant, vue["cat"], vue["xh"], creux_des_paires(vue))
        if relevees is None:
            source += " (la police n'a pas assez de crénage pour en relever les habitudes)"
        else:
            part, ampleur = relevees[:2]
            source = f"celles de {comme['police']}" if comme is not None else "celles du crénage d'avant"
            if relevees[2] is None:
                source += " (sauf la profondeur : il ne crène presque aucun creux)"
            else:
                profondeur = relevees[2]
            # … et jamais plus serré que lui, ni plus de paires, type de paire par type de paire.
            if comme is not None:
                limite = plafond_d_apres(comme, vue["cat"], unite)
                quota = quota_d_apres(comme, vue["cat"])
            else:
                limite = plafond_de(avant, vue["cat"], unite)
                quota = quota_de(avant, vue["cat"])
    # Le plafond dit à la main, ou sinon celui du style : il s'ajoute à celui de l'ancien crénage.
    a_la_main = plafond if plafond is not None else (style.plafond if style is not None else None)
    if a_la_main is not None:
        fixe = plafond_donne(a_la_main, avant.shape, unite)
        limite = fixe if limite is None else np.maximum(limite, fixe)

    jugement = juge(vue, modele, part, ampleur, profondeur)
    apres = met_au_propre(jugement, vue, textes, unite, garde_corps_pour(profondeur), limite, quota)

    # Le nouveau crénage : celui de l'œil pour les glyphes qu'il juge ; l'ancien,
    # tel quel, pour toute paire où entre un glyphe qu'il ne juge pas.
    nouveau = ancien.copy()
    nouveau[np.ix_(juges, juges)] = apres
    casses = np.full(len(ordre), -1)
    casses[juges] = vue["cat"]

    anciens_lookups = {index for liste, _ in listes_du_crenage(police) for index in liste}
    ignore_les_accents = "GPOS" in police and (
        any(police["GPOS"].table.LookupList.Lookup[i].LookupFlag & IGNORE_LES_ACCENTS for i in anciens_lookups)
        or any(r.FeatureTag == "mark" for r in police["GPOS"].table.FeatureList.FeatureRecord)
    )

    def range_dans_la_police(une_police, matrice):
        """Écrit la matrice de crénage (glyphe × glyphe) dans une seule table de
        la police, puis relit ce qui vient d'être écrit : ce doit être la matrice."""
        concernes = np.where(matrice.any(axis=1) | matrice.any(axis=0))[0]
        lookup = table_de_paires(
            [ordre[g] for g in concernes],
            matrice[np.ix_(concernes, concernes)],
            casses[concernes],
            une_police.getReverseGlyphMap(),
            IGNORE_LES_ACCENTS if ignore_les_accents else 0,
        )
        remplace_le_crenage(une_police, lookup)
        if not np.array_equal(ancien_crenage(une_police), matrice):
            raise PasPourMoi("le crénage écrit ne se relit pas à l'identique")
        return lookup

    avec_code = set(police.getBestCmap().values())
    compte_rendu = dict(
        police=os.path.basename(chemin),
        glyphes_juges=len(juges),
        dont_sans_code=sum(1 for nom in vue["noms"] if nom not in avec_code),
        habitudes=f"{source} : {100 * part:.0f} % des paires, ampleur {ampleur:.3f}, {100 * profondeur:.0f} % du creux",
        imite=(part, ampleur, profondeur),
        paires_avant=int((avant != 0).sum()),
        gardees_telles_quelles=int((nouveau != 0).sum() - (apres != 0).sum()),
        temoins={},
        garde_fous=[],
        accents_qui_depassent=[],
        hors_du_connu=modele.hors_du_connu(vue),
    )
    if limite is not None:
        sans_limite = met_au_propre(jugement, vue, textes, unite, garde_corps_pour(profondeur))
        compte_rendu["retenues_au_plafond"] = (int((sans_limite < limite).sum()), int(round(limite.min() / unite)))
        if a_la_main is not None:
            compte_rendu["plafond_donne"] = int(round(fixe.min() / unite))
        if comme is not None:
            compte_rendu["reference"] = comme["police"]
        if quota is not None:
            compte_rendu["laissees_a_zero_par_le_quota"] = int((np.maximum(sans_limite, limite) != 0).sum() - (apres != 0).sum())
    angle, angle_declare = (math.degrees(math.atan(p)) for p in (vue["pente"], vue["pente_declaree"]))
    if abs(angle - angle_declare) > 1:
        compte_rendu["pente"] = f"{angle:.1f}° mesurés sur le dessin (le fichier déclare {angle_declare:.1f}°)"

    def note(final):
        """Le bilan du crénage `final` : combien de paires, et quelques paires
        connues, avant et après, en millièmes de cadratin."""
        entre_juges = final[np.ix_(juges, juges)]
        compte_rendu["paires_apres"] = int((entre_juges != 0).sum())
        compte_rendu["part_apres"] = float((entre_juges != 0).mean())
        compte_rendu["plus_serre"] = int(round(min(0, entre_juges.min()) / unite)) if entre_juges.size else 0
        (blanc, paire), (nombre, blanc_deja, paire_deja) = au_plus_pres(entre_juges, de_l_encre, a_tenir)
        if paire is not None:
            compte_rendu["au_plus_pres"] = (float(blanc / unite), textes[paire[0]], textes[paire[1]])
        if nombre:
            compte_rendu["deja_sous_le_blanc"] = (
                nombre, float(blanc_deja / unite), textes[paire_deja[0]], textes[paire_deja[1]]
            )
        # Ce qui reste du rapprochement que portait la police. Sans réglage,
        # l'outil crène comme le maître médian : un titrage créné plus ample en
        # ressort timide, et le compte rendu le dit. Sur 130 polices de maîtres
        # que l'œil n'a jamais vues : quand le réglage par défaut garde moins
        # de 40 % du rapprochement de leur dessinateur (27 polices), reprendre
        # ses habitudes ramène l'erreur de 7,2 à 5,9 millièmes de cadratin, le
        # style genereux à 6,1, le style profond à 6,6. Quand il en garde
        # davantage (103 polices), ces deux styles font pire que lui (5,4 et
        # 4,6 contre 4,0) : là, on ne conseille rien.
        d_avant = -np.minimum(avant, 0).sum()
        if d_avant > 0:
            gardee = float(-np.minimum(entre_juges, 0).sum() / d_avant)
            compte_rendu["rapprochement_garde"] = gardee
            if (
                sans_reglage
                and gardee < TROP_TIMIDE
                and habitudes_de(avant, vue["cat"], vue["xh"], creux_des_paires(vue)) is not None
            ):
                compte_rendu["conseil"] = (
                    f"ce réglage ne garde que {100 * gardee:.0f} % du rapprochement que portait la police. "
                    "Pour retrouver la main de l'ancien crénage : --comme-avant. "
                    "Pour un crénage plus ample sans le suivre : --style genereux ou --style profond (--styles les décrit)."
                )
        cmap = police.getBestCmap()
        for paire in PAIRES_TEMOINS:
            if all(ord(c) in cmap for c in paire):
                i, j = numero[cmap[ord(paire[0])]], numero[cmap[ord(paire[1])]]
                compte_rendu["temoins"][paire] = (int(round(ancien[i, j] / unite)), int(round(final[i, j] / unite)))

    def ecarte(matrice):
        """Écarte, dans la matrice de crénage de la police, les paires de
        signes jugés qui se cognent, et le note au compte rendu."""
        entre_juges, ecartees, raison = ecarte_ce_qui_se_cogne(
            matrice[np.ix_(juges, juges)], vue, textes, de_l_encre, modele, part, ampleur, unite
        )
        matrice = matrice.copy()
        matrice[np.ix_(juges, juges)] = entre_juges
        if raison:
            compte_rendu["ecartees"] = f"aucune ({raison})"
            return matrice
        accents = sum(1 for _, _, un_accent in ecartees if un_accent)
        compte_rendu["ecartees"] = f"{len(ecartees)}, dont {accents} à cause d'un accent" if ecartees else "aucune"
        # Un accent plus large que sa lettre touche presque tous ses voisins,
        # même sans crénage. L'outil les écarte un par un, mais c'est l'approche
        # de la lettre qu'il faudrait élargir : on le signale.
        alerte = encre.alerte(vue, unite)
        nues = lettres_nues(vue, textes)
        for cote, titre in ((0, "qui le suivent"), (1, "qui le précèdent")):
            compte = {}
            for paire in ecartees:
                g = paire[cote]
                if paire[2] and nues[g] != g and de_l_encre.blanc(paire[0], paire[1]) < alerte:
                    compte[g] = compte.get(g, 0) + 1
            for g, n in sorted(compte.items(), key=lambda c: -c[1]):
                if n >= ACCENT_QUI_DEPASSE:
                    compte_rendu["accents_qui_depassent"].append(f"« {textes[g]} » touche {n} des signes {titre}")
        return matrice

    # Le blanc minimum : aucun rapprochement ne laisse moins de blanc entre
    # deux encres. Qui refait un crénage « comme avant » ne va pas plus près
    # que lui : ses habitudes et son plafond ne disent pas qu'il s'arrêtait à
    # trente millièmes du contact. Sur des polices de maîtres que l'œil n'a
    # jamais vues, tenir le plus petit blanc de leur dessinateur plutôt que le
    # seul blanc par défaut change 21 paires, dans 9 polices sur 130 : 20 se
    # rapprochent de ce qu'il avait posé. Avec la leçon d'une autre police,
    # voir blanc_mini_d_apres.
    blanc_des_n = blanc_entre_deux_n(vue, de_l_encre, police.getBestCmap())
    tenu = blanc_mini_par_defaut(blanc_des_n, unite)
    d_ou = f"un cinquième du blanc entre deux n, de {TROP_PRES_MIN} à {TROP_PRES_MAX} millièmes"
    d_un_crenage = False
    if blanc_mini is not None:
        tenu, d_ou = blanc_mini * unite, "demandé"
    elif relevees is not None:
        if comme is not None:
            le_plus_petit, celui_de = blanc_mini_d_apres(comme, blanc_des_n, unite)
        else:
            le_plus_petit, _ = de_l_encre.le_plus_petit_blanc(avant, np.argwhere(avant < 0))
            celui_de = "le plus petit que laissait l'ancien crénage"
        if le_plus_petit is not None and le_plus_petit > tenu:
            tenu, d_ou, d_un_crenage = le_plus_petit, celui_de, True
    compte_rendu["blanc_mini"] = (float(tenu / unite), d_ou)
    # Aucune paire ne reste pile sur le blanc minimum : on le tient d'un rien
    # plus haut. Le garde-fou du studio, stay_away.py, compare sans tolérance.
    # Une paire à 20 de blanc, mesurée 19,999999999999996 pour un reste de
    # calcul, il la voit sous son alerte de 20 et la renvoie d'un coup au
    # double : la marche revenait par là. Elle est donc desserrée d'un cran de
    # plus. Une exception : quand le blanc minimum est le plus petit blanc
    # d'un crénage qu'on imite, la paire qui le tenait peut le tenir encore.
    a_tenir = tenu if d_un_crenage else tenu + 2 * POUSSIERE

    def desserre(matrice):
        """Desserre, entre signes jugés, ce que le crénage rapproche trop, et
        le note au compte rendu."""
        entre_juges, desserrees = desserre_ce_qui_est_trop_pres(
            matrice[np.ix_(juges, juges)], de_l_encre, unite, a_tenir
        )
        compte_rendu["desserrees"] = len(desserrees)
        compte_rendu["desserrees_sans_code"] = sum(
            1 for i, j in desserrees if vue["noms"][i] not in avec_code or vue["noms"][j] not in avec_code
        )
        if not desserrees:
            return matrice
        matrice = matrice.copy()
        matrice[np.ix_(juges, juges)] = entre_juges
        return matrice

    def tient(matrice):
        """Desserre juste ce qu'il faut les paires que la police tenait
        écartées et que le nouveau crénage laisserait se rapprocher trop."""
        if table_rase:
            return matrice
        entre_juges, tenus = tient_les_ecarts(matrice[np.ix_(juges, juges)], avant, vue, de_l_encre, unite, a_tenir)
        compte_rendu["ecarts_tenus"] = len(tenus)
        if not tenus:
            return matrice
        matrice = matrice.copy()
        matrice[np.ix_(juges, juges)] = entre_juges
        return matrice

    # Le blanc minimum se tient tout de suite, avant les garde-fous du studio :
    # eux desserrent d'un coup jusqu'au double de leur mesure d'alerte.
    nouveau = desserre(nouveau)
    if essai:
        note(tient(ecarte(nouveau)))
        compte_rendu["garde_fous"].append("pas passés : en essai, rien n'est écrit")
        return compte_rendu

    definitif = nouveau
    gardes = garde_fous_du_depot() if garde_fous else []
    if garde_fous and not gardes:
        compte_rendu["garde_fous"].append("introuvables : outils/something_in_the_way.py et outils/stay_away.py ne sont pas à côté")
    if gardes and nouveau.any():
        # Les deux garde-fous du dépôt travaillent sur le fichier : on écrit
        # d'abord ce que l'œil a jugé. Ils mesurent l'encre en deux dimensions
        # et desserrent ce que le crénage a trop rapproché : autour des
        # apostrophes pour l'un ; pour l'autre, ce qui passe sous sa mesure
        # d'alerte, et il n'en reste plus entre deux signes jugés.
        range_dans_la_police(police, nouveau)
        police.save(chemin)
        for nom, garde in gardes:
            try:
                resultat = garde(chemin)
                retouches = resultat[0] if nom == "apostrophes" else resultat[2]
                compte_rendu["garde_fous"].append(f"{nom} : {retouches} paires desserrées")
            except Exception as erreur:  # un garde-fou qui ne sait pas lire la police ne bloque pas le reste
                compte_rendu["garde_fous"].append(f"{nom} : pas passé ({erreur!r})"[:120])
        # Ils ajoutent leurs retouches dans des tables à part : on relit le tout.
        police = TTFont(chemin)
        definitif = ancien_crenage(police)
        # Ils desserrent à l'unité près. Ce qu'ils ont retouché entre deux
        # signes jugés est remis au propre comme le reste, sans jamais
        # resserrer : rien sous la zone morte, et un arrondi vers le large.
        entre_juges = np.zeros(definitif.shape, dtype=bool)
        entre_juges[np.ix_(juges, juges)] = True
        # Les garde-fous regardent toute la police. L'outil ne répond que des
        # signes qu'il juge : une retouche qui touche un autre signe est défaite.
        ailleurs = (definitif != nouveau) & ~entre_juges
        if ailleurs.any():
            definitif[ailleurs] = nouveau[ailleurs]
            compte_rendu["garde_fous"].append(
                f"retouches défaites : {int(ailleurs.sum())} (elles touchaient des signes que l'outil ne juge pas)"
            )
        retouche = (definitif != nouveau) & entre_juges
        valeurs = definitif[retouche].astype(float)
        pas = PAS * unite
        valeurs = np.where((valeurs < 0) & (valeurs > -ZONE_MORTE * unite), 0, np.ceil(valeurs / pas) * pas)
        definitif[retouche] = np.round(valeurs).astype(int)

    # Dernières retouches, puis tout le crénage dans une seule table.
    definitif = tient(ecarte(definitif))
    range_dans_la_police(police, definitif)
    police.save(chemin)
    note(definitif)
    compte_rendu["octets"] = os.path.getsize(chemin)
    return compte_rendu


def une_police(tache):
    chemin, reglages = tache
    with open(chemin, "rb") as fichier:
        avant = fichier.read()
    try:
        return crene(chemin, Modele(), **reglages)
    except BaseException as raison:
        # quoi qu'il soit arrivé en route, le fichier retrouve son état de départ
        with open(chemin, "rb") as fichier:
            touche = fichier.read() != avant
        if touche:
            with open(chemin, "wb") as fichier:
                fichier.write(avant)
        if isinstance(raison, (PasPourMoi, ValueError)):
            return dict(police=os.path.basename(chemin), refus=str(raison))
        raise


def mesure_en_clair(nom, valeur, bas, haut):
    """Une mesure sortie de ce que l'œil connaît, avec les bornes des maîtres :
    écrite assez finement pour qu'on la distingue de la borne qu'elle passe."""
    unite = "°" if nom == "pente" else ""
    for decimales in range(1 if nom == "pente" else 2, 5):
        la_mesure, du_plus_petit, au_plus_grand = (f"{nombre:.{decimales}f}" for nombre in (valeur, bas, haut))
        if la_mesure not in (du_plus_petit, au_plus_grand):
            break
    return f"{nom} {la_mesure}{unite} (chez les maîtres : de {du_plus_petit}{unite} à {au_plus_grand}{unite})"


def affiche(compte_rendu):
    if "refus" in compte_rendu:
        print(f"{compte_rendu['police']} : laissée telle quelle ({compte_rendu['refus']})", flush=True)
        return
    r = compte_rendu
    print(f"{r['police']}")
    print(f"  glyphes jugés : {r['glyphes_juges']} (dont {r['dont_sans_code']} sans code)")
    if "pente" in r:
        print(f"  pente : {r['pente']}")
    if r["hors_du_connu"]:
        mesures = [mesure_en_clair(*mesure) for mesure in r["hors_du_connu"]]
        print(f"  hors de ce que l'œil a appris : {' ; '.join(mesures)}. Résultat à relire de près.")
    print(f"  habitudes imitées : {r['habitudes']}")
    print(
        f"  paires crénées : {r['paires_avant']} avant, {r['paires_apres']} après "
        f"({100 * r['part_apres']:.1f} % des paires jugées)"
        + (f", plus {r['gardees_telles_quelles']} gardées telles quelles" if r["gardees_telles_quelles"] else "")
    )
    if "plafond_donne" in r:
        print(f"  plafond : jamais plus serré que {r['plafond_donne']}")
    if r.get("retenues_au_plafond", (0, 0))[0]:
        nombre, plus_serre = r["retenues_au_plafond"]
        if r.get("plafond_donne") == plus_serre:
            print(f"  retenues au plafond : {nombre} paires")
        elif "reference" in r:
            print(f"  jamais plus serré que {r['reference']} : {nombre} paires retenues (son crénage ne descend pas sous {plus_serre})")
        else:
            print(f"  jamais plus serré qu'avant : {nombre} paires retenues (l'ancien crénage ne descendait pas sous {plus_serre})")
    if r.get("laissees_a_zero_par_le_quota"):
        if "reference" in r:
            print(
                f"  jamais plus de paires que {r['reference']} : {r['laissees_a_zero_par_le_quota']} petites valeurs laissées à zéro "
                "(son crénage ne crène pas autant de paires de cette sorte)"
            )
        else:
            print(
                f"  jamais plus de paires qu'avant : {r['laissees_a_zero_par_le_quota']} petites valeurs laissées à zéro "
                "(l'ancien crénage ne crénait pas autant de paires de cette sorte)"
            )
    if r["temoins"]:
        print("  avant → après : " + "  ".join(f"{p} {a} → {b}" for p, (a, b) in r["temoins"].items()))
    if r.get("plus_serre"):
        print(f"  la paire la plus serrée : {r['plus_serre']}")
    if "blanc_mini" in r:
        blanc, d_ou = r["blanc_mini"]
        print(f"  blanc minimum : {blanc:.0f} millièmes de cadratin entre deux encres rapprochées ({d_ou})")
    if r.get("desserrees"):
        variantes = r.get("desserrees_sans_code", 0)
        print(
            f"  paires desserrées pour tenir ce blanc : {r['desserrees']}"
            + (f", dont {variantes} avec une variante de dessin, sans code" if variantes else "")
        )
    for ligne in r["garde_fous"]:
        print("  garde-fous, " + ligne)
    if "ecartees" in r:
        print(f"  paires écartées parce qu'elles se cognaient : {r['ecartees']}")
    if r.get("ecarts_tenus"):
        un = r["ecarts_tenus"] == 1
        print(
            f"  écarts de l'ancien crénage tenus : {r['ecarts_tenus']} paire{'' if un else 's'} "
            f"(desserrée{'' if un else 's'} juste ce qu'il faut : sans ça, {'ses' if un else 'leurs'} encres se rapprochaient trop)"
        )
    if "au_plus_pres" in r:
        blanc, premier, second = r["au_plus_pres"]
        print(f"  au plus près : {blanc:.0f} millièmes de blanc, entre « {premier} » et « {second} »")
    if "deja_sous_le_blanc" in r:
        nombre, blanc, premier, second = r["deja_sous_le_blanc"]
        une = nombre == 1
        print(
            f"  déjà sous ce blanc sans crénage : {nombre} paire{'' if une else 's'} rapprochée{'' if une else 's'} "
            f"({'' if une else 'au plus près, '}{blanc:.0f} millièmes entre « {premier} » et « {second} ») ; "
            f"le crénage ne change pas {'son' if une else 'leur'} blanc"
        )
    for ligne in r["accents_qui_depassent"]:
        print(f"  accent qui dépasse : {ligne}, même sans crénage. L'outil les écarte un par un ; élargir son approche le ferait d'un coup.")
    if "conseil" in r:
        print(f"  conseil : {r['conseil']}")
    if "octets" in r:
        print(f"  fichier : {r['octets'] / 1000:.0f} ko", flush=True)


def affiche_les_styles():
    """La liste des styles, avec ce que chacun demande à l'œil."""
    connus = styles.connus()
    if not connus:
        print(f"aucun style dans {styles.DOSSIER}")
        return
    largeur = max(len(style.nom) for style in connus)
    for style in connus:
        plafond = f", jamais plus serré que {style.plafond:g}" if style.plafond is not None else ""
        print(f"{style.nom:{largeur}}  {style.en_bref}")
        print(
            f"{'':{largeur}}  {100 * style.part:.0f} % des paires, ampleur {style.ampleur:.3f}, "
            f"{100 * style.profondeur:.0f} % du creux{plafond}"
        )
        if style.source:
            print(f"{'':{largeur}}  ({style.source})")
    print()
    print("Sans style, l'outil crène comme le maître médian. Pour fabriquer le sien : nouveau_style.py.")


def principal():
    lecteur = argparse.ArgumentParser(description="Kern Lab : le crénage d'après le dessin des signes.")
    lecteur.add_argument("polices", nargs="*", help="fichiers OTF ou TTF")
    lecteur.add_argument("--style", metavar="NOM", help="les trois habitudes d'un coup : le nom d'un style, ou son fichier (voir --styles)")
    lecteur.add_argument("--styles", action="store_true", help="montre les styles connus et s'arrête là")
    lecteur.add_argument("--minutie", type=float, default=None, help="part des paires crénées, en centile des maîtres (50)")
    lecteur.add_argument("--vigueur", type=float, default=None, help="ampleur des valeurs, en centile des maîtres (50)")
    lecteur.add_argument(
        "--profondeur", type=float, default=None,
        help="part du creux qu'on prend sous un T, contre un V, en centile des maîtres (sans ce réglage : comme --vigueur)",
    )
    lecteur.add_argument(
        "--plafond", type=float, default=None, metavar="MILLIEMES",
        help="on ne serre jamais plus que ça, en millièmes de cadratin (110 : aucune paire sous −110)",
    )
    lecteur.add_argument(
        "--blanc-mini", type=float, default=None, metavar="MILLIEMES",
        help="le plus petit blanc qu'un rapprochement peut laisser entre deux encres, en millièmes de cadratin "
        f"(sans ce réglage : un cinquième du blanc entre deux n, de {TROP_PRES_MIN} à {TROP_PRES_MAX})",
    )
    lecteur.add_argument(
        "--comme-avant", action="store_true",
        help="reprend les habitudes du crénage existant, sans jamais serrer plus que lui, "
        "ni créner plus de paires, ni laisser moins de blanc entre deux encres",
    )
    lecteur.add_argument(
        "--comme", metavar="POLICE",
        help="reprend les habitudes du crénage d'une autre police (une autre graisse de la famille), "
        "sans jamais serrer plus qu'elle, ni créner plus de paires, ni laisser moins de blanc entre deux encres",
    )
    lecteur.add_argument("--table-rase", action="store_true", help="ne garde rien de l'ancien crénage, pas même ses écarts")
    lecteur.add_argument("--vers", metavar="DOSSIER", help="écrit des copies dans ce dossier")
    lecteur.add_argument("--essai", action="store_true", help="n'écrit rien")
    lecteur.add_argument("--sans-garde-fous", action="store_true")
    choix = lecteur.parse_args()

    if choix.styles:
        try:
            affiche_les_styles()
        except ValueError as refus:
            lecteur.error(str(refus))
        return
    if not choix.polices:
        lecteur.error("il faut au moins une police (ou --styles, pour voir les styles)")
    if choix.plafond is not None and not math.isfinite(choix.plafond):
        lecteur.error("--plafond attend un nombre de millièmes de cadratin (110 : aucune paire sous −110)")
    if choix.blanc_mini is not None and not (math.isfinite(choix.blanc_mini) and choix.blanc_mini >= 0):
        lecteur.error("--blanc-mini attend un nombre de millièmes de cadratin, zéro ou plus")
    sources = [nom for nom, donnee in (("--style", choix.style), ("--comme", choix.comme), ("--comme-avant", choix.comme_avant)) if donnee]
    if len(sources) > 1:
        lecteur.error(f"{' et '.join(sources)} ne vont pas ensemble : il faut choisir d'où viennent les habitudes")
    style = None
    if choix.style:
        try:
            style = styles.lis(choix.style)
        except ValueError as refus:
            lecteur.error(str(refus))

    chemins = choix.polices
    for chemin in chemins + ([choix.comme] if choix.comme else []):
        if not os.path.isfile(chemin):
            lecteur.error(f"{chemin} : ce fichier n'existe pas")
    lecon = None
    if choix.comme:
        try:
            lecon = lecon_d_une_police(choix.comme)
        except (PasPourMoi, ValueError) as refus:
            lecteur.error(f"{os.path.basename(choix.comme)} ne peut pas servir de référence : {refus}")
        # La référence elle-même, si elle est dans le lot (Famille-*.otf), reste comme elle est.
        reference = os.path.realpath(choix.comme)
        for chemin in chemins:
            if os.path.realpath(chemin) == reference:
                print(f"{os.path.basename(chemin)} : c'est la police de référence, on n'y touche pas", flush=True)
        chemins = [chemin for chemin in chemins if os.path.realpath(chemin) != reference]
        if not chemins:
            lecteur.error("il ne reste rien à créner : la seule police donnée est la référence")
    fichiers = [os.path.realpath(chemin) if not choix.vers else os.path.basename(chemin) for chemin in chemins]
    if len(set(fichiers)) != len(fichiers):
        lecteur.error("la même police est donnée deux fois" + (" (même nom de fichier : avec --vers, l'une écraserait l'autre)" if choix.vers else ""))
    if choix.vers and not choix.essai:
        os.makedirs(choix.vers, exist_ok=True)
        copies = []
        for chemin in chemins:
            copies.append(os.path.join(choix.vers, os.path.basename(chemin)))
            shutil.copyfile(chemin, copies[-1])
        chemins = copies

    reglages = dict(
        minutie=choix.minutie,
        vigueur=choix.vigueur,
        profondeur=choix.profondeur,
        comme_avant=choix.comme_avant,
        table_rase=choix.table_rase,
        garde_fous=not choix.sans_garde_fous,
        essai=choix.essai,
        style=style,
        plafond=choix.plafond,
        comme=lecon,
        blanc_mini=choix.blanc_mini,
    )
    taches = [(chemin, reglages) for chemin in chemins]
    with ProcessPoolExecutor(min(len(taches), os.cpu_count() or 1)) as fils:
        for compte_rendu in fils.map(une_police, taches):
            affiche(compte_rendu)


if __name__ == "__main__":
    principal()
