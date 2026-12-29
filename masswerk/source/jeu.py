"""Le jeu de caractères : quel signe tape quel dessin, et où se posent les accents."""
import unicodedata
from fontTools import agl
from shapely.geometry import box
from shapely.affinity import translate
from formes import U, peint, bouge_, plat, moins
from signes import L, S, CH, ACCENTS, DESSOUS, accent, petale, bouge, H, X, T, tour
ACCENTUEES = 'ÀÁÂÃÄÅĀĂĄÇĆĊČĎÈÉÊËĒĖĘĚĞĠĢÌÍÎÏĪĮİĶĹĻĽŃŅŇÑÒÓÔÕÖŌŐŔŘŚŞŠȘŤȚÙÚÛÜŪŮŰŲŴẀẂẄÝŶŸỲŹŻŽ'
ACCENTUEES += ''.join(c.lower() for c in ACCENTUEES if len(c.lower()) == 1)
CHASSANTS = {'`': 0x300, '´': 0x301, 'ˆ': 0x302, '˜': 0x303, '¯': 0x304, '˘': 0x306, '˙': 0x307, '¨': 0x308, '˚': 0x30A, '˝': 0x30B, 'ˇ': 0x30C, '¸': 0x327, '˛': 0x328}
YH, YX = H+72, X+72                                # là où se pose un accent, sur une capitale et sur une minuscule
NOM = {'ẞ': 'uni1E9E', 'Đ': 'Dcroat', 'đ': 'dcroat', 'ı': 'dotlessi', 'ȷ': 'uni0237', '−': 'minus', '⁄': 'fraction', 'µ': 'mu', '·': 'periodcentered'}
CHI = 'zero one two three four five six seven eight nine'.split()
NUS = 'AHIY'                                       # les capitales qui ont un fleuron : sans lui, elles laissent la place à un accent (et à ss01)
GRANDES = 'bdfhklþđħłß'                            # les minuscules aussi hautes qu'une capitale


def nom(c): return NOM.get(c) or agl.UV2AGL.get(ord(c)) or 'uni%04X' % ord(c)


