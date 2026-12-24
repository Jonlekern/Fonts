#!/usr/bin/env python3
"""6. Globi : trait rond d'une seule graisse, formes géométriques. Un fil de 3 unités engraissé de chaque côté.
Chaque signe vit dans une pastille ronde : les capitales, les chiffres et les signes dans une grande pastille,
les minuscules (des petites capitales) dans une pastille plus petite.

  python3 -B globi.py        vérifie que tous les glyphes tiennent dans leur pastille
"""
import math
from shapely.geometry import LineString
from shapely import affinity
from geo import H, union, rect, bezier, arc, chaine, polygones
from baton import Baton, renverse, miroir
from lettres import Filaire, CORPS, corps_de
import jeu

RAYON = 78.125          # le rayon de la pastille d'une capitale : la lettre fait 64 % du diamètre
MARGE = 6.5             # l'encre reste au moins à cette distance du bord de la pastille

# la part de la plume que garde chaque signe (1 = le trait des lettres)
PLUMES = {
    'at': 0.50, 'percent': 0.60, 'ampersand': 0.80, 'section': 0.66, 'numbersign': 0.62, 'asterisk': 0.58,
    'copyright': 0.44, 'registered': 0.44, 'trademark': 0.50, 'ordfeminine': 0.54, 'ordmasculine': 0.54, 'degree': 0.52,
    'braceleft': 0.70, 'braceright': 0.70, 'parenleft': 0.78, 'parenright': 0.78, 'bracketleft': 0.78, 'bracketright': 0.78,
    'less': 0.74, 'greater': 0.74, 'plus': 0.78, 'minus': 0.78, 'equal': 0.66, 'multiply': 0.74, 'divide': 0.66,
    'asciicircum': 0.66, 'asciitilde': 0.70, 'guillemotleft': 0.70, 'guillemotright': 0.70, 'guilsinglleft': 0.70,
    'guilsinglright': 0.70, 'bar': 0.78, 'slash': 0.80, 'backslash': 0.80, 'underscore': 0.70, 'quotedbl': 0.80,
    'quotesingle': 0.80, 'quoteleft': 0.84, 'quoteright': 0.84, 'quotedblleft': 0.84, 'quotedblright': 0.84,
    'quotesinglbase': 0.84, 'quotedblbase': 0.84, 'dollar': 0.88, 'cent': 0.88, 'yen': 0.72, 'Euro': 0.80, 'sterling': 0.92,
    'paragraph': 0.74, 'hyphen': 0.90, 'endash': 0.86, 'emdash': 0.86,
}
# l'épaisseur du trait des accents (celui des lettres fait 18,6) : sur une capitale, sur une petite capitale.
# Pleins pour les traits simples, plus fins pour ceux qui ont un creux à garder.
# Sur une petite capitale (trait de 17,7), l'accent garde la même part du trait de sa lettre que sur une capitale :
# plus fin, il paraissait maigre. Sauf l'anneau, qui doit garder son œil, et la cédille et l'ogonek, qui touchent
# presque le bas de la pastille.
TRAITS = {'acutecomb': (9.6, 9.1), 'gravecomb': (9.6, 9.1), 'uni030B': (9.2, 8.7), 'uni0307': (11.1, 10.5),
          'uni0308': (10.8, 10.3), 'uni0326': (10.8, 10.3), 'caron.alt': (10.8, 10.3), 'uni0302': (9.6, 9.1),
          'uni030C': (9.6, 9.1), 'tildecomb': (9.2, 8.7), 'uni0304': (10.2, 9.7), 'uni0306': (8.9, 8.5),
          'uni030A': (7.4, 6.0), 'uni0327': (8.4, 7.2), 'uni0328': (8.4, 7.2)}
# l'encre de ces signes va de ... à ... (unités visibles) : resserrés pour tenir dans la pastille
CADRES = {'parenleft': (-9.0, 109.0), 'parenright': (-9.0, 109.0), 'bracketleft': (-8.0, 108.0), 'bracketright': (-8.0, 108.0),
          'braceleft': (-9.0, 109.0), 'braceright': (-9.0, 109.0), 'bar': (-9.0, 109.0), 'at': (-1.0, 101.0)}


