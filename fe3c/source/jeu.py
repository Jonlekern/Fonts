"""Le jeu de caractères : quel signe tape quel dessin. Les majuscules tapent les lettres forgées, les minuscules tapent les lettres simples, de la même hauteur."""
import unicodedata
from fontTools import agl
from formes import U, bouge, et, boite
from signes import dessin, DESSOUS

ACCENTUEES = 'ÀÁÂÃÄÅĀĂĄÇĆĊČĎÈÉÊËĒĖĘĚĞĠĢÌÍÎÏĪĮİĶĹĻĽŃŅŇÑÒÓÔÕÖŌŐŔŘŚŞŠȘŤȚÙÚÛÜŪŮŰŲŴẀẂẄÝŶŸỲŹŻŽ'
ACCENTUEES += ''.join(c.lower() for c in ACCENTUEES if len(c.lower()) == 1)
CHASSANTS = {'`': 0x300, '´': 0x301, 'ˆ': 0x302, '˜': 0x303, '¯': 0x304, '˘': 0x306, '˙': 0x307, '¨': 0x308, '˚': 0x30A, '˝': 0x30B, 'ˇ': 0x30C, '¸': 0x327, '˛': 0x328}
YH = {True: 784, False: 752}                       # là où se pose un accent : plus haut sur une lettre forgée, à cause des pointes
YB = {True: -34, False: 0}
NOM = {'ẞ': 'uni1E9E', 'Đ': 'Dcroat', 'đ': 'dcroat'}
CHIFFRES = 'zero one two three four five six seven eight nine'.split()


def nom(c): return NOM.get(c) or agl.UV2AGL.get(ord(c)) or 'uni%04X' % ord(c)


class Jeu:
    """forme[n] : le dessin ; sorte[n] : cap, chi, sig, acc ; corps[n] : la lettre qui porte n ; compo[n] : (lettre, accent, x, y) quand rien ne se touche.
    court : [(lettre, la même au pied court)], quand la suivante est dans pieds.
    haut[n], bas[n] : le milieu de la lettre, là où se posent les accents du dessus et du dessous, à la hauteur yh[n], yb[n]. simple : [(forgée, simple)]."""
    def __init__(self, T, rivets=True):
        self.T = T; self.LETTRES, chiffres, SIGNES, ACCENTS, caron_alt, COURTS = dessin(T, rivets); self.court = []; self.pieds = [nom(c) for c in self.LETTRES if c in 'AMaÆæ']
        self.forme, self.sorte, self.corps, self.compo, self.cmap, self.haut, self.bas, self.yh, self.yb = ({} for _ in range(9))
        for c, f in self.LETTRES.items(): self._pose(nom(c), f(), 'cap', c)
        for i, f in enumerate(chiffres): self._pose(CHIFFRES[i], f(), 'chi', str(i))
        for c, f in SIGNES.items(): self._pose(nom(c), f(), 'sig', c)
        for m, f in ACCENTS.items(): self._pose(nom(chr(m)), f(), 'acc', chr(m))
        self._pose('caron.alt', caron_alt(), 'acc', None); self._pose('caron.cap', ACCENTS[0x30C](), 'acc', None)      # Ľ prend une griffe, toutes les autres gardent le vrai caron, même en minuscule
        for c, m in CHASSANTS.items(): self._pose(nom(c), bouge(ACCENTS[m](), 0, 0 if m in DESSOUS else 560), 'sig', c)
        def milieu(g, y0, y1): b = et(g, boite(-900, y0, 1500, y1)).bounds; return b[0], b[2]
        def creux(g, x0=-900):                                                                                        # le point le plus bas de la lettre, à droite de x0
            h = et(g, boite(x0, -90, 1500, 200)); y = h.bounds[1]; b = et(h, boite(x0, y-1, 1500, y+1)).bounds; return (b[0]+b[2])/2
        def col(q): a, b = milieu(q, 14, 18); return (a+b)/2                                                          # le milieu du haut d'un crochet
        for c in self.LETTRES:
            n = nom(c); g = self.forme[n]; f = c.isupper(); a, b = milieu(g, 560, 690); self.haut[n] = (a+b)/2; a, b = milieu(g, 4, 120); self.bas[n] = (a+b)/2; self.yh[n], self.yb[n] = YH[f], YB[f]
            if c in 'LlJj': self.haut[n] = 8                                                                          # au-dessus du montant
            if c in 'Dd': self.haut[n] += 10
        for c in ACCENTUEES:
            l, m = unicodedata.normalize('NFD', c); m = ord(m); n, o = nom(c), nom(l); g = self.forme[o]; f = l.isupper()
            if m == 0x327 and c not in 'ÇŞçş' or m == 0x326: q, x, y, v = ACCENTS[0x326](), round(self.bas[o]), YB[f], nom('\u0326')
            elif c in 'Ľľ': q = caron_alt(); x, y, v = round(T/2+44-q.bounds[0]), 0, 'caron.alt'
            elif m == 0x327: q, v = ACCENTS[m](), None; x, y = creux(g)-col(q), 0                                     # soudée au bas de la lettre
            elif m == 0x328: q, v = ACCENTS[m](), None; L = l.upper(); x, y = {'A': (milieu(g, 0, 2)[1]-62, 0), 'E': (milieu(g, 90, 100)[1]-84, 96+.35*(T-54)-T/2), 'I': (creux(g, g.bounds[2]/2)-col(q) if f else 0, 0), 'U': (creux(g)-col(q)+14, -4)}[L]
            else: q, x, y, v = ACCENTS[m](), round(self.haut[o]), YH[f], 'caron.cap' if m == 0x30C else nom(chr(m))
            if o == 'i' and m == 0x328:                                                                               # sous une barre droite : le crochet prend la largeur de la barre
                a, b = milieu(q, -1, 0); k = T/(b-a); q = U(et(bouge(q, -k*(a+b)/2, 0, k), boite(-500, -500, 500, 0)), boite(-T/2, -.5, T/2, 9))
            self._pose(n, U(g, bouge(q, x, y)), 'cap', c, o)
            if v: self.compo[n] = (o, v, x, y)
            if o in 'Aa': self.pieds.append(n)
        for c, f in COURTS.items(): self._pose(c+'.court', f(), 'cap', None); self.court.append((c, c+'.court')); self.haut[c+'.court'], self.bas[c+'.court'] = self.haut[c], self.bas[c]
        for n, (o, v, x, y) in list(self.compo.items()):
            if o in COURTS: k = o+'.court'; self._pose(n+'.court', U(self.forme[k], bouge(self.forme[v], x, y)), 'cap', None, k); self.compo[n+'.court'] = (k, v, x, y); self.court.append((n, n+'.court'))
        for i in CHIFFRES: self._pose(i+'.tf', self.forme[i], 'chi', None, i+'.tf')
        for c, k in (('ı', 'i'), ('ȷ', 'j'), ('ſ', 's')): self.cmap[ord(c)] = k
        self.cmap[0x20] = 'space'; self.cmap[0xA0] = 'uni00A0'
        self.simple = [(n, self.cmap[ord(chr(k).lower())]) for k, n in sorted(self.cmap.items()) if chr(k).isupper() and len(chr(k).lower()) == 1 and ord(chr(k).lower()) in self.cmap]

    def _pose(self, n, g, sorte, c, corps=None):
        assert n not in self.forme, n
        self.forme[n], self.sorte[n], self.corps[n] = g, sorte, corps or n
        if c: self.cmap[ord(c)] = n
