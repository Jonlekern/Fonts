"""Le jeu de caractères : quel signe tape quel dessin. Les majuscules et les chiffres tapent les formes dorées ; les minuscules tapent les mêmes lettres au calme, tout en fer, de la même hauteur."""
import unicodedata
from fontTools import agl
from formes import U, bouge, et, boite
from atelier import Atelier, H
from lettres import LETTRES, A, R
from signes import PLUS, BASSE, CHIFFRES, DESSOUS, signes

ACCENTUEES = 'ÀÁÂÃÄÅĀĂĄÇĆĊČĎÈÉÊËĒĖĘĚĞĠĢÌÍÎÏĪĮİĶĹĻĽŃŅŇÑÒÓÔÕÖŌŐŔŘŚŞŠȘŤȚÙÚÛÜŪŮŰŲŴẀẂẄÝŶŸỲŹŻŽ'
ACCENTUEES += ''.join(c.lower() for c in ACCENTUEES if len(c.lower()) == 1)
CHASSANTS = {'`': 0x300, '´': 0x301, 'ˆ': 0x302, '˜': 0x303, '¯': 0x304, '˘': 0x306, '˙': 0x307, '¨': 0x308, '˚': 0x30A, '˝': 0x30B, 'ˇ': 0x30C, '¸': 0x327, '˛': 0x328}
ECH = 1.4                                          # tout se dessine sur 1000 de haut et s'écrit sur 1400 (2000 unités par cadratin)
YH, YB = 1052*ECH, 0                               # là où se pose un accent, dessus et dessous
NOM = {'ẞ': 'uni1E9E', 'Đ': 'Dcroat', 'đ': 'dcroat'}
CHI = 'zero one two three four five six seven eight nine'.split()


def nom(c): return NOM.get(c) or agl.UV2AGL.get(ord(c)) or 'uni%04X' % ord(c)


