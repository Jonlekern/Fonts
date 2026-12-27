"""L'espacement et le crénage sur mesure.

La règle de la gothique : le blanc entre deux lettres vaut le blanc dans les lettres. On mesure ce blanc bande par bande, à la hauteur des
minuscules, en plafonnant les trous. Un crénage n'est accepté que si les deux encres gardent leur air, aux trois positions du curseur.
"""
import math
import numpy as np
import shapely
from shapely.geometry import Polygon
import contour

PAS, Y0, Y1 = 10.0, -280.0, 980.0
YB = np.arange(Y0, Y1, PAS) + PAS / 2; NB = len(YB)
LOIN = 900.0
BLANC, PLAFOND = 76.0, 150.0                      # le blanc moyen entre deux lettres ; au-delà du plafond, un trou ne compte pas plus
AIR = 25.0                                         # le papier qui reste toujours entre deux encres
MOT = 222                                          # l'espace entre deux mots

# les retouches à l'œil : (gauche, droite, millièmes) ; un nom de groupe, ou une lettre
GROUPES = {'crosse': 'A B D F I J P S X'.split(), 'trompe': 'H K L M N R U V W Y'.split(), 'fut': 'b h i k l m n p r u'.split(), 'rond': 'a c d e g o q'.split(),
           'point': ['period', 'comma', 'ellipsis'], 'chiffre': 'zero one two three four five six seven eight nine'.split(), 'apo': ['quoteright', 'quotesingle', 'quotedblright']}
RETOUCHES = [('chiffre', 'point', 14), ('point', 'chiffre', 34), ('r', 'crosse', 12), ('rond', 'crosse', 10), ('fut', 'crosse', 8), ('r', 'rond', -10), ('t', 'rond', -22), ('fut', 'rond', -10), ('rond', 'rond', -10), ('s', 'rond', -22), ('s', 'fut', -18), ('s', 't', -24), ('fut', 's', -18), ('rond', 's', -20), ('t', 'fut', -12), ('t', 't', -14), ('fut', 't', -8), ('rond', 't', -10), ('f', 'rond', -10), ('longs', 'rond', -8),
             ('f', 'fut', 8), ('longs', 'fut', 8), ('l', 'l', 6), ('i', 'i', 6), ('h', 'point', 14), ('y', 'point', 12), ('r', 'point', -16)]
FIXES = {'space': MOT}
POINTS = ('period', 'comma', 'colon', 'semicolon', 'ellipsis', 'exclam', 'question')
COTES = {'period': 30, 'comma': 30, 'colon': 34, 'semicolon': 34, 'ellipsis': 34, 'periodcentered': 40, 'exclam': 44, 'question': 40, 'exclamdown': 44, 'questiondown': 40, 'quotesingle': 34, 'quotedbl': 34,
         'quoteleft': 26, 'quoteright': 26, 'quotedblleft': 26, 'quotedblright': 26, 'quotesinglbase': 26, 'quotedblbase': 26, 'endash': 24, 'emdash': 24, 'underscore': 0, 'slash': 16, 'backslash': 16,
         'parenleft': (40, 26), 'parenright': (26, 40), 'bracketleft': (48, 24), 'bracketright': (24, 48), 'braceleft': (36, 24), 'braceright': (24, 36)}
CALCUL = ('plus', 'minus', 'multiply', 'divide', 'equal', 'less', 'greater', 'asciitilde')


def bords(rings):
    """Le bord gauche et le bord droit de l'encre, bande par bande."""
    G, D = np.full(NB, np.nan), np.full(NB, np.nan)
    for r in rings:
        p = np.asarray(shapely.segmentize(Polygon(r).exterior, 3.0).coords)
        i = np.floor((p[:, 1] - Y0) / PAS).astype(int); ok = (i >= 0) & (i < NB)
        np.fmin.at(G, i[ok], p[ok, 0]); np.fmax.at(D, i[ok], p[ok, 0])
    return G, D