class BatonGlobi(Baton):
    """Les lettres de Globi : celles du bâton, sauf celles qu'il faut construire autrement pour un trait rond."""

    # ------------------------------------------------------------------ la plume
    def pour(self, nom):
        if nom in TRAITS:
            t = TRAITS[nom][1 if self.Hc < H * 0.9 else 0]
            return self.allege((t - self.S) / (2 * self.r))
        f = PLUMES.get(nom, 1.0)
        return self.allege(f) if f != 1.0 else self

    def demi(self):
        """La moitié de la graisse visible."""
        return self.gr / 2.0

    def axe(self, pts):
        """Un trait de la graisse courante dont l'axe passe par ces points visibles ; bouts ronds centrés sur les bouts."""
        return LineString([(self.nx(x), self.ny(y)) for x, y in pts]).buffer(self.S / 2.0, quad_segs=6)

    def recadre(self, g, y0, y1):
        """Étire une forme nominale pour que son encre aille de y0 à y1 (unités visibles)."""
        b = g.bounds
        n0, n1 = y0 / self.c, (y1 - 2 * self.r) / self.c
        f = (n1 - n0) / (b[3] - b[1])
        return affinity.affine_transform(g, [1, 0, 0, f, 0, n0 - b[1] * f])

    def dessin(self, nom):
        g = super().dessin(nom)
        if nom in CADRES:
            g = self.recadre(g, *CADRES[nom])
        return g

    def _petite(self, nom, haut, trait):
        """Une petite lettre (© ® ™ ª º) : la lettre entière réduite, sans la déformer."""
        f = haut / H
        return affinity.scale(self.dessin(nom), f, f, origin=(0, 0))

    # ------------------------------------------------------------------ les lettres
    def g_Hbar(self):
        """Le Ħ : la traverse descend un peu pour laisser un blanc sous la barre."""
        Hc, hh = self.Hc, self.demi()
        wv = self.w('H', 62) + 2 * self.r
        ym, yb, d = Hc * 0.445, Hc * 0.795, hh * 0.85
        return union(self.axe([(hh, hh), (hh, Hc - hh)]), self.axe([(wv - hh, hh), (wv - hh, Hc - hh)]),
                     self.axe([(hh, ym), (wv - hh, ym)]), self.axe([(hh - d, yb), (wv - hh + d, yb)]))

    def g_Eth(self):
        """Le Ð : la barre dépasse franchement à gauche du fût ; trop courte, un trait rond n'y ferait qu'une bosse."""
        S, B = self.S, self.B
        w = self.w('D', 64)
        y = H * 0.52
        return union(self.D(), rect(-10.0, y - B / 2, S + (w - 2 * S) * 0.36, y + B / 2))

    def g_Lslash(self):
        """Le Ł : une vraie barre en travers du fût, plus longue à droite, là où le L laisse de la place."""
        Hc, hh = self.Hc, self.demi()
        ym = Hc * 0.50
        return union(self.L(), self.axe([(hh - 10.5, ym - 5.6), (hh + 18.0, ym + 9.6)]))

    def g_AE(self):
        """Le Æ : plus large que celui du bâton, la pointe du A en retrait du fût, pour garder un vrai blanc dessous."""
        Hc, hh = self.Hc, self.demi()
        xs = self.w('AE', 50)                              # le fût du E (son bord gauche, au fil)
        xf = xs + self.S / 2 + self.r                      # son axe
        xa = xf - self.w('AE.pointe', 11.0)                # la pointe du A, en retrait
        yb = self.c * (H * self.ybar + self.B * self.abar / 2) + self.r     # la barre, à la hauteur de celle du A
        xb = hh + (xa - hh) * (yb - hh) / (Hc - 2 * hh)    # là où elle quitte la jambe
        E = affinity.scale(self.E(), self.w('AE.bras', 0.94), 1.0, origin=(0, 0))     # un E aux bras un peu plus courts
        return union(affinity.translate(E, xs, 0), self.axe([(hh, hh), (xa, Hc - hh), (xf, Hc - hh)]),
                     self.axe([(xb, yb), (xf - 1.0, yb)]))

    def g_OE(self):
        """Le Œ : un demi-O plus étroit que le O, pour tenir dans la pastille."""
        S, B = self.S, self.B
        wo = self.w('OE', 78)
        xs = wo * 0.50 + 3.0                               # le fût du E
        demi = self.anneau(wo, a0=90.0, a1=270.0)
        return union(demi, rect(wo / 2.0 - 0.5, H - B, xs + S * 0.5, H), rect(wo / 2.0 - 0.5, 0, xs + S * 0.5, B),
                     affinity.translate(self.E(), xs, 0))

    def g_Germandbls(self):
        """Le ẞ : un B à l'épaule ronde, dont la taille et le pied ne rejoignent pas le fût."""
        Hc, hh = self.Hc, self.demi()
        wv = self.w('Germandbls', 58) + 2 * self.r
        haut, ym = Hc - hh, Hc * 0.50                      # l'axe du haut, la taille
        re = min(15.0, haut - ym)                          # le rayon de l'épaule
        x2 = wv * 0.875 - hh                                # l'axe du flanc droit, en haut
        xr = wv - hh                                       # et en bas
        xm = 2 * hh + 7.5 + hh                             # la taille s'arrête à 7,5 du fût
        ry = (haut - ym) / 2
        xb = xr - ry * 1.08                                # le centre du bol du bas
        trait = chaine([(hh, hh), (hh, haut - re)], arc(hh + re, haut - re, re, re, 180, 90),
                       arc(xm, ym + ry, x2 - xm, ry, 90, -90),                # le bol du haut, jusqu'à la taille
                       [(xb, ym)], arc(xb, (ym + hh) / 2, xr - xb, (ym - hh) / 2, 90, -90),
                       [(xm + 1.0, hh)])
        return self.axe(trait)

    # ------------------------------------------------------------------ les chiffres
    def g_four(self):
        """Le 4 : un seul trait plié deux fois, assez large pour garder son blanc."""
        Hc, hh = self.Hc, self.demi()
        wv = self.w('quatre', 64) + 2 * self.r
        xs = wv - hh - 7.5                                 # l'axe du fût
        yb = Hc * 0.265                                    # l'axe de la barre
        return self.axe([(wv - hh, yb), (hh, yb), (xs, Hc - hh), (xs, hh)])

    def g_six(self):
        """Le 6 : un bol rond et une hampe droite qui s'en détache en tangente."""
        Hc, hh = self.Hc, self.demi()
        wv = self.wc() + 2 * self.r
        hb = Hc * 0.655                                    # la hauteur du bol
        cx, cy, rx, ry = wv / 2, hb / 2, wv / 2 - hh, hb / 2 - hh
        xt, yt = wv * 0.665, Hc - hh                       # le bout de la hampe

        def ecart(a):                                      # nul quand la droite (bout, point du bol) est tangente au bol
            t = math.radians(a)
            ex, ey = cx + rx * math.cos(t), cy + ry * math.sin(t)
            return abs((xt - ex) * (ry * math.cos(t)) - (yt - ey) * (-rx * math.sin(t)))
        a0 = min((90 + i * 0.25 for i in range(440)), key=ecart)
        return self.axe(chaine([(xt, yt)], arc(cx, cy, rx, ry, a0, a0 + 360, 4.0)))

    def g_nine(self):
        return renverse(self.g_six(), self.wc() / 2.0, H / 2.0)

    # ------------------------------------------------------------------ les signes
    def g_ellipsis(self):
        return self.cote_a_cote(self.g_period(), 3, 9.5)

    def g_quoteleft(self):
        """Le guillemet ouvrant penche à l'envers du fermant : d'un trait rond, rien d'autre ne les distingue."""
        return miroir(self.g_quoteright())

    def g_underscore(self):
        hh = self.demi()
        l = self.Hc * 0.60 * self.lg
        return self.axe([(hh, -9.5), (l - hh, -9.5)])

    def g_paragraph(self):
        """Le ¶ : un bol ouvert et deux fûts, assez large pour que l'œil du bol et le blanc entre les fûts restent
        de vrais blancs. Celui du bâton, à ce trait, n'en gardait que deux fentes."""
        Hc, hh = self.Hc, self.demi()
        oeil, blanc = 11.0, 9.5
        x1 = 3 * hh + oeil                                 # l'axe du premier fût : il ferme le bol
        x2 = x1 + 2 * hh + blanc                           # celui du second
        haut, bas = Hc - hh, hh - 5.0
        ry = (haut - Hc * 0.47) / 2                        # le bol descend un peu plus bas que le milieu
        return union(self.axe(chaine([(x2, bas), (x2, haut), (x1, haut)], arc(x1, haut - ry, x1 - hh, ry, 90, 270, 6.0))),
                     self.axe([(x1, haut), (x1, bas)]))

    def g_ampersand(self):
        """Le & : le même tracé que celui du bâton, la boucle du haut plus large. D'un trait rond, elle se bouchait
        presque et le signe paraissait décapité à côté de son grand bol."""
        B = self.B
        w = self.w('ampersand', 70)
        T, Bo = H + self.o - B / 2.0, -self.o + B / 2.0
        P = lambda fx, y: (w * fx, y)
        pts = chaine(
            bezier(P(0.93, 49), P(0.90, 21), P(0.66, Bo), P(0.42, Bo), 18),
            bezier(P(0.42, Bo), P(0.17, Bo), P(0.055, 13), P(0.065, 28), 14),
            bezier(P(0.065, 28), P(0.075, 43), P(0.31, 51), P(0.48, 60), 14),
            bezier(P(0.48, 60), P(0.62, 67), P(0.715, 73), P(0.71, 82), 10),
            bezier(P(0.71, 82), P(0.705, 95), P(0.57, T), P(0.45, T), 10),
            bezier(P(0.45, T), P(0.30, T), P(0.19, 94), P(0.19, 82), 10),
            bezier(P(0.19, 82), P(0.19, 69), P(0.34, 58), P(0.50, 45), 12),
            [P(0.50, 45), P(1.02, -6)])
        g = self.trace(pts, 0.96)
        return g.intersection(rect(-50, -self.o - 0.01, 2 * w, H + 20))

    def _hampes(self, g, haut, d=11.0):
        """Deux bouts de hampe qui dépassent d'un signe, en haut et en bas (le $ et le ¢)."""
        S, b = self.S, g.bounds
        cx, dn = (b[0] + b[2]) / 2, d / self.c
        return union(g, rect(cx - S / 2, haut - S, cx + S / 2, haut + dn), rect(cx - S / 2, -dn, cx + S / 2, S))

    def g_dollar(self):
        return self._hampes(self.Sl(), H)

    def g_cent(self):
        f = 0.80
        return self._hampes(affinity.scale(self.g_C(), 0.86, f, origin=(0, 0)), H * f, 10.0)

    def g_Euro(self):
        Hc, hh = self.Hc, self.demi()
        wv = self.w('C', 76) + 2 * self.r
        e = hh + 4.0                                       # demi-écart entre les axes des deux barres
        return union(self.g_C(), self.axe([(hh - 7.0, Hc / 2 + e), (wv * 0.60 - hh, Hc / 2 + e)]),
                     self.axe([(hh - 7.0, Hc / 2 - e), (wv * 0.56 - hh, Hc / 2 - e)]))

    def g_yen(self):
        hh = self.demi()
        y = self.g_Y()
        cx = (y.bounds[0] + y.bounds[2]) / 2 + self.r
        l = 21.0
        y1 = hh + 7.0                                      # l'axe de la barre du bas : le fût dépasse dessous
        y2 = y1 + 2 * hh + 5.5
        return union(y, self.axe([(cx - l + hh, y1), (cx + l - hh, y1)]), self.axe([(cx - l + hh, y2), (cx + l - hh, y2)]))

    def _ordinal(self, lettre):
        """ª º : la petite lettre en haut, soulignée."""
        Hc, hh = self.Hc, self.demi()
        f = 0.46
        l = affinity.scale(self.dessin(lettre), f, f, origin=(0, 0))
        hl = f * H * self.c + 2 * self.r                   # sa hauteur visible
        l = self.monte(l, Hc - hl)
        wl = l.bounds[2] - l.bounds[0] + 2 * self.r        # sa largeur visible
        yb = Hc - hl - 4.5 - hh
        return union(l, self.axe([(hh + wl * 0.04, yb), (wl * 0.96 - hh, yb)]))

    def g_trademark(self):
        Hc = self.Hc
        f = 0.40
        t = affinity.scale(self.dessin('T'), f * 0.92, f, origin=(0, 0))
        m = affinity.scale(self.dessin('M'), f * 0.92, f, origin=(0, 0))
        m = affinity.translate(m, t.bounds[2] + 2 * self.r + 4.5, 0)
        return self.monte(union(t, m), Hc - (f * H * self.c + 2 * self.r))

    # ------------------------------------------------------------------ les accents (autour de l'ancre, y = 0 au ras de la lettre)
    AIGU = (1.16, 8.4)      # l'aigu et le grave : leur hauteur (part de celle des accents), et de combien ils penchent
    AIGUS = (1.0, 6.8)      # les mêmes mesures pour chacun des deux traits du double aigu

    def _q(self):
        """L'échelle des accents : 1 sur une capitale, 0,8 sur une petite capitale."""
        return self.Hc / H

    def _aigu(self, sens=1, x=0.0, mesure=None):
        """Un trait penché, plus haut que les autres accents parce qu'il est mince."""
        a, hh = self.acc, self.demi()
        haut, penche = mesure or self.AIGU
        g, h = a['g'], a['h'] * haut
        d = penche * self._q() * sens                      # de combien le haut penche
        return self.axe([(x - d / 2, g + hh), (x + d / 2, g + h - hh)])

    def g_uni030B(self):
        """Le double aigu : deux aigus, moins hauts parce qu'à deux ils vont plus loin sur le côté."""
        a, hh = self.acc, self.demi()
        pente = math.atan2(self.AIGUS[1] * self._q(), a['h'] * self.AIGUS[0] - 2 * hh)
        e = (2 * hh + a['fin']) / math.cos(pente) / 2      # demi-pas entre les deux traits
        return union(self._aigu(1, -e, self.AIGUS), self._aigu(1, e, self.AIGUS))

    def _chapeau(self, sens=1):
        a, hh = self.acc, self.demi()
        g, h, l = a['g'], a['h'] * (1.0 if sens > 0 else 0.93), a['l'] * 0.85
        if self.Hc < 95.0:                                 # une petite capitale : plus pointu, sinon il se lit comme un macron
            h, l = h * 1.10, l * 0.94
        bas, haut = g + hh, g + h - hh
        if sens < 0:
            bas, haut = haut, bas
        return self.axe([(-l + hh, bas), (0, haut), (l - hh, bas)])

    def g_uni0308(self):
        a = self.acc
        d = self.gr * 1.10
        e = max(a['fin'], 3.6 * self._q())
        return union(self.v_pt(-(d + e) / 2, a['g'] + d / 2, d), self.v_pt((d + e) / 2, a['g'] + d / 2, d))

    def g_uni0307(self):
        d = self.gr * 1.18
        return self.v_pt(0, self.acc['g'] + d / 2, d)

    def g_uni0304(self):
        a, hh = self.acc, self.demi()
        l = a['l'] * 0.90
        return self.axe([(-l + hh, a['g'] + hh + 0.5), (l - hh, a['g'] + hh + 0.5)])

    def g_tildecomb(self):
        a, hh = self.acc, self.demi()
        l, ht = a['l'] * 1.0, max(a['h'] * 0.86, 2 * hh + 5.0 * self._q())
        ym, amp = a['g'] + ht / 2, ht / 2 - hh              # l'axe ondule de ± amp autour de ym
        pts = chaine(bezier((-l + hh, -0.55), (-l * 0.62, 1.9), (-l * 0.24, 1.5), (0, 0), 14),
                     bezier((0, 0), (l * 0.24, -1.5), (l * 0.62, -1.9), (l - hh, 0.55), 14))
        m = max(abs(y) for x, y in pts)
        return self.axe([(x, ym + y / m * amp) for x, y in pts])

    def g_uni0306(self):
        a, hh = self.acc, self.demi()
        l, hb = a['l'] * 0.84, max(a['h'] * 0.80, 2 * hh + 4.2 * self._q())
        return self.axe(arc(0, a['g'] + hb - hh, l - hh, hb - 2 * hh, 180, 360, 6.0))

    def g_uni030A(self):
        a, hh = self.acc, self.demi()
        R = a['anneau']
        g = a['g'] - 1.5 * self._q()                       # l'anneau descend un peu plus près de la lettre
        return self.axe(arc(0, g + R, R - hh, R - hh, 0, 360, 8.0))

    def g_uni0326(self):
        """La virgule souscrite : un petit trait penché."""
        a, hh, q = self.acc, self.demi(), self._q()
        haut, bas = -a['g'] * 0.9 - hh, -a['g'] * 0.9 - 15.0 * q + hh
        return self.axe([(2.4 * q, haut), (-2.4 * q, bas)])

    def g_uni0327(self):
        """La cédille : un col, puis un crochet ouvert à gauche."""
        hh, q = self.demi(), self._q()
        rc = hh + 2.6 * q                                  # le rayon de l'axe du crochet
        yc = -3.0 * q - rc
        return self.axe(chaine([(1.2 * q, 2.0), (0.4 * q, -3.0 * q)], arc(0.4 * q, yc, rc, rc, 90, -145, 9.0)))

    def g_uni0328(self):
        """L'ogonek : part du pied de la lettre, creuse à gauche, finit en remontant à droite."""
        q = self._q()
        P = lambda x, y: (x * q, y * q)
        return self.axe(chaine(bezier((0.5, 3.0 / q), P(-4.5, -1.2), P(-8.4, -5.8), P(-5.0, -9.3), 12),
                               bezier(P(-5.0, -9.3), P(-3.2, -11.2), P(-0.4, -11.7), P(2.4, -10.4), 8)))

    def g_caron_alt(self):
        """Le caron en apostrophe du Ľ : un trait pendu en haut à droite du fût (l'ancre est son coin haut gauche).
        Son pied reste à plus d'une unité de l'ancre : plus près du fût, l'encre des deux traits finissait par se frôler."""
        hh, q = self.demi(), self._q()
        return self.axe([(hh + 3.4 * q, -hh), (hh + 1.2 * q, -self.Hc * 0.27 + hh)])


