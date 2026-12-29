"""L'espacement et le crénage sur mesure : le blanc entre deux lettres se mesure bande par bande, en plafonnant les trous."""
import numpy as np, shapely
from formes import plat
from jeu import nom

PAS, Y0, Y1 = 10.0, -240.0, 960.0
YB = np.arange(Y0, Y1, PAS)+PAS/2; NB = len(YB); ZONE = (YB > 0) & (YB < 700)
LOIN = 900.0
TROU = 78.0                                # un trou ne compte jamais plus que ça en plus du blanc moyen
AIR_SIGNE = 58.0
AIR_PETIT = 70.0                           # un indice ou un exposant respire comme une lettre : Fe₃C, H₂O
MOT = 280
def blanc(T): """le blanc moyen entre deux lettres : une graisse forte se serre un peu"""; return 142-.3*(T-54)
def air(T): """le blanc qui reste toujours, même entre deux barres qui dépassent ou deux pointes"""; return 68-.12*(T-54)
SIGNES = {'period': 44, 'comma': 42, 'colon': 48, 'semicolon': 46, 'ellipsis': 46, 'periodcentered': 52, 'quotesingle': 44, 'quotedbl': 44, 'quoteleft': 38, 'quoteright': 38, 'quotedblleft': 38, 'quotedblright': 38, 'quotesinglbase': 38, 'quotedblbase': 38,
          'hyphen': 44, 'endash': 40, 'emdash': 40, 'underscore': 0, 'slash': 24, 'backslash': 24, 'parenleft': (56, 34), 'parenright': (34, 56), 'bracketleft': (64, 34), 'bracketright': (34, 64), 'braceleft': (46, 40), 'braceright': (40, 46), 'bar': 70}
CALCUL = ('plus', 'minus', 'multiply', 'divide', 'equal', 'less', 'greater')
PETITS = {nom(c) for c in '₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹'}
FINS = ('period', 'comma', 'colon', 'semicolon', 'ellipsis', 'exclam', 'question')


def bords(g):
    G, D = np.full(NB, np.nan), np.full(NB, np.nan)
    for p in getattr(g, 'geoms', [g]):
        q = np.asarray(shapely.segmentize(p.exterior, 3.0).coords); i = np.floor((q[:, 1]-Y0)/PAS).astype(int); ok = (i >= 0) & (i < NB)
        np.fmin.at(G, i[ok], q[ok, 0]); np.fmax.at(D, i[ok], q[ok, 0])
    return G, D
def etale(v):
    """chaque bande voit aussi ses voisines, d'autant plus loin qu'elles sont hautes ou basses"""
    out = v.copy()
    for d in range(1, 12):
        out[..., d:] = np.minimum(out[..., d:], v[..., :-d]+d*PAS*.8); out[..., :-d] = np.minimum(out[..., :-d], v[..., d:]+d*PAS*.8)
    return out
def ecarts(D, G, B):
    """de combien avancer la lettre de droite (bord G) après celle de gauche (bord D) pour que le blanc moyen soit le bon"""
    pl = B+TROU; d = np.where(np.isnan(D), np.nanmax(D, 1)[:, None]-pl, D); g = np.where(np.isnan(G), np.nanmin(G, 1)[:, None]+pl, G)
    e = g[None]-d[:, None]; lo = -e.max(2)-10; hi = -e.min(2)+400
    for _ in range(20):
        mi = (lo+hi)/2; bas = np.minimum(pl, e+mi[..., None]).mean(2) < B; lo = np.where(bas, mi, lo); hi = np.where(bas, hi, mi)
    return hi


class Espace:
    def __init__(self, J):
        self.J = J; BLANC = self.BLANC = blanc(J.T); self.AIR = air(J.T); self.B = {n: bords(plat(g)) for n, g in J.forme.items()}; self.pose = {}; fut = np.zeros((1, ZONE.sum()))
        for n, (G, D) in self.B.items():
            x0, x1 = np.nanmin(G), np.nanmax(D); s = J.sorte[n]
            if s == 'acc': self.pose[n] = (0., 0.); continue
            if J.corps[n] != n or n.endswith('.tf'): continue
            if s == 'sig': c = SIGNES.get(n, 50); a, b = c if isinstance(c, tuple) else (c, c); self.pose[n] = (a-x0, x1-x0+a+b); continue
            a = ecarts(fut, G[ZONE][None], BLANC)[0, 0]-BLANC/2; b = ecarts(D[ZONE][None], fut, BLANC)[0, 0]-BLANC/2; a = max(a, 16-x0); b = max(b, x1+16); self.pose[n] = (a, a+b)
        for n in self.B:                                   # une lettre accentuée garde la chasse de la sienne ; elle gagne juste ce que son accent dépasse
            if n in self.pose or n.endswith('.tf'): continue
            o, c = self.pose[J.corps[n]]; g, d = np.nanmin(self.B[n][0])+o, c-o-np.nanmax(self.B[n][1]); p, m = max(0, 14-g), max(0, 14-d); self.pose[n] = (o+p, c+p+m)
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
        d, g = D[:, ZONE], G[:, ZONE]; vd, vg = np.isnan(d).all(1), np.isnan(g).all(1)
        if vd.any(): d[vd, 0] = np.nanmax(D[vd], 1)
        if vg.any(): g[vg, 0] = np.nanmin(G[vg], 1)
        V = ecarts(d, g, self.BLANC)-(ch-ox)[:, None]-ox[None]; sig = np.array([J.sorte[m] == 'sig' for m in noms]); s = sig[:, None] | sig[None]
        V = np.where(s, np.clip(V, -110, 0)*.8, np.maximum(V, -170)); pt = np.array([m in PETITS for m in noms]); air = np.where(pt[:, None] | pt[None], AIR_PETIT, np.where(s, AIR_SIGNE, self.AIR)); V = np.maximum(V, air-P); fin = np.array([m in FINS for m in noms])
        V = np.where(fin[:, None] & ~sig[None], np.maximum(V, np.maximum(0, 54-P)), V); V = np.where(sig[:, None] & sig[None], np.maximum(0, 40-P), V)
        return np.where(np.abs(V) >= 5, np.round(V), 0)