def etale(v):
    """Chaque bande voit aussi ses voisines, d'autant plus loin qu'elles sont hautes ou basses."""
    out = v.copy()
    for d in range(1, 12):
        out[..., d:] = np.minimum(out[..., d:], v[..., :-d] + d * PAS * .8); out[..., :-d] = np.minimum(out[..., :-d], v[..., d:] + d * PAS * .8)
    return out


class Espace:
    """encre : nom -> [contours à chaque position]. hauteur : nom -> 'min' | 'cap' | 'sig'."""
    def __init__(self, encre, sorte, corps):
        self.encre, self.sorte, self.corps = encre, sorte, corps
        self.B = {n: [bords(r) for r in e] for n, e in encre.items()}
        self.fut = (np.where((YB > -14) & (YB < 480), -43.0, np.nan), np.where((YB > -14) & (YB < 480), 43.0, np.nan))
        self.pose = {}
        for n in encre: self._pose(n)

    def _zone(self, a, b):
        return (YB > -10) & (YB < (660 if a == b == 'cap' else 490))

    def _ecart(self, D, G, zone, blanc=BLANC):
        """De combien avancer la lettre de droite pour que le blanc moyen soit le bon."""
        d, g = D[zone], G[zone]
        da = np.nanmax(d) if not np.isnan(d).all() else np.nanmax(D); gb = np.nanmin(g) if not np.isnan(g).all() else np.nanmin(G)
        d = np.where(np.isnan(d), da - PLAFOND, d); g = np.where(np.isnan(g), gb + PLAFOND, g)
        lo, hi = da - gb - 260, da - gb + 320
        for _ in range(22):
            mi = (lo + hi) / 2
            if np.minimum(PLAFOND, g + mi - d).mean() < blanc: lo = mi
            else: hi = mi
        return hi

    def _pose(self, n):
        """L'approche de gauche et de droite : celles qui font le bon blanc à côté d'un fût."""
        G, D = self.B[n][0]
        if n in COTES or self.sorte[n] == 'sig':
            c = COTES.get(n, 40); a, b = c if isinstance(c, tuple) else (c, c)
            x0, x1 = np.nanmin(G), np.nanmax(D); self.pose[n] = (a - x0, x1 - x0 + a + b); return
        z = self._zone('min', 'min')
        a = self._ecart(self.fut[1], G, z) - 43 - BLANC / 2; b = self._ecart(D, self.fut[0], z) - 43 - BLANC / 2
        self.pose[n] = (a, a + b)                                 # décalage du dessin, chasse
        x0, x1 = np.nanmin(G), np.nanmax(D)
        x0 = min(np.nanmin(g) for g, _ in self.B[n]); g0 = 6 if self.sorte[n] == 'deb' else -22
        if self.sorte[n] in ('cap', 'deb') and '.sob' not in n and a + x0 < g0: self.pose[n] = (g0 - x0, b + g0 - x0)      # la crosse d'une capitale ne mange pas l'espace qui la précède

    def ajuste(self, n, ref):
        """n prend la place de sa lettre porteuse ; si son accent dépasse, il gagne juste ce qu'il faut."""
        ox, ch = self.pose[ref]; G, D = self.B[n][0]; Gr, Dr = self.B[ref][0]
        g, d = np.nanmin(G) + ox, ch - ox - np.nanmax(D)
        gr, dr = np.nanmin(Gr) + ox, ch - ox - np.nanmax(Dr)
        plus = max(0.0, min(0.0, gr) - g + (4 if g < gr else 0)) if g < 0 else 0.0
        moins = max(0.0, min(0.0, dr) - d + (4 if d < dr else 0)) if d < 0 else 0.0
        self.pose[n] = (ox + plus, ch + plus + moins)

    def _airs(self, noms):
        """Le papier à droite et à gauche de l'encre de chaque glyphe, bande par bande, à chaque position."""
        K = len(self.B[noms[0]]); R = np.full((K, len(noms), NB), LOIN); L = R.copy()
        for i, m in enumerate(noms):
            ox, ch = round(self.pose[m][0]), round(self.pose[m][1])
            for k in range(K):
                G, D = self.B[m][k]
                R[k, i] = np.where(np.isnan(D), LOIN, ch - ox - D); L[k, i] = np.where(np.isnan(G), LOIN, G + ox)
        return R, L

    def accents(self, noms, valeur, serre=18.0, but=24):
        """Les paires où un accent toucherait son voisin malgré le crénage des lettres : (a, b) -> la valeur qui leur rend de l'air."""
        noms = list(noms); R, L = self._airs(noms); Re = etale(R); ex = {}
        for i, a in enumerate(noms):
            pres = (Re[:, i][:, None, :] + L).min(axis=(0, 2))
            for j in np.flatnonzero(pres < 260):
                b = noms[j]
                if self.corps[a] == a and self.corps[b] == b: continue
                v = valeur(a, b)
                if pres[j] + v < serre: ex[a, b] = int(math.ceil(v + but - pres[j] - v))
        return ex

    def mots(self, noms):
        """L'espace entre deux mots se resserre quand une boucle ou un drapeau passe dedans : on lui rend la place mangée."""
        G, D = {}, {}
        for n in noms:
            if self.sorte[n] == 'sig': continue
            ox, ch = self.pose[n]
            g = min(np.nanmin(b[0]) for b in self.B[n]) + ox; d = max(np.nanmax(b[1]) for b in self.B[n]) + ox - ch
            a, b = round(.75 * max(0, -14 - g) / 8) * 8, round(.75 * max(0, d - 22) / 8) * 8
            if a: G.setdefault(a, []).append(n)
            if b: D.setdefault(b, []).append(n)
        return G, D

    def crenage(self, noms):
        """{(a, b): valeur} pour les lettres porteuses, et les exceptions pour les accents qui se toucheraient."""
        noms = list(noms); n = len(noms); K = len(self.B[noms[0]])
        R = np.full((K, n, NB), LOIN); L = np.full((K, n, NB), LOIN); ox = {m: round(self.pose[m][0]) for m in noms}; ch = {m: round(self.pose[m][1]) for m in noms}
        for i, m in enumerate(noms):
            for k in range(K):
                G, D = self.B[m][k]
                R[k, i] = np.where(np.isnan(D), LOIN, ch[m] - ox[m] - D); L[k, i] = np.where(np.isnan(G), LOIN, G + ox[m])
        Re = etale(R); table = {}
        groupe = lambda m, g: m == g or m.split('.')[0] in GROUPES.get(g, ())
        for i, a in enumerate(noms):
            pres = (Re[:, i][:, None, :] + L).min(axis=(0, 2))
            for j, b in enumerate(noms):
                sa, sb = self.sorte[a], self.sorte[b]
                if sa == 'sig' and sb == 'sig': v = 0.0
                else:
                    G, D = self.B[b][0][0], self.B[a][0][1]
                    ca, cb = sa in ('cap', 'deb'), sb in ('cap', 'deb')
                    z = self._zone('cap' if ca else 'min', 'cap' if cb else 'min')
                    v = self._ecart(D, G, z, BLANC + (8 if ca and cb else 0)) - (ch[a] - ox[a] + ox[b])
                    if 'sig' in (sa, sb): v = min(0.0, max(v, -90.0)) * .8
                    v += sum(x for g, d, x in RETOUCHES if groupe(a, g) and groupe(b, d))
                v = max(v, AIR - pres[j]) if 'sig' not in (sa, sb) else max(v, 26.0 - pres[j])
                if a in POINTS and sb != 'sig': v = max(v, 0.0, 46.0 - pres[j])           # un point garde son air avant la lettre qui suit
                if abs(v) >= 5: table[a, b] = int(round(v))
        return table
