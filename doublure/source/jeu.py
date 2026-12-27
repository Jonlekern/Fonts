"""Le jeu de caractères : quel signe tape quel dessin. Tout en capitales, les minuscules tapent les capitales."""
import unicodedata
from fontTools import agl
from formes import U, bouge, et, boite
import capitales, chiffres, signes

LETTRES = {**capitales.CAPITALES, **signes.PLUS}
ACCENTUEES = 'ÀÁÂÃÄÅĀĂĄÇĆĊČĎÈÉÊËĒĖĘĚĞĠĢÌÍÎÏĪĮİĶĹĻĽŃŅŇÑÒÓÔÕÖŌŐŔŘŚŞŠȘŤȚÙÚÛÜŪŮŰŲŴẀẂẄÝŶŸỲŹŻŽ'
CHASSANTS = {'`': 0x300, '´': 0x301, 'ˆ': 0x302, '˜': 0x303, '¯': 0x304, '˘': 0x306, '˙': 0x307, '¨': 0x308, '˚': 0x30A, '˝': 0x30B, 'ˇ': 0x30C, '¸': 0x327, '˛': 0x328}
YH, YB = 750, 0                                    # là où se pose un accent
MILIEU = {'L': 150, 'J': 318, 'A': 326, 'D': 300, 'R': 306, 'E': 262}      # le milieu optique, là où l'encre ment ; ailleurs il est mesuré
BAS = {(0x327, 'C'): (392, -16), (0x327, 'S'): (292, -14), (0x328, 'A'): (736, 0), (0x328, 'E'): (440, 0), (0x328, 'I'): (232, 0), (0x328, 'U'): (430, -10)}
CENTRE = {'G': 380, 'K': 380, 'L': 256, 'N': 345, 'S': 294, 'T': 310, 'R': 370}      # la virgule du dessous
NOM = {'ẞ': 'uni1E9E', 'Đ': 'Dcroat'}
CHIFFRES = 'zero one two three four five six seven eight nine'.split()


def nom(c): return NOM.get(c) or agl.UV2AGL.get(ord(c)) or 'uni%04X' % ord(c)


def milieu(l, g):
    if l in MILIEU: return MILIEU[l]
    b = et(g, boite(-500, 560, 1500, 690)).bounds; return (b[0]+b[2])/2


class Jeu:
    """forme[n] : le dessin ; sorte[n] : cap, chi, sig, acc ; corps[n] : la lettre qui porte n ; compo[n] : (lettre, accent, x, y) quand rien ne se touche."""
    def __init__(self):
        self.forme, self.sorte, self.corps, self.compo, self.cmap, self.milieu = {}, {}, {}, {}, {}, {}
        for c, f in LETTRES.items(): self._pose(nom(c), f(), 'cap', c)
        for i, f in enumerate(chiffres.CHIFFRES): self._pose(CHIFFRES[i], f(), 'chi', str(i))
        for c, f in signes.SIGNES.items(): self._pose(nom(c), f(), 'sig', c)
        for m, f in signes.ACCENTS.items(): self._pose(nom(chr(m)), f(), 'acc', chr(m))
        self._pose('caron.alt', signes.caron_alt(), 'acc', None); self._pose('caron.cap', signes.accent_caron(), 'acc', None)      # les carons des capitales
        for c, m in CHASSANTS.items(): self._pose(nom(c), bouge(signes.ACCENTS[m](), 0, YB if m in signes.DESSOUS else 560), 'sig', c)
        for c in LETTRES: self.milieu[nom(c)] = milieu(c, self.forme[nom(c)])
        for c in ACCENTUEES:
            l, m = unicodedata.normalize('NFD', c); m = ord(m); n = nom(c); g = self.forme[l]
            if m == 0x327 and c not in 'ÇŞ' or m == 0x326: q, x, y, v = signes.virgule_b(), CENTRE[l], 0, 0x326
            elif c == 'Ľ': q, x, y, v = signes.caron_alt(), 356, 0, 'alt'
            elif m in signes.DESSOUS: q, (x, y), v = signes.ACCENTS[m](), BAS[m, l], None
            else: q, x, y, v = signes.ACCENTS[m](), round(self.milieu[l]), YH, m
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
