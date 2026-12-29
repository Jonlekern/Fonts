"""Le jeu de caractères : quel signe tape quel dessin. Tout en capitales, les minuscules tapent les capitales."""
import unicodedata
from fontTools import agl
from formes import U, bouge, et, boite
from lettres import H, O_
from signes import dessin, DESSOUS

ACCENTUEES = 'ÀÁÂÃÄÅĀĂĄÇĆĊČĎÈÉÊËĒĖĘĚĞĠĢÌÍÎÏĪĮİĶĹĻĽŃŅŇÑÒÓÔÕÖŌŐŔŘŚŞŠȘŤȚÙÚÛÜŪŮŰŲŴẀẂẄÝŶŸỲŹŻŽ'
CHASSANTS = {'`': 0x300, '´': 0x301, 'ˆ': 0x302, '˜': 0x303, '¯': 0x304, '˘': 0x306, '˙': 0x307, '¨': 0x308, '˚': 0x30A, '˝': 0x30B, 'ˇ': 0x30C, '¸': 0x327, '˛': 0x328}
YH, YB = 750, 0                                    # là où se pose un accent
NOM = {'ẞ': 'uni1E9E', 'Đ': 'Dcroat'}
CHIFFRES = 'zero one two three four five six seven eight nine'.split()


def nom(c): return NOM.get(c) or agl.UV2AGL.get(ord(c)) or 'uni%04X' % ord(c)


class Jeu:
    """forme[n] : le dessin ; sorte[n] : cap, chi, sig, acc ; corps[n] : la lettre qui porte n ; compo[n] : (lettre, accent, x, y) quand rien ne se touche.
    haut[n], bas[n] : le milieu de la lettre, là où se posent les accents du dessus et du dessous."""
    def __init__(self, T):
        self.T = T; self.LETTRES, chiffres, SIGNES, ACCENTS, caron_alt, K = dessin(T); h, r = K['h'], K['r']
        self.forme, self.sorte, self.corps, self.compo, self.cmap, self.haut, self.bas = {}, {}, {}, {}, {}, {}, {}
        for c, f in self.LETTRES.items(): self._pose(nom(c), f(), 'cap', c)
        for i, f in enumerate(chiffres): self._pose(CHIFFRES[i], f(), 'chi', str(i))
        for c, f in SIGNES.items(): self._pose(nom(c), f(), 'sig', c)
        for m, f in ACCENTS.items(): self._pose(nom(chr(m)), f(), 'acc', chr(m))
        self._pose('caron.alt', caron_alt(), 'acc', None); self._pose('caron.cap', ACCENTS[0x30C](), 'acc', None)      # les carons des capitales
        for c, m in CHASSANTS.items(): self._pose(nom(c), bouge(ACCENTS[m](), 0, YB if m in DESSOUS else 560), 'sig', c)
        def milieu(g, y0, y1): b = et(g, boite(-500, y0, 1500, y1)).bounds; return b[0], b[2]
        for c in self.LETTRES:
            n = nom(c); g = self.forme[n]; a, b = milieu(g, 560, 690); self.haut[n] = (a+b)/2; a, b = milieu(g, 4, 120); self.bas[n] = (a+b)/2
        self.haut['A'] -= 14; self.haut['D'] += 16; self.haut['L'] = 146+h                                            # l'œil, pas la règle
        b = lambda l: self.forme[l].bounds; pied = {'A': (milieu(self.forme['A'], 0, 2)[1]-h, 0), 'E': (b('E')[2]-h-r-.5*h-10, 0), 'I': (h, 0), 'U': (self.bas['U'], -8)}
        for c in ACCENTUEES:
            l, m = unicodedata.normalize('NFD', c); m = ord(m); n = nom(c); g = self.forme[l]
            if m == 0x327 and c not in 'ÇŞ' or m == 0x326: q, x, y, v = ACCENTS[0x326](), round(self.bas[l]), 0, 0x326
            elif c == 'Ľ': q = caron_alt(); x, y, v = round(146+2*h+36-q.bounds[0]), 0, 'alt'
            elif m == 0x327: q, x, y, v = ACCENTS[m](), {'C': 362, 'S': self.bas['S']+8}[l], {'C': -8, 'S': 0}[l], None
            elif m == 0x328: q, (x, y), v = ACCENTS[m](), pied[l], None
            else: q, x, y, v = ACCENTS[m](), round(self.haut[l]), YH, m
            self._pose(n, U(g, bouge(q, x, y)), 'cap', c, l)
            if v: self.compo[n] = (l, {'alt': 'caron.alt', 0x30C: 'caron.cap'}.get(v) or nom(chr(v)), x, y)
        for i in CHIFFRES: self._pose(i+'.tf', self.forme[i], 'chi', None, i+'.tf')
        for bas, haut in (('ß', 'ẞ'), ('ı', 'I'), ('ȷ', 'J'), ('ÿ', 'Ÿ'), ('ſ', 'S')): self.cmap[ord(bas)] = nom(haut)
        for k, n in list(self.cmap.items()):
            p = chr(k).lower()
            if len(p) == 1: self.cmap.setdefault(ord(p), n)
        self.cmap[0x20] = 'space'; self.cmap[0xA0] = 'uni00A0'

    def _pose(self, n, g, sorte, c, corps=None):
        self.forme[n], self.sorte[n], self.corps[n] = g, sorte, corps or n
        if c: self.cmap[ord(c)] = n
