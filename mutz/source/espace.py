#!/usr/bin/env python3
"""L'espacement et le crénage, fonte par fonte, mesurés sur l'encre qu'on voit.

L'approche d'un signe : celle d'un fût droit (a), réduite quand le côté se creuse (rond, oblique, bras ouvert).
Le crénage : on mesure le blanc entre deux signes bande par bande, on le compare au blanc entre deux fûts,
et on rapproche ce qui paraît trop loin, sans jamais laisser deux encres se toucher.

Unités : celles de la lettre (capitale = 100). Les résultats sont arrondis à l'unité de fonte.
"""
import math
import numpy as np
import shapely
import jeu
from geo import polygones

PAS = 2.0                                   # hauteur d'une bande
Y0, Y1 = -44.0, 156.0                       # de la plus basse cédille au plus haut accent
BANDES = np.arange(Y0, Y1, PAS) + PAS / 2   # le milieu de chaque bande
NB = len(BANDES)
LOIN = 400.0
PROF, CREUX = 14.0, 0.84                    # profondeur comptée au plus ; part de l'approche qu'un côté creux rend
FENETRE = 14                                # bandes sur lesquelles une encre « voit » l'autre en biais
CALCUL = ('plus', 'less', 'equal', 'greater', 'multiply', 'divide', 'minus')     # une seule chasse pour eux tous

REGLAGES = {
    # a : approche d'un fût, de chaque côté, sur l'encre visible     pet : la même, pour une petite capitale (part de a)
    # mini : le papier qui reste toujours entre deux signes           proche : ce qui reste quand le crénage a rapproché
    # serre : jusqu'où le crénage peut rapprocher                      force : la part de l'écart qu'il rattrape
    # plafond : au-delà (en fois le blanc entre deux fûts), un blanc ne compte pas plus     mot : l'espace entre deux mots
    # famille : l'écart toléré entre deux côtés d'une même famille     seuil : en dessous, un rapprochement ne vaut pas une paire
    'mutz': dict(a=5.5, pet=0.92, mini=3.8, proche=6.4, serre=22.0, force=0.9, plafond=4.0, mot=36.0),
    'waggis': dict(a=7.1, pet=0.94, mini=4.2, proche=6.5, serre=8.5, force=0.22, plafond=6.0, mot=28.0, seuil=0.5),
    'altidante': dict(a=3.95, pet=0.94, mini=5.2, proche=5.8, serre=15.0, force=0.75, plafond=4.2, mot=32.0),
    'vreneli': dict(a=11.0, pet=0.92, mini=5.0, proche=13.5, serre=16.0, force=0.70, plafond=3.0, mot=36.0, famille=5.0, seuil=4.5),
    'pingu': dict(a=7.5, pet=0.92, mini=5.5, proche=9.0, serre=11.0, force=0.70, plafond=2.6, mot=27.0),
    'globi': dict(mot=84.0),
}

