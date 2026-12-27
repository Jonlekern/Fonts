"""L'espacement et le crénage sur mesure.

Le blanc entre deux lettres se mesure bande par bande, en plafonnant les trous ; l'outil d'une capitale compte comme de l'encre.
Un crénage n'est gardé que si les deux encres gardent leur air.
"""
import numpy as np
import shapely
from lettres import S, X, H

PAS, Y0, Y1 = 10.0, -280.0, 1010.0
YB = np.arange(Y0, Y1, PAS) + PAS / 2; NB = len(YB)
LOIN = 900.0
BLANC, TROU = 84.0, 100.0                          # le blanc moyen entre deux lettres ; un trou ne compte jamais plus que ça en plus
ENTRE_CAPS = 22.0                                  # deux capitales respirent un peu plus
AIR, AIR_OUTIL = 30.0, 44.0                        # le papier qui reste toujours entre deux encres ; devant un outil, deux fois le blanc qui le sépare de sa lettre
MOT = 206                                          # l'espace entre deux mots
SIGNES = {'period': 40, 'comma': 38, 'colon': 44, 'semicolon': 42, 'ellipsis': 42, 'periodcentered': 48, 'exclam': 46, 'question': 42, 'exclamdown': 46, 'questiondown': 42, 'quotesingle': 40, 'quotedbl': 40,
          'quoteleft': 34, 'quoteright': 34, 'quotedblleft': 34, 'quotedblright': 34, 'quotesinglbase': 34, 'quotedblbase': 34, 'hyphen': 34, 'endash': 30, 'emdash': 30, 'underscore': 0, 'slash': 18, 'backslash': 18,
          'parenleft': (50, 30), 'parenright': (30, 50), 'bracketleft': (56, 28), 'bracketright': (28, 56), 'braceleft': (40, 28), 'braceright': (28, 40), 'bar': 60}
GROUPES = {'chiffre': 'zero one two three four five six seven eight nine'.split(), 'point': ['period', 'comma', 'ellipsis'], 'bras': ['f', 'longs']}
CALCUL = ('plus', 'minus', 'multiply', 'divide', 'equal', 'less', 'greater')          # tous la même chasse
RETOUCHES = [('chiffre', 'point', 6), ('r', 'point', -8)]
FINS = ('period', 'comma', 'colon', 'semicolon', 'ellipsis', 'exclam', 'question')


def bords(g):
    """Le bord gauche et le bord droit de l'encre, bande par bande."""
    G, D = np.full(NB, np.nan), np.full(NB, np.nan)
    for p in getattr(g, 'geoms', [g]):
        q = np.asarray(shapely.segmentize(p.exterior, 3.0).coords); i = np.floor((q[:, 1] - Y0) / PAS).astype(int); ok = (i >= 0) & (i < NB)
        np.fmin.at(G, i[ok], q[ok, 0]); np.fmax.at(D, i[ok], q[ok, 0])
    return G, D


def etale(v):
    """Chaque bande voit aussi ses voisines, d'autant plus loin qu'elles sont hautes ou basses."""
    out = v.copy()
    for d in range(1, 12):
        out[..., d:] = np.minimum(out[..., d:], v[..., :-d] + d * PAS * .8); out[..., :-d] = np.minimum(out[..., :-d], v[..., d:] + d * PAS * .8)
    return out


def ecarts(D, G, blanc):
    """De combien avancer chaque lettre de droite (bord G) après chaque lettre de gauche (bord D) pour que le blanc moyen soit le bon."""
    plafond = blanc + TROU
    d = np.where(np.isnan(D), np.nanmax(D, 1)[:, None] - plafond, D); g = np.where(np.isnan(G), np.nanmin(G, 1)[:, None] + plafond, G)
    e = g[None] - d[:, None]; lo = -e.max(2) - 10; hi = -e.min(2) + 400
    for _ in range(20):
        mi = (lo + hi) / 2; bas = np.minimum(plafond, e + mi[..., None]).mean(2) < blanc; lo = np.where(bas, mi, lo); hi = np.where(bas, hi, mi)
    return hi


