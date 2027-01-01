"""Le jeu de caractères : quel signe tape quel dessin. Tout en capitales, les minuscules tapent les capitales."""
import unicodedata
from fontTools import agl
from formes import U, bouge, et, boite, creux, K
from signes import dessin, DESSOUS

ACCENTUEES = 'ÀÁÂÃÄÅĀĂĄÇĆĊČĎÈÉÊËĒĖĘĚĞĠĢÌÍÎÏĪĮİĶĹĻĽŃŅŇÑÒÓÔÕÖŌŐŔŘŚŞŠȘŤȚÙÚÛÜŪŮŰŲŴẀẂẄÝŶŸỲŹŻŽ'
CHASSANTS = {'`': 0x300, '´': 0x301, 'ˆ': 0x302, '˜': 0x303, '¯': 0x304, '˘': 0x306, '˙': 0x307, '¨': 0x308, '˚': 0x30A, '˝': 0x30B, 'ˇ': 0x30C, '¸': 0x327, '˛': 0x328}
YH, YB = 748, 0                                    # là où se pose un accent
ENCRE, ENCRE_S = 11, 7                             # l'encre dans les angles rentrants : lettres, signes
NOM = {'ẞ': 'uni1E9E', 'Đ': 'Dcroat', '🍷': 'verre', '🍾': 'bouteille'}
CHIFFRES = 'zero one two three four five six seven eight nine'.split()
EMOJI = (0x1F377, 0x1F37E)


def nom(c): return NOM.get(c) or agl.UV2AGL.get(ord(c)) or 'uni%04X' % ord(c)


class Jeu:
    """forme[n] : le dessin ; sorte[n] : cap, chi, sig, acc ; corps[n] : la lettre qui porte n ; compo[n] : (lettre, accent, x, y) quand rien ne se touche.
    haut[n], bas[n] : le milieu de la lettre, là où se posent les accents du dessus et du dessous."""
    def __init__(self, P):
        self.P = P; self.LETTRES, chiffres, SIGNES, ACCENTS, caron_alt, O = dessin(P); a, b, g = P.a*K, P.b*K, P.g*K
        self.forme, self.sorte, self.corps, self.compo, self.cmap, self.haut, self.bas = {}, {}, {}, {}, {}, {}, {}
        ENC = {'cap': ENCRE, 'chi': ENCRE}; dess = lambda f, s: creux(f(), ENC.get(s, ENCRE_S)); acc = {m: dess(f, 'acc') for m, f in ACCENTS.items()}
        for c, f in self.LETTRES.items(): self._pose(nom(c), dess(f, 'cap'), 'cap', c)
        for i, f in enumerate(chiffres): self._pose(CHIFFRES[i], dess(f, 'chi'), 'chi', str(i))
        for c, f in SIGNES.items(): self._pose(nom(c), dess(f, 'sig'), 'sig', c)
        for m, f in acc.items(): self._pose(nom(chr(m)), f, 'acc', chr(m))
        self._pose('caron.alt', dess(caron_alt, 'acc'), 'acc', None); self._pose('caron.cap', acc[0x30C], 'acc', None)      # les carons des capitales
        for c, m in CHASSANTS.items(): self._pose(nom(c), bouge(acc[m], 0, YB if m in DESSOUS else 560), 'sig', c)
        def milieu(g, y0, y1): q = et(g, boite(-500, y0, 1500, y1)).bounds; return q[0], q[2]
        for c in self.LETTRES:
            n = nom(c); d = self.forme[n]; u, v = milieu(d, 640, 699); self.haut[n] = (u+v)/2; u, v = milieu(d, 2, 60); self.bas[n] = (u+v)/2
        l = lambda c: self.forme[c].bounds; q = self.haut
        q['D'] = .5*(l('D')[0]+l('D')[2]); q['L'] = .5*a+10; q['C'] += 8; q['G'] += 4; q['E'] += 2; q['R'] += 6                     # l'œil, pas la règle
        for c in 'CES': self.bas[c] = .5*(l(c)[0]+l(c)[2])+.12*b
        for c in 'KR': self.bas[c] += 4
        pied = {'A': (l('A')[2]-.34*P.F*K-8, 2), 'E': (l('E')[2]-34, 2), 'I': (.5*b-.3*g, 2), 'U': (l('U')[2]-.5*P.F*K, 2)}
        for c in ACCENTUEES:
            s, m = unicodedata.normalize('NFD', c); m = ord(m); n = nom(c); d = self.forme[s]
            if m == 0x327 and c not in 'ÇŞ' or m == 0x326: k, x, y, v = acc[0x326], round(self.bas[s]), 0, 0x326
            elif c == 'Ľ': k = self.forme['caron.alt']; x, y, v = round(a+30-k.bounds[0]), 0, 'alt'
            elif m == 0x327: k, x, y, v = acc[m], round(self.bas[s]), round(self._bas(d, self.bas[s]))-6, None
            elif m == 0x328: k, (x, y), v = acc[m], pied[s], None
            else: k, x, y, v = acc[m], round(self.haut[s]), YH, m
            self._pose(n, U(d, bouge(k, x, y)) if v else creux(U(d, bouge(k, x, y)), ENCRE_S), 'cap', c, s)
            if v: self.compo[n] = (s, {'alt': 'caron.alt', 0x30C: 'caron.cap'}.get(v) or nom(chr(v)), x, y)
        for i in CHIFFRES: self._pose(i+'.tf', self.forme[i], 'chi', None, i+'.tf')
        for bas, haut in (('ß', 'ẞ'), ('ı', 'I'), ('ȷ', 'J'), ('ÿ', 'Ÿ'), ('ſ', 'S')): self.cmap[ord(bas)] = nom(haut)
        for k, n in list(self.cmap.items()):
            p = chr(k).lower()
            if len(p) == 1: self.cmap.setdefault(ord(p), n)
        self.cmap[0x20] = 'space'; self.cmap[0xA0] = 'uni00A0'

    def _bas(self, g, x): return et(g, boite(x-8, -60, x+8, 300)).bounds[1]
    def _pose(self, n, g, sorte, c, corps=None):
        self.forme[n], self.sorte[n], self.corps[n] = g, sorte, corps or n
        if c: self.cmap[ord(c)] = n