# Les retouches à la main, par-dessus le calcul : {'TA': -3.0, 'L’': -2.5} en unités de lettre (négatif : on rapproche).
# Chaque clé est une paire de caractères ; la retouche vaut pour toute la famille de chacun (Ť comme T, les deux tirages).
RETOUCHES = {
    'mutz': {
        # entre deux lettres, serre ne protège rien : ces paires vont jusqu'à leur propre limite (proche, accents compris)
        'AV': -1.0, 'AW': -3.0, 'AY': -2.4, 'AÝ': -2.4, 'AT': -2.4, 'AȚ': -2.4, 'TA': -1.3, 'ȚA': -1.3,
        'YA': -4.5, 'LV': -3.3, 'LY': -2.6, 'LÝ': -2.6, 'lv': -2.1,
        # l'apostrophe droite et les accents tapés à sa place chassent peu : L'A, l'a ne se rejoignent pas par-dessus
        "L'": 1.5, "l'": 3.3, "A'": 0.6, "'A": 3.0, 'l`': 3.0, 'L`': 1.3, 'l´': 2.2,
    },
    'waggis': {
        # l'encre de la petite capitale o reste en retrait de son tracé, à droite, aux deux tirages : la lettre d'après s'éloigne
        'ob': -1.2, 'oc': -1.2, 'od': -1.2, 'of': -1.2, 'og': -1.2, 'oh': -1.2, 'ol': -1.2, 'op': -1.2, 'ou': -1.2, 'oz': -1.2,
        # de même le i (et h, m, de sa famille) ; moins là où un tirage qui ne recule pas (premier du h, second du m) serrerait trop
        'ib': -1.0, 'ic': -1.0, 'id': -1.0, 'if': -1.0, 'ig': -1.0, 'il': -1.0, 'iu': -1.0, 'ih': -0.86, 'iz': -0.57, 'ip': -0.43,
        # de même le e, dont le côté droit est ouvert ; moins devant r et z, dont un tirage avance
        'ea': -1.0, 'eb': -1.0, 'ec': -1.0, 'ed': -1.0, 'ef': -1.0, 'eg': -1.0, 'eh': -1.0, 'el': -1.0, 'eu': -1.0, 'ez': -0.86, 'ep': -0.71,
    },
    'altidante': {
        # serre arrête trop tôt les obliques et les bras ; entre deux lettres rien ne passe par-dessous : ces paires vont à leur
        # propre limite (6,2 au premier tirage, jamais moins de 5,3 pour un autre tirage ou un accent de la famille)
        'AV': -24.2, 'AW': -16.7, 'AY': -15.4, 'AT': -6.7, 'LV': -13.9, 'LW': -8.9, 'LY': -13.6, 'LT': -4.8,
        'VA': -13.4, 'WA': -8.1, 'YA': -8.6, 'PA': -9.2, 'FA': -2.1, 'FJ': -9.8, 'PJ': -20.0, 'YJ': -7.0, 'VJ': -3.5,
        'SY': -3.6, 'BY': -5.3, 'SW': -2.5, 'OY': -2.3, 'GY': -2.7,
        # les mêmes entre petites capitales
        'av': -16.8, 'aw': -12.9, 'ay': -11.5, 'at': -3.8, 'lv': -10.5, 'lw': -4.6, 'ly': -9.5, 'lt': -2.1,
        'va': -6.5, 'wa': -1.1, 'ya': -4.4, 'pa': -3.9, 'pj': -4.5, 'yj': -4.0, 'by': -2.5, 'gy': -2.4, 'ct': -1.9,
        # capitale puis petite capitale ; Va, Wa, Ya, Fa restent ouverts : le tilde de ã, sous le bras, arrête leur famille
        'Av': -17.4, 'Aw': -12.7, 'Ay': -11.8, 'At': -4.2, 'Lv': -8.5, 'Ly': -9.3, 'Lt': -1.6, 'Kt': -2.5,
        'Va': -2.8, 'Wa': -2.9, 'Ya': -4.4, 'Pa': -10.5, 'Fa': -4.1, 'Fj': -9.7, 'Pj': -16.0, 'Yj': -7.5, 'Vj': -6.0,
        'Yo': -2.9, 'Sy': -3.5, 'Po': -1.1,
        # le point et la virgule glissent sous la panse du P et le bras du Y ; P.7 et P.v gardent 6 entre les deux lettres
        'P.': -12.0, 'P,': -12.0, 'Y.': -5.0, 'Y,': -4.0,
        # l'apostrophe droite chasse peu : l'a, L'J, d'4 se rejoindraient par-dessous
        "'a": 2.5, "'A": 1.5, "'J": 2.0, "'j": 2.0, "'4": 1.5,
        # U écarte tous les fûts de 1,6 pour le seul F du premier tirage, qui avance au pied : la moitié est rendue (UF reste à 4,4)
        'UD': -0.8,
    },
    'vreneli': {
        # deux barres à la même hauteur, bout à bout, se lisent d'un seul trait : un peu plus de papier entre elles
        'TT': 2.0, 'tt': 3.0, 'FT': 2.0, '44': 2.5, '77': 1.5,
        # serre arrête ces capitales trop tôt : le pied du L passe sous la barre du T, les deux obliques de AV se suivent de plus près
        'LT': -5.0, 'LȚ': -5.0, 'AV': -3.0,
    },
    'pingu': {},
}