class Espace:
    def __init__(self, J):
        self.J = J; self.B = {n: bords(J.encre(n)) for n in J.lettre}; self.pose = {}
        zone = (YB > -10) & (YB < X + 10); fut = np.full((1, zone.sum()), S / 2)
        for n, (G, D) in self.B.items():
            x0, x1 = np.nanmin(G), np.nanmax(D)
            if J.sorte[n] == 'acc': self.pose[n] = (0.0, 0.0); continue
            if n.endswith('.tf') or J.corps[n] != n: continue
            if J.sorte[n] == 'sig': c = SIGNES.get(n, 46); a, b = c if isinstance(c, tuple) else (c, c); self.pose[n] = (a - x0, x1 - x0 + a + b); continue
            g, d = G[zone][None], D[zone][None]
            a = ecarts(fut, g, BLANC)[0, 0] - S / 2 - BLANC / 2; b = ecarts(d, -fut, BLANC)[0, 0] - S / 2 - BLANC / 2
            t = 14.0 if J.sorte[n] == 'cap' else -26.0 if J.sorte[n] == 'min' else 10.0      # rien ne déborde sur l'espace entre deux mots
            a = max(a, t - x0); b = max(b, x1 + t); self.pose[n] = (a, a + b)      # le décalage du dessin, et la chasse
        for n in self.B:
            if n not in self.pose and not n.endswith('.tf'): self._ajuste(n, J.corps[n])
        t = max(self.pose[c][1] for c in CALCUL)
        for c in CALCUL: o, ch = self.pose[c]; self.pose[c] = (o + (t - ch) / 2, t)
        t = max(self.pose[c][1] for c in GROUPES['chiffre'])
        for c in GROUPES['chiffre']: o, ch = self.pose[c]; self.pose[c + '.tf'] = (o + (t - ch) / 2, t)
        self.pose = {n: (round(a), round(b)) for n, (a, b) in self.pose.items()}

    def _ajuste(self, n, ref):
        """Une lettre accentuée garde la chasse de la sienne ; si son accent dépasse, elle gagne juste ce qu'il faut."""
        if ref not in self.pose:                                    # une forme qui n'existe qu'accentuée
            r = n if ref not in self.B else ref; raise KeyError(r)
        o, ch = self.pose[ref]; G, D = self.B[n]; Gr, Dr = self.B[ref]
        g, d, gr, dr = np.nanmin(G) + o, ch - o - np.nanmax(D), np.nanmin(Gr) + o, ch - o - np.nanmax(Dr)
        plus = max(0.0, min(8.0, gr) - g); moins = max(0.0, min(8.0, dr) - d); self.pose[n] = (o + plus, ch + plus + moins)

    def _airs(self, noms):
        R = np.array([np.where(np.isnan(self.B[m][1]), LOIN, self.pose[m][1] - self.pose[m][0] - self.B[m][1]) for m in noms])
        L = np.array([np.where(np.isnan(self.B[m][0]), LOIN, self.pose[m][0] + self.B[m][0]) for m in noms]); return R, L

    def pres(self, noms):
        """La plus petite distance entre deux encres, pour chaque paire, sans crénage."""
        R, L = self._airs(noms); Re = etale(R); return np.array([(Re[i][None] + L).min(1) for i in range(len(noms))])

    def crenage(self, noms):
        """La table des valeurs, pour les lettres porteuses."""
        J = self.J; n = len(noms); G = np.array([self.B[m][0] for m in noms]); D = np.array([self.B[m][1] for m in noms]); P = self.pres(noms)
        ox = np.array([self.pose[m][0] for m in noms], float); ch = np.array([self.pose[m][1] for m in noms], float)
        haute = np.array([J.sorte[m] in ('cap', 'chi') for m in noms]); cap = np.array([J.sorte[m] == 'cap' for m in noms]); sig = np.array([J.sorte[m] == 'sig' for m in noms])
        def table(zone, blanc):
            d, g = D[:, zone], G[:, zone]; vd, vg = np.isnan(d).all(1), np.isnan(g).all(1)
            d[vd, 0] = np.nanmax(D[vd], 1) if vd.any() else 0; g[vg, 0] = np.nanmin(G[vg], 1) if vg.any() else 0
            return ecarts(d, g, blanc) - (ch - ox)[:, None] - ox[None]
        bas = table((YB > -10) & (YB < X + 10), BLANC); ht = table((YB > -10) & (YB < H + 10), BLANC); cc = table((YB > -10) & (YB < H + 10), BLANC + ENTRE_CAPS)
        V = np.where(haute[:, None] & haute[None], ht, bas); V = np.where(cap[:, None] & cap[None], cc, V)
        s = sig[:, None] | sig[None]; V = np.where(s, np.clip(V, -90, 0) * .8, V)
        dans = lambda g: np.array([m.split('.')[0] in GROUPES.get(g, (g,)) for m in noms])
        for a, b, v in RETOUCHES: V = V + v * (dans(a)[:, None] & dans(b)[None])
        arme = np.array([J.outil[m] is not None for m in noms]); V = np.maximum(V, np.where(arme[None] & ~sig[:, None], AIR_OUTIL, AIR) - P); fin = np.array([m in FINS for m in noms])
        V = np.where(fin[:, None] & ~sig[None], np.maximum(V, np.maximum(0, 46 - P)), V)
        V = np.where(sig[:, None] & sig[None], np.maximum(0, AIR - 6 - P), V)
        return np.where(np.abs(V) >= 5, np.round(V), 0)
