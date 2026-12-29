"""L'espacement et le crénage sur mesure : le blanc entre deux lettres se mesure bande par bande, en plafonnant les trous. Tout est en unités de fonte (2000 par cadratin)."""
import numpy as np, shapely
from jeu import nom
from graisses import T, TB

PAS, Y0, Y1 = 20.0, -480.0, 1920.0
YB = np.arange(Y0, Y1, PAS)+PAS/2; NB = len(YB); ZONES = {'haute': (YB > 0) & (YB < 1400), 'basse': (YB > 0) & (YB < 900)}
LOIN = 1800.0
TROU = 120.0                               # un trou ne compte jamais plus que ça en plus du blanc moyen
BLANC = {'haute': 188-.15*(T-124), 'basse': 150-.15*(TB-104)}      # le blanc moyen entre deux lettres : deux grandes, ou dès qu'il y a une petite ; un peu plus d'air dans les fines
AIR, AIR_SIGNE, AIR_PETIT = 74.+2*(T < 124), 74., 88.  # le blanc qui reste toujours, même entre deux crochets
MOT = 380
SIGNES = {'period': 60, 'comma': 60, 'colon': 66, 'semicolon': 66, 'ellipsis': 62, 'periodcentered': 70, 'quotesingle': 60, 'quotedbl': 60, 'quoteleft': 50, 'quoteright': 50, 'quotedblleft': 50, 'quotedblright': 50, 'quotesinglbase': 50, 'quotedblbase': 50,
          'hyphen': 60, 'endash': 54, 'emdash': 54, 'underscore': 0, 'slash': 34, 'backslash': 34, 'parenleft': (76, 40), 'parenright': (40, 76), 'bracketleft': (90, 44), 'bracketright': (44, 90), 'braceleft': (56, 44), 'braceright': (44, 56), 'bar': 90, 'brokenbar': 90}
CALCUL = ('plus', 'minus', 'multiply', 'divide', 'equal', 'less', 'greater', 'plusminus', 'logicalnot', 'asciitilde')
PETITS = {nom(c) for c in '₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹'}
FINS = ('period', 'comma', 'colon', 'semicolon', 'ellipsis', 'exclam', 'question')


def bords(g):
    G, D = np.full(NB, np.nan), np.full(NB, np.nan)
    for p in getattr(g, 'geoms', [g]):
        q = np.asarray(shapely.segmentize(p.exterior, 6.0).coords); i = np.floor((q[:, 1]-Y0)/PAS).astype(int); ok = (i >= 0) & (i < NB)
        np.fmin.at(G, i[ok], q[ok, 0]); np.fmax.at(D, i[ok], q[ok, 0])
    return G, D
def etale(v):
    """chaque bande voit aussi ses voisines, d'autant plus loin qu'elles sont hautes ou basses"""
    out = v.copy()
    for d in range(1, 9):
        out[..., d:] = np.minimum(out[..., d:], v[..., :-d]+d*PAS*.8); out[..., :-d] = np.minimum(out[..., :-d], v[..., d:]+d*PAS*.8)
    return out
def ecarts(D, G, B):
    """de combien avancer la lettre de droite (bord G) après celle de gauche (bord D) pour que le blanc moyen soit le bon"""
    D, G = D.copy(), G.copy(); vd, vg = np.isnan(D).all(1), np.isnan(G).all(1); D[vd, 0] = 0; G[vg, 0] = 0
    pl = B+TROU; d = np.where(np.isnan(D), np.nanmax(D, 1)[:, None]-pl, D); g = np.where(np.isnan(G), np.nanmin(G, 1)[:, None]+pl, G)
    e = g[None]-d[:, None]; lo = -e.max(2)-20; hi = -e.min(2)+800
    for _ in range(20):
        mi = (lo+hi)/2; bas = np.minimum(pl, e+mi[..., None]).mean(2) < B; lo = np.where(bas, mi, lo); hi = np.where(bas, hi, mi)
    return hi