class Jeu:
    """Pour chaque glyphe n : fer[n] et or_[n], les deux plaques (or_ absent : pas d'or) ; uni[n], les deux en une couleur ; forme[n], toute l'encre, pour espacer.
    sorte[n] : cap, chi, sig, acc ; corps[n] : la lettre qui porte n ; compo[n] : (lettre, accent, x, y) quand rien ne se touche.
    haut[n], bas[n] : le milieu de la lettre, là où se posent les accents. pieds : {glyphe: {'d': son jumeau au pied droit tout droit, 'g': …, 'gd': …}}. calme : [(doré, calme)]."""
    def __init__(self, T):
        k = self.k = Atelier(T); self.T = T*ECH; self.fer, self.or_, self.uni, self.forme, self.sorte, self.corps, self.compo, self.cmap, self.haut, self.bas, self.pieds = ({} for _ in range(11)); self.calme = []
        S, ACC, griffe = signes(k); ech = lambda g: bouge(g, 0, 0, ECH, ECH); ACC = {m: ech(g) for m, g in ACC.items()}; griffe = ech(griffe); self.LETTRES = []
        for o, L in ((True, {**LETTRES, **PLUS}), (False, {**{c.lower(): f for c, f in LETTRES.items()}, **{BASSE[c]: f for c, f in PLUS.items()}})):
            for c, f in L.items(): self._pose(nom(c), k.fait(f, o), 'cap', c); self.LETTRES.append(c)
        for i, f in enumerate(CHIFFRES): self._pose(CHI[i], k.fait(f, True), 'chi', str(i)); self._pose(CHI[i]+'.calme', k.fait(f, False), 'chi'); self.calme.append((CHI[i], CHI[i]+'.calme'))
        for c, f in S.items(): self._pose(nom(c), f, 'sig', c)
        self._pose('ampersand.calme', (S['&'][0], None), 'sig'); self.calme.append(('ampersand', 'ampersand.calme'))
        for m, g in ACC.items(): self._pose(nom(chr(m)), g, 'acc', chr(m))
        self._pose('caron.alt', griffe, 'acc'); self._pose('caron.cap', ACC[0x30C], 'acc')                                # Ľ prend une griffe, toutes les autres gardent le vrai caron, même en minuscule
        for c, m in CHASSANTS.items(): self._pose(nom(c), bouge(ACC[m], 0, 0 if m in DESSOUS else 780*ECH), 'sig', c)
        def entre(g, y0, y1, x0=-9999): b = et(g, boite(x0, y0*ECH, 9999, y1*ECH)).bounds; return b[0], b[2]
        def creux(g, x0=-9999): b = et(et(g, boite(x0, -90, 9999, 280)), boite(x0, -90, 9999, 1.5)).bounds; return (b[0]+b[2])/2      # le point le plus bas, à droite de x0
        def col(q): a, b = entre(q, 9, 13); return (a+b)/2                                                               # le milieu du haut d'un crochet
        def pied_(q): a, b = entre(q, -1, 0); return (a+b)/2
        for c in self.LETTRES:
            n = nom(c); g = self.fer[n]; a, b = entre(g, 870, 1000); self.haut[n] = (a+b)/2; a, b = entre(g, 0, 130); self.bas[n] = (a+b)/2; C = c.upper()
            if C in 'LJ': a, b = entre(g, 700, 900); self.haut[n] = (a+b)/2                                              # au-dessus du montant
            if C in 'ATUVWMOIHXY': self.haut[n] = 0
            if C == 'R': self.bas[n] = 0
        A_, R_ = lambda g, d: (lambda k, o: A(k, o, g, d)), lambda k, o: R(k, o, 0)
        for o, a, r in ((True, 'A', 'R'), (False, 'a', 'r')):
            self.pieds[a] = {}; self.pieds[r] = {'d': r+'.d'}; self._pose(r+'.d', k.fait(R_, o), 'cap'); self.haut[r+'.d'], self.bas[r+'.d'] = self.haut[r], self.bas[r]
            for s, g, d in (('d', 1, 0), ('g', 0, 1), ('gd', 0, 0)): self._pose(f'{a}.{s}', k.fait(A_(g, d), o), 'cap'); self.pieds[a][s] = f'{a}.{s}'; self.haut[f'{a}.{s}'], self.bas[f'{a}.{s}'] = self.haut[a], self.bas[a]
        for c in ACCENTUEES:
            l, m = unicodedata.normalize('NFD', c); m = ord(m); n, o = nom(c), nom(l)
            for s in [''] + [s for s in self.pieds.get(o, {}) if len(s) and '.' not in o]:
                p, q_ = (o+'.'+s, n+'.'+s) if s else (o, n); g = self.fer[p]
                if m == 0x327 and c not in 'ÇŞçş' or m == 0x326: v, x, y = nom('\u0326'), round(self.bas[p]), YB
                elif c in 'Ľľ': v, x, y = 'caron.alt', round(entre(g, 700, 900)[1]+34*ECH-griffe.bounds[0]), 0
                elif m == 0x327: v, x, y = None, creux(g)-col(ACC[m]), 0                                                # soudée au bas de la lettre
                elif m == 0x328 and (l in 'Ii' or 'd' in s): v, x, y = None, (0 if l in 'Ii' else k.W*ECH)-pied_(ACC[m]), 0          # sous une barre droite, coupée net : le crochet part de son bord
                elif m == 0x328: L = l.upper(); v, x, y = None, (creux(g, 0) if L in 'AE' else creux(g))-col(ACC[m]), 0
                else: v, x, y = 'caron.cap' if m == 0x30C else nom(chr(m)), round(self.haut[p]), round(YH)
                q = bouge(self.fer[v] if v else ACC[m], x, y); w = self.or_.get(p)
                if m == 0x328 and (l in 'Ii' or 'd' in s): a, b = entre(q, -1, 0); z = self.T/2; h = (a+b)/2; f = 2*z/(b-a); q = U(et(bouge(q, h-f*h, 0, f), boite(-9999, -999, 9999, 0)), boite(h-z, -.5, h+z, 12))
                self._pose(q_, (U(g, q), w), 'cap', None if s else c, p, uni=U(self.uni[p], q) if v or not w else k.uni(U(g, q), w, ECH), ech=1)
                if v: self.compo[q_] = (p, v, x, y)
                if s: self.pieds.setdefault(n, {})[s] = q_
        for n in [n for n in self.forme if self.sorte[n] == 'chi']: self._pose(n+'.tf', (self.fer[n], self.or_.get(n)), 'chi', None, n+'.tf', self.uni[n], 1)
        for c, k_ in (('ı', 'i'), ('ȷ', 'j'), ('ſ', 's')): self.cmap[ord(c)] = k_
        self.cmap[0x20] = 'space'; self.cmap[0xA0] = 'uni00A0'
        P = [(n, self.cmap[ord(chr(u).lower())]) for u, n in sorted(self.cmap.items()) if chr(u).isupper() and len(chr(u).lower()) == 1 and ord(chr(u).lower()) in self.cmap]; self.calme = P + self.calme

    def _pose(self, n, g, sorte, c=None, corps=None, uni=None, ech=ECH):
        """g : (fer, or), ou un accent seul"""
        assert n not in self.forme, n
        f, d = g if isinstance(g, tuple) else (g, None)
        if ech != 1 and sorte != 'acc' and isinstance(g, tuple): uni = self.k.uni(f, d); f, d, uni = [x and bouge(x, 0, 0, ech, ech) for x in (f, d, uni)]
        self.fer[n], self.uni[n], self.forme[n] = f, uni if uni else f, U(f, d) if d else f; self.sorte[n], self.corps[n] = sorte, corps or n
        if d: self.or_[n] = d
        if c: self.cmap[ord(c)] = n