class Globi(Filaire):
    nom = 'globi'
    BATON = BatonGlobi
    R = 7.8
    rond = True
    REGLAGE = dict(S=3, B=3, k=1.0, n=2.0, o=0.0, ybar=0.27, yR=0.47, Ad=1.0, fm=1.0, fb=1.0, abar=1.0, lg=0.92, ouv=40,
                   W={'L': 38, 'A': 74, 'F': 40, 'E': 42, 'U': 60, 'R': 50, 'S': 50, 'T': 60, 'D': 64, 'O': 85.6,
                      'B': 48, 'C': 76, 'G': 82, 'H': 62, 'J': 36, 'K': 54, 'M': 76, 'N': 66, 'P': 46, 'V': 72, 'W': 40.0,
                      'X': 62, 'Y': 66, 'Z': 58, 'chiffre': 52, 'un': 17, 'quatre': 64, 'Germandbls': 58, 'question': 58,
                      'ampersand': 70, 'sterling': 54, 'section': 44, 'hyphen': 36, 'at': 88},
                   s_kw=dict(bout0=20, bout1=20, cote=1.0, echine=1.0),
                   acc=dict(g=5.0, h=17.0, l=20.5, anneau=10.8, fin=3.5))
    # Le M et le W sont étroits pour un tracé géométrique : leurs coins du haut doivent passer sous le reflet de la
    # pastille, et le pied droit du M rester dans le rouge. Plus larges, ils chassaient le reflet sur le côté.
    # largeurs propres aux petites capitales (le Æ y raccourcit les bras de son E pour garder le blanc de son A)
    PETITES = {'W': 37.2, 'M': 71.0, 'AE': 49.0, 'AE.pointe': 14.0, 'AE.bras': 0.88}
    # de combien le centre de la pastille monte (le glyphe descend d'autant) selon l'endroit où s'accroche l'accent :
    # (sous une capitale, sous une petite capitale). L'ogonek est léger : la lettre monte à peine plus que pour une
    # cédille, sinon elle paraît perchée et le coin du Ų bute contre le reflet. Sauf le A, dont l'ogonek pend tout au
    # bout d'un pied large, là où la pastille remonte : il lui faut plus de place dessous.
    DECALAGE = {'haut': (6.5, 5.0), 'bas': (-4.5, -3.5), 'ogonek': (-6.0, -4.0), 'coin': (0.0, 0.0)}
    OGONEK_DU_A = (-9.5, -7.5)

    def __init__(self):
        super().__init__()
        a = self.b.acc
        petit = dict(g=a['g'] * 0.85, h=a['h'] * 0.8, l=a['l'] * 0.8, anneau=a['anneau'] * 0.80, fin=a['fin'] * 0.9)
        large = dict(self.REGLAGE['W'], **self.PETITES)       # les plus larges se serrent un peu dans la petite pastille
        self.batons['pet'] = self.b.variante(Hc=H * CORPS['pet'], r=self.R * 0.94, acc=petit, W=large)
        self.bp = self.batons['pet']
        self._formes = {}

    def forme(self, dessin, petit=False):
        cle = (dessin, corps_de(petit))
        if cle not in self._formes:
            self._formes[cle] = super().forme(dessin, petit)
        return self._formes[cle]

    def ancres(self, g, petit=False):
        """Les ancres communes ; l'ogonek s'accroche à l'axe du dernier trait du pied, pas à son bord."""
        a = super().ancres(g, petit)
        b = g.bounds
        pied = g.intersection(rect(b[0] - 1, -30, b[2] + 1, self.hauteur(petit) * 0.10))
        if not pied.is_empty:
            demi = self.batons[corps_de(petit)].gr / 2.0
            a['ogonek'] = (max(pied.bounds[2] - demi, (pied.bounds[0] + pied.bounds[2]) / 2), 0.0)
        return a

    # ------------------------------------------------------------------ les glyphes : l'accent d'une minuscule est plus petit
    def pose(self, nom):
        rec = super().pose(nom)
        if self.flottant(rec) and rec['dessin'] not in jeu.DESSOUS:
            # une marque flottante du dessus se pose sur la petite capitale d'avant : laissée sur la ligne de pied,
            # elle tombait dans la lettre (un O suivi d'un macron se lisait Q)
            rec['dy'] = self.hauteur('pet')
        elif self.flottant(rec) and rec['dessin'] == 'uni0327':
            # la cédille pend jusqu'au bord de la petite pastille. Dans un glyphe accentué, la lettre monte pour lui
            # faire place ; ici la lettre ne bouge pas : c'est la cédille qui monte d'autant, soudée au pied.
            # La virgule souscrite, détachée, reste où elle est : plus haut, elle toucherait la lettre.
            rec['dy'] = -self.DECALAGE['bas'][1]
        if rec['sorte'] == 'compose':
            rec['marque_corps'] = 'pet' if rec['petit'] else 'cap'
            if rec['ancre'] == 'haut' and rec['base'] in ('D', 'R'):
                # le haut de ces lettres n'est plat qu'à gauche : l'accent revient vers le milieu
                b = self.forme(rec['base'], rec['corps']).bounds
                rec['dx'] = 0.45 * rec['dx'] + 0.55 * (b[0] + b[2]) / 2
            elif rec['ancre'] == 'haut' and rec['base'] == 'L':
                rec['dx'] += 0.16 * self.batons[rec['corps']].gr           # l'aigu part de l'axe du fût
        return rec

    @staticmethod
    def flottant(rec):
        """Une marque flottante : un accent sans chasse, qui se pose sur la lettre d'avant."""
        return rec['sorte'] == 'accent' and not rec['chasse']

    def glyphe(self, nom):
        rec = self.pose(nom)
        if self.flottant(rec):                                  # elle a la taille de l'accent d'une petite capitale
            return affinity.translate(self.forme(rec['dessin'], 'pet'), rec['dx'], rec['dy'])
        if rec['sorte'] != 'compose':
            return super().glyphe(nom)
        return union(self.forme(rec['base'], rec['corps']),
                     affinity.translate(self.forme(rec['marque'], rec['marque_corps']), rec['dx'], rec['dy']))

    def glyphe_ame(self, nom):
        rec = self.pose(nom)
        if self.flottant(rec):
            return affinity.translate(self.ame(rec['dessin'], 'pet'), rec['dx'], rec['dy'])
        if rec['sorte'] != 'compose':
            return super().glyphe_ame(nom)
        return union(self.ame(rec['base'], rec['corps']),
                     affinity.translate(self.ame(rec['marque'], rec['marque_corps']), rec['dx'], rec['dy']))

    # ------------------------------------------------------------------ la pastille
    def pastille(self, nom):
        """La pastille d'un glyphe, dans le repère de glyphe(nom) : (cx, cy, rayon) ; None pour un glyphe vide.
        Un glyphe accentué se décale d'un bloc dans sa pastille : il descend sous un accent, il monte sur une cédille.
        Une marque flottante n'a pas de pastille à elle : elle se pose dans celle de la petite capitale d'avant."""
        rec = self.pose(nom)
        if rec['sorte'] == 'vide' or self.flottant(rec):
            return None
        if rec['sorte'] == 'accent':
            return (0.0, H / 2, RAYON)
        f = CORPS['pet'] if rec['petit'] else 1.0
        if rec['sorte'] == 'dessin':
            b = self.forme(rec['dessin'], rec['corps']).bounds
            return ((b[0] + b[2]) / 2, H * f / 2, RAYON * f)
        b = self.forme(rec['base'], rec['corps']).bounds
        monte = self.OGONEK_DU_A if (rec['ancre'], rec['base']) == ('ogonek', 'A') else self.DECALAGE[rec['ancre']]
        return ((b[0] + b[2]) / 2, H * f / 2 + monte[1 if rec['petit'] else 0], RAYON * f)

    def marge(self, nom):
        """Ce qui reste entre l'encre d'un glyphe et le bord de sa pastille (None pour un glyphe vide)."""
        p = self.pastille(nom)
        if p is None:
            return None
        cx, cy, R = p
        loin = max(math.hypot(x - cx, y - cy) for q in polygones(self.glyphe(nom)) for x, y in q.exterior.coords)
        return R - loin


def controle():
    """Liste les glyphes qui débordent de leur pastille (moins de MARGE unités du bord)."""
    st = Globi()
    marges, sans = {}, []
    for nom in jeu.GLYPHES:
        m = st.marge(nom)
        if m is None:
            sans.append(nom)
        else:
            marges[nom] = m
    serres = sorted((m, n) for n, m in marges.items() if m < MARGE)
    print('%d glyphes dans une pastille, %d sans (%s)' % (len(marges), len(sans), ' '.join(sans)))
    print('marge la plus petite : %.1f (%s)' % min((m, n) for n, m in marges.items()))
    for m, n in serres:
        print('  DÉBORDE  %-16s marge %.1f' % (n, m))
    print('les plus justes :', ', '.join('%s %.1f' % (n, m) for m, n in sorted((m, n) for n, m in marges.items())[:14]))
    return not serres


if __name__ == '__main__':
    import sys
    sys.exit(0 if controle() else 1)