def profil(g):
    """Pour chaque bande : le bord gauche et le bord droit de l'encre (nan si la bande est vide)."""
    G, D = np.full(NB, np.nan), np.full(NB, np.nan)
    for q in polygones(g):
        pts = np.asarray(shapely.segmentize(q.exterior, 0.5).coords)
        i = np.floor((pts[:, 1] - Y0) / PAS).astype(int)
        ok = (i >= 0) & (i < NB)
        np.fmin.at(G, i[ok], pts[ok, 0])
        np.fmax.at(D, i[ok], pts[ok, 0])
    return G, D


def _approche(bord, zone, a, gauche):
    """L'approche d'un côté, et l'abscisse de son point le plus avancé dans la zone."""
    v = bord[zone]
    if np.isnan(v).all():
        v = bord[~np.isnan(bord)]
    ext = np.nanmin(v) if gauche else np.nanmax(v)
    creux = np.where(np.isnan(v), PROF, np.minimum(np.abs(v - ext), PROF))
    return a * (1.0 - CREUX * float(creux.mean()) / PROF), float(ext)


def _etale(v):
    """Chaque bande voit aussi ses voisines, d'autant plus loin qu'elles sont hautes ou basses (distance en équerre)."""
    out = v.copy()
    for d in range(1, FENETRE + 1):
        out[:, d:] = np.minimum(out[:, d:], v[:, :-d] + d * PAS)
        out[:, :-d] = np.minimum(out[:, :-d], v[:, d:] + d * PAS)
    return out