class Jeu:
    """Pour chaque glyphe n : pierre[n], la pierre ; verre[n], le vitrail derrière (absent s'il n'y en a pas) ; forme[n], la pierre en polygones, pour espacer.
    sorte[n] : cap, min, chi, sig, acc ; corps[n] : la lettre qui porte n ; compo[n] : (lettre, accent, x, y) quand rien ne se touche ; haut[n], bas[n] : le milieu de la lettre, là où se posent les accents."""
    def __init__(self):
        self.pierre, self.verre, self.forme, self.sorte, self.corps, self.compo, self.cmap, self.haut, self.bas, self.yh = ({} for _ in range(10)); self.LETTRES = []
        for c, f in L.items():
            if c in S or c.isdigit() or c in '₀₁₂₃₄₅₆₇₈₉': continue
            self._pose(nom(c), f()[1], 'cap' if c.isupper() else 'min', c); self.LETTRES.append(c)
        for c in NUS: self._pose(c+'.nu', L[c](True)[1], 'cap')
        for i in range(10): self._pose(CHI[i], CH[i]()[1], 'chi', str(i))
        for c, f in S.items(): self._pose(nom(c), f()[1], 'sig', c)
        for m in ACCENTS: self._pose(nom(chr(m)), accent(m), 'acc', chr(m))
        self._pose('caron.alt', [('+', petale((40, H-40), (-34, H-330), 74))], 'acc')
        self._pose('uni0312', [('+', petale((40, 250), (-34, 0), 78))], 'acc', '\u0312')
        for c, m in CHASSANTS.items():
            g = [(s, bouge(p, lambda q: (q[0], q[1]+(0 if m in DESSOUS else YX)))) for s, p in accent(m)]; self._pose(nom(c), g, 'sig', c)
        for n in [n for n in self.pierre if self.sorte[n] in ('cap', 'min')]:
            g = self.forme[n]; x0, y0, x1, y1 = g.bounds; cap = self.sorte[n] == 'cap'; q = lambda a, b: (lambda z: (z.bounds[0]+z.bounds[2])/2)(g.intersection(box(-999, a, 9999, b)))
            self.haut[n] = q(900, 1380) if cap else q(560, 890); self.bas[n] = q(0, 200); self.yh[n] = YH if cap or n in map(nom, GRANDES) else YX
        self.haut['L'] = T/2+30; self.haut['l'] = 96; self.haut['d'] = self.haut['b'] = self.haut['h'] = None
        for n in ('d', 'b', 'h', 'k', 'thorn', 'f'): self.haut[n] = (lambda z: (z.bounds[0]+z.bounds[2])/2)(self.forme[n].intersection(box(-999, 1200, 9999, 1390)))
        for c in ACCENTUEES: self._accentue(c)
        for n in CHI: self._double(n, n+'.tf')
        self.cmap[0x20] = 'space'; self.cmap[0xA0] = 'uni00A0'; self.cmap[ord('ſ')] = 's'; self.cmap[0x2215] = 'fraction'

    def _accentue(self, c):
        l, m = unicodedata.normalize('NFD', c); m = ord(m); o = l+'.nu' if l in NUS and m not in DESSOUS else nom({'i': 'ı', 'j': 'ȷ'}.get(l, l) if m not in DESSOUS else l); n = nom(c); g = self.forme[o]; dy = min(0, round(g.bounds[1]+22))
        if m == 0x327 and c not in 'ÇŞçş' and c != 'ģ' or m == 0x326: v, x, y = nom('\u0326'), self.bas[o], dy
        elif c == 'ģ': v, x, y = 'uni0312', self.haut[o]+10, YX
        elif c in 'Ľľďť': v = 'caron.alt'; b = g.intersection(box(-999, 1000, 9999, 1500)).bounds[2] if c != 'ť' else g.intersection(box(-999, 960, 9999, 1500)).bounds[2]; x, y = b+66, 0
        elif m == 0x327: v, x, y = None, self.bas[o], dy
        elif m == 0x328:
            q = g.intersection(box(-999, -999, 9999, 40)); q = sorted(getattr(q, 'geoms', [q]), key=lambda z: z.bounds[0])[-1].bounds; v, x, y = None, (q[2]-150 if l == 'E' else (q[0]+q[2])/2), dy
        else: v, x, y = nom(chr(m)), self.haut[o], self.yh[o]
        x, y = round(x), round(y)
        if v:
            self._double(o, n, c); self.compo[n] = (o, v, x, y); self.pierre[n] = U(self.pierre[o], bouge_(self.pierre[v], x, y)); self.forme[n] = g.union(translate(self.forme[v], x, y))
        else:
            q, f = peint([(s, bouge(p, lambda z: (z[0]+x, z[1]+y))) for s, p in accent(m)], n); self._double(o, n, c); self.pierre[n] = U(self.pierre[o], q); self.forme[n] = g.union(f)
    def _double(self, a, b, c=None):
        self.pierre[b], self.forme[b], self.sorte[b], self.corps[b] = self.pierre[a], self.forme[a], self.sorte[a], a if c else b
        if a in self.verre: self.verre[b] = self.verre[a]
        for d in (self.haut, self.bas, self.yh):
            if a in d: d[b] = d[a]
        if c: self.cmap[ord(c)] = b
    def _pose(self, n, g, sorte, c=None):
        assert n not in self.pierre, n
        p = [(s, C) for s, C in g if s != 'v']; self.pierre[n], self.forme[n] = peint(p, n); self.sorte[n], self.corps[n] = sorte, n
        v = [('+', C) for s, C in g if s == 'v']
        if v:
            q, _ = peint(v, n+' verre'); m = [('+', C) for s, C in g if s == '-']           # la moulure reste vide : le verre s'arrête à son bord
            if m: q = moins(q, peint(m, n+' moulure')[0])
            self.verre[n] = q
        if c: self.cmap[ord(c)] = n