class Espace:
    def __init__(self, J):
        self.J = J; self.B = {}
        for n, g in J.forme.items(): self.B[n] = self.B[n[:-3]] if n.endswith('.tf') else bords(g)
        self.pose = {}
        for n, (G, D) in self.B.items():
            x0, x1 = np.nanmin(G), np.nanmax(D); s = J.sorte[n]
            if s == 'acc': self.pose[n] = (0., 0.); continue
            if J.corps[n] != n or n.endswith('.tf'): continue
            if s == 'sig': c = SIGNES.get(n, 70); a, b = c if isinstance(c, tuple) else (c, c); self.pose[n] = (a-x0, x1-x0+a+b); continue
            k = 'basse' if s == 'min' else 'haute'; Z, bl = ZONES[k], BLANC[k]; fut = np.zeros((1, Z.sum())); a = ecarts(fut, G[Z][None], bl)[0, 0]-bl/2; b = ecarts(D[Z][None], fut, bl)[0, 0]-bl/2; a = max(a, 20-x0); b = max(b, x1+20); self.pose[n] = (a, a+b)
        for n in self.B:                                   # une lettre accentuée garde la chasse de la sienne ; elle gagne juste ce que son accent dépasse
            if n in self.pose or n.endswith('.tf'): continue
            o, c = self.pose[J.corps[n]]; g, d = np.nanmin(self.B[n][0])+o, c-o-np.nanmax(self.B[n][1]); p, m = max(0, 16-g), max(0, 16-d); self.pose[n] = (o+p, c+p+m)
        for f, suf in ((CALCUL, ''), ([n[:-3] for n in self.B if n.endswith('.tf')], '.tf')):
            t = max(self.pose[c][1] for c in f)
            for c in f: o, w = self.pose[c]; self.pose[c+suf] = (o+(t-w)/2, t)
        self.pose = {n: (round(a), round(b)) for n, (a, b) in self.pose.items()}

    def pres(self, noms):
        """la plus petite distance entre deux encres, pour chaque paire, sans crénage"""
        R = np.array([np.where(np.isnan(self.B[m][1]), LOIN, self.pose[m][1]-self.pose[m][0]-self.B[m][1]) for m in noms]); L = np.array([np.where(np.isnan(self.B[m][0]), LOIN, self.pose[m][0]+self.B[m][0]) for m in noms])
        Re = etale(R); return np.array([(Re[i][None]+L).min(1) for i in range(len(noms))])

    def crenage(self, noms):
        J = self.J; P = self.pres(noms); G = np.array([self.B[m][0] for m in noms]); D = np.array([self.B[m][1] for m in noms]); ox = np.array([self.pose[m][0] for m in noms], float); ch = np.array([self.pose[m][1] for m in noms], float)
        petit = np.array([J.sorte[m] == 'min' for m in noms]); Q = {}
        for k, Z in ZONES.items():
            d, g = D[:, Z].copy(), G[:, Z].copy(); vd, vg = np.isnan(d).all(1), np.isnan(g).all(1); d[vd, 0] = np.nanmax(D[vd], 1) if vd.any() else 0; g[vg, 0] = np.nanmin(G[vg], 1) if vg.any() else 0; Q[k] = ecarts(d, g, BLANC[k])
        V = np.where(petit[:, None] | petit[None], Q['basse'], Q['haute'])-(ch-ox)[:, None]-ox[None]; sig = np.array([J.sorte[m] == 'sig' for m in noms]); s = sig[:, None] | sig[None]
        V = np.where(s, np.clip(V, -160, 0)*.8, np.maximum(V, -260)); pt = np.array([m in PETITS for m in noms]); air_ = np.where(pt[:, None] | pt[None], AIR_PETIT, np.where(s, AIR_SIGNE, AIR)); V = np.maximum(V, air_-P); fin = np.array([m in FINS for m in noms])
        V = np.where(fin[:, None] & ~sig[None], np.maximum(V, np.maximum(0, 76-P)), V); V = np.where(sig[:, None] & sig[None], np.maximum(0, 54-P), V)
        return np.where((np.abs(V) >= 7) | (V > 0) & (P < 54), np.round(V), 0)      # moins de sept unités ne se voit pas, sauf quand deux encres se serrent