class Espace:
    def __init__(self, p):
        self.p, self.st, self.cle = p, p.st, p.cle
        self.r = REGLAGES[p.cle]
        self.ech = p.ECH
        self.poses = {}          # (nom, tirage) -> (décalage des formes, chasse)
        self.profils = {}        # (nom, tirage) -> (bord gauche, bord droit) du glyphe posé, forme nette
        self.encres = {}         # (nom, tirage) -> la même chose sur l'encre réelle (bord ondulé)
        self.infos = {}          # (nom, tirage) -> (hauteur de sa zone, approche de référence, sorte)
        # une écriture penchée s'espace le long de sa pente : on redresse les bords autour de la mi-hauteur
        self.biais = (BANDES - 50.0) * math.tan(math.radians(getattr(p.st, 'PENTE', 0.0)))

    def _fu(self, v):
        return round(v * self.ech) / self.ech

    # ------------------------------------------------------------------ l'espacement
    def sorte(self, nom, rec):
        if rec['sorte'] == 'vide':
            return 'vide'
        if rec['sorte'] == 'accent':
            return 'chassant' if rec['chasse'] else 'marque'
        if rec['sorte'] == 'compose' or nom in jeu.MAJ or nom in jeu.PLUS or nom in jeu.PETITES:
            return 'lettre'
        return 'chiffre' if nom in jeu.CHIFFRES else 'signe'

    def mesure(self, nom, tirage=1):
        """Où poser le glyphe et combien il chasse : (décalage des formes, chasse), en unités de lettre."""
        k = (nom, tirage)
        if k in self.poses:
            return self.poses[k]
        if nom not in CALCUL:
            return self._mesure(nom, tirage)
        for n in CALCUL:                                        # les signes de calcul : la chasse du plus large, l'encre au milieu
            self._mesure(n, 1)
        large = max(self.poses[(n, 1)][1] for n in CALCUL)
        for n in CALCUL:
            ox, chasse = self.poses[(n, 1)]
            d = self._fu((large - chasse) / 2.0)
            self.poses[(n, 1)] = (ox + d, large)
            for table in (self.profils, self.encres):
                G, D = table[(n, 1)]
                table[(n, 1)] = (G + d, D + d)
        return self.poses[k]

    def _mesure(self, nom, tirage=1):
        k = (nom, tirage)
        r, rec = self.r, self.st.pose(nom)
        sorte = self.sorte(nom, rec)
        if sorte == 'vide':
            self.poses[k] = (0.0, self._fu(r['mot']))
            return self.poses[k]
        tout = self.p.vue(self.p.formes(nom, tirage))
        G, D = profil(tout)
        Gr, Dr = G - self.biais, D - self.biais                  # redressés
        Gb, Db, haut, a = Gr, Dr, 100.0, r['a']
        if sorte == 'lettre':
            corps = rec['corps']
            haut = self.st.hauteur(corps)
            if corps != 'cap':
                a *= r['pet']
            if rec['sorte'] == 'compose':                       # l'accent ne change pas la place de la lettre
                Gb, Db = profil(self.p.vue(self.p.piece(rec['base'], corps, tirage)))
                Gb, Db = Gb - self.biais, Db - self.biais
        zone = (BANDES > 0) & (BANDES < haut) if sorte in ('lettre', 'chiffre') else ~np.isnan(G)
        b = (float(np.nanmin(Gr)), 0.0, float(np.nanmax(Dr)), 0.0)
        if self.cle == 'waggis':
            # tout le blanc à droite : le carreau de plaque d'un signe ne recouvre jamais le signe d'avant
            dr, x1 = _approche(Db, zone, a, False)
            ox = self.p.GAUCHE - b[0]
            chasse = max(ox + x1 + dr + r['a'] - self.p.GAUCHE, ox + b[2] + self.p.DROITE)
        else:
            ga, x0 = _approche(Gb, zone, a, True)
            dr, x1 = _approche(Db, zone, a, False)
            ox, chasse = ga - x0, ga + (x1 - x0) + dr
            marge = 0.35 * a
            if sorte == 'lettre' and rec['sorte'] == 'compose':  # un accent plus large que sa lettre : on lui fait de la place
                if b[0] + ox < marge - 0.01 and b[0] < x0 - 0.5:
                    plus = marge - (b[0] + ox)
                    ox, chasse = ox + plus, chasse + plus
                if b[2] + ox > chasse - marge + 0.01 and b[2] > x1 + 0.5:
                    chasse = b[2] + ox + marge
        if sorte == 'marque':                                   # sans chasse, posée au-dessus de la lettre d'avant
            ox, chasse = -(b[0] + b[2]) / 2 - self.recul(), 0.0
        ox, chasse = self._fu(ox), self._fu(chasse)
        self.poses[k] = (ox, chasse)
        self.profils[k] = (G + ox, D + ox)
        Ge, De = profil(self.p.vue_encree(nom, tirage))
        self.encres[k] = (Ge + ox, De + ox)
        self.infos[k] = (haut, a, sorte)
        return self.poses[k]

    def recul(self):
        """Une marque seule se pose au milieu d'une petite capitale moyenne."""
        return self.mesure('o')[1] / 2.0

    # ------------------------------------------------------------------ le crénage
    def crenage(self, cles):
        """Le crénage par familles. cles : les (nom, tirage) à créner.
        Renvoie (familles gauches, familles droites, {(famille gauche, famille droite): valeur en unités de lettre})."""
        r = self.r
        cles = [k for k in cles if k in self.infos and self.infos[k][2] != 'marque']
        n = len(cles)
        R, L = np.full((n, NB), LOIN), np.full((n, NB), LOIN)
        Re, Le = np.full((n, NB), LOIN), np.full((n, NB), LOIN)
        hauts, arefs, libre = np.zeros(n), np.zeros(n), np.zeros(n)
        for i, k in enumerate(cles):
            G, D = self.profils[k]
            chasse = self.poses[k][1]
            R[i] = np.where(np.isnan(D), LOIN, chasse - D)
            L[i] = np.where(np.isnan(G), LOIN, G)
            G, D = self.encres[k]
            Re[i] = np.where(np.isnan(D), LOIN, chasse - D)
            Le[i] = np.where(np.isnan(G), LOIN, G)
            hauts[i], arefs[i] = self.infos[k][0], self.infos[k][1]
            libre[i] = Re[i].min()                               # le blanc à droite du point le plus avancé
        Rs, Ls = _etale(Re), _etale(Le)                          # la sécurité se mesure sur l'encre réelle
        K = np.zeros((n, n))
        for i in range(n):
            zone = (BANDES[None, :] > 0) & (BANDES[None, :] < np.minimum(hauts[i], hauts)[:, None])
            cible = arefs[i] + arefs
            if self.cle == 'waggis':
                cible = np.full(n, 2 * r['a'] * (r['pet'] if hauts[i] < 90 else 1.0))
            blanc = R[i][None, :] + L
            vu = np.where(zone, np.minimum(blanc, (r['plafond'] * cible)[:, None]), np.nan)
            vu = np.nanmean(vu, axis=1)
            au_plus_pres = (Rs[i][None, :] + Ls).min(axis=1)
            k = np.minimum((cible - vu) * r['force'], 0.0)
            k = np.maximum(k, -r['serre'])
            k = np.maximum(k, np.minimum(0.0, r['proche'] - au_plus_pres))
            k = np.where(au_plus_pres + k < r['mini'], r['mini'] - au_plus_pres, k)
            if self.cle == 'waggis':                             # le carreau suivant ne mord pas sur ce signe, et la plaque reste fermée
                k = np.clip(k, -(libre[i] - self.p.DROITE), self.p.RECOUVRE - self.p.TIENT)
            K[i] = k
        gauche = self._familles(cles, R, hauts, arefs, r.get('famille', 1.0))
        droite = self._familles(cles, L, hauts, arefs, r.get('famille', 1.0))
        index = {k: i for i, k in enumerate(cles)}
        table = {}
        for fa, ma in gauche.items():
            ia = [index[k] for k in ma]
            for fb, mb in droite.items():
                ib = [index[k] for k in mb]
                v = float(K[np.ix_(ia, ib)].max())               # le membre le plus serré décide pour sa famille
                if v <= -r.get('seuil', 1.5) or v >= 1.0:        # un écartement de sécurité compte toujours
                    table[(fa, fb)] = int(round(v * self.ech))
        self._retouche(gauche, droite, table)
        return gauche, droite, table

    def _retouche(self, gauche, droite, table):
        """Les retouches à la main s'ajoutent au calcul, famille par famille."""
        de_g = {k: f for f, m in gauche.items() for k in m}
        de_d = {k: f for f, m in droite.items() for k in m}
        faites = set()
        for paire, dv in RETOUCHES.get(self.cle, {}).items():
            na, nb = jeu.CMAP[ord(paire[0])], jeu.CMAP[ord(paire[1])]
            for ta in (1, 2):
                for tb in (1, 2):
                    fa, fb = de_g.get((na, ta)), de_d.get((nb, tb))
                    if fa is None or fb is None or (fa, fb) in faites:
                        continue
                    faites.add((fa, fb))
                    v = table.get((fa, fb), 0) + int(round(dv * self.ech))
                    if self.cle == 'waggis':                     # la plaque doit rester fermée
                        v = min(v, int((self.p.RECOUVRE - self.p.TIENT) * self.ech))
                    if v:
                        table[(fa, fb)] = v
                    else:
                        table.pop((fa, fb), None)

    def _familles(self, cles, M, hauts, arefs, tolere=1.0):
        """Les signes qui ont le même côté (à une unité près) forment une famille."""
        fam, reps = {}, []
        for i, k in enumerate(cles):
            zone = (BANDES > -12) & (BANDES < hauts[i])
            corps = M[i][zone]
            sort = max(0.0, float(corps.min() - M[i].min()))    # ce qui dépasse hors de la zone (accent large, queue)
            place = None
            for nomf, (j, zj, cj, sj) in reps:
                if hauts[j] == hauts[i] and abs(arefs[j] - arefs[i]) < 1e-6 and abs(sj - sort) <= tolere \
                        and np.abs(np.minimum(cj, 60.0) - np.minimum(corps, 60.0)).max() <= tolere:
                    place = nomf
                    break
            if place is None:
                place = 'f%d' % len(reps)
                reps.append((place, (i, zone, corps, sort)))
                fam[place] = []
            fam[place].append(k)
        return fam
