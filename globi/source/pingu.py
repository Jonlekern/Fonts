#!/usr/bin/env python3
"""5. Pingu : étroite et haute, d'une seule graisse, coins carrés. Un fil de 2 unités engraissé de chaque côté ;
le même fil, à peine épaissi, donne le filet rouge creusé au milieu du trait.

Le trait est si gras (23 pour une capitale de 100) que les blancs intérieurs ne sont que des fentes : les lettres à
plusieurs traits (M, W, G, Œ...) sont reconstruites ici, plus larges, d'un fil propre et continu.
"""
import math
from shapely import affinity
from shapely.geometry import LineString, Polygon
from geo import H, union, rect, chaine, bezier, super_pt, polygones
from baton import Baton, ACCENTS, miroir
from lettres import Filaire, CORPS, corps_de
import jeu

# la part de la plume que garde chaque signe (1 = le trait des lettres) : un signe compliqué maigrit plutôt que de se boucher
PLUMES = {
    'at': 0.60, 'percent': 0.60, 'ampersand': 0.72, 'section': 0.70, 'numbersign': 0.62, 'asterisk': 0.60,
    'copyright': 0.42, 'registered': 0.42, 'trademark': 0.42, 'ordfeminine': 0.42, 'ordmasculine': 0.42, 'degree': 0.60,
    'braceleft': 0.70, 'braceright': 0.70, 'parenleft': 0.78, 'parenright': 0.78, 'bracketleft': 0.78, 'bracketright': 0.78,
    'less': 0.74, 'greater': 0.74, 'plus': 0.78, 'minus': 0.78, 'equal': 0.66, 'multiply': 0.74, 'divide': 0.60,
    'asciicircum': 0.66, 'asciitilde': 0.70, 'guillemotleft': 0.70, 'guillemotright': 0.70, 'guilsinglleft': 0.70,
    'guilsinglright': 0.70, 'bar': 0.78, 'slash': 0.80, 'backslash': 0.80, 'underscore': 0.70, 'quotedbl': 0.80,
    'quotesingle': 0.80, 'quoteleft': 0.84, 'quoteright': 0.84, 'quotedblleft': 0.84, 'quotedblright': 0.84,
    'quotesinglbase': 0.84, 'quotedblbase': 0.84, 'dollar': 0.90, 'cent': 0.90, 'yen': 0.80, 'Euro': 0.80, 'sterling': 0.92,
    'paragraph': 0.66, 'hyphen': 0.90, 'endash': 0.86, 'emdash': 0.86, 'bullet': 1.30,
    # les accents : un trait de 15 ; l'anneau, qui doit garder son trou, est le seul vraiment maigre
    'gravecomb': 0.62, 'acutecomb': 0.62, 'uni0302': 0.62, 'uni030C': 0.62, 'uni0304': 0.62, 'uni0307': 0.62, 'uni0308': 0.62,
    'uni0326': 0.62, 'caron.alt': 0.62, 'tildecomb': 0.60, 'uni0306': 0.60, 'uni030B': 0.60, 'uni0327': 0.60, 'uni0328': 0.60,
    'uni030A': 0.34,
}


class BatonPingu(Baton):
    """Les lettres de Pingu : celles du bâton, sauf celles qu'un trait aussi gras oblige à construire autrement.
    Tout est décrit par le fil : des traits de S unités, dont l'axe est à S/2 des bords du dessin."""

    CARRURE = 2.9                                    # la carrure du fil des ronds (entre le dehors, 3, et le dedans)

    # ------------------------------------------------------------------ outils
    def tube(self, pts, e=None):
        """Un fil le long de points : épaisseur S, bouts coupés d'équerre pile aux points, angles vifs."""
        e = self.S if e is None else e
        return LineString(pts).buffer(e / 2.0, cap_style='flat', join_style='mitre', mitre_limit=4.0)

    def biais(self, p0, p1, y0, y1, x0=-200.0, x1=400.0):
        """Un trait oblique de p0 à p1, large de S à l'horizontale, coupé à plat entre les hauteurs y0 et y1."""
        th = math.atan2(abs(p1[0] - p0[0]), abs(p1[1] - p0[1]) or 1e-6)
        return self.droit(p0, p1, self.S * math.cos(th), rect(x0, y0, x1, y1))

    def rond(self, w, h0=0.0, h1=H):
        """Le fil d'un rond de largeur w, entre h0 et h1 : (cx, cy, rx, ry) de son axe."""
        return w / 2.0, (h0 + h1) / 2.0, w / 2.0 - self.S * 0.515, (h1 - h0) / 2.0 - self.B / 2.0

    def pour(self, nom):
        """La structure qui dessine ce glyphe : la même, ou une plume plus maigre pour les signes et les accents."""
        f = PLUMES.get(nom, 1.0)
        return self.allege(f) if f != 1.0 else self

    def v_biais(self, x0, y0, x1, y1):
        """Un trait oblique à la graisse courante, en unités visibles : son axe va de (x0, y0) à (x1, y1),
        il est coupé à plat en bas (y0) et en haut (y1)."""
        r = self.r
        th = math.atan2(x1 - x0, y1 - y0)
        lh = self.S / math.cos(th) / 2.0                 # la demi-largeur du fil, à l'horizontale
        ya, yb = y0 + r, y1 - r
        xa = x0 + (x1 - x0) * (ya - y0) / (y1 - y0)
        xb = x0 + (x1 - x0) * (yb - y0) / (y1 - y0)
        return Polygon([(self.nx(xa - lh), self.ny(ya)), (self.nx(xa + lh), self.ny(ya)),
                        (self.nx(xb + lh), self.ny(yb)), (self.nx(xb - lh), self.ny(yb))])

    # ------------------------------------------------------------------ les lettres validées, au fil propre
    def U(self):
        """Le même U, d'un seul fil : plus de ressaut là où le bol rejoint les fûts."""
        d = self.S / 2.0
        w = self.w('U', 31)
        ry = min(w / 2.0, 47.0) - d
        pts = chaine([(d, H)], self.sarc(w / 2.0, ry + d, w / 2.0 - d, ry, 180, 360, n=self.CARRURE), [(w - d, H)])
        return self.tube(pts)

    # ------------------------------------------------------------------ les capitales reconstruites
    def g_B(self):
        """Le B du bâton, au bol du haut à peine rentré : son blanc reste une vraie fente."""
        S, B = self.S, self.B
        w = self.w('B', 33)
        ym = H * 0.535
        haut, xh = self.bol(0, ym - B / 2.0, H, w * 0.955, 0.24)
        bas, xb = self.bol(0, 0, ym + B / 2.0, w, 0.26)
        return union(self.fut(0, haut=False, bas=False), haut, bas, rect(0, H - B, xh, H),
                     rect(S / 2.0, ym - B / 2.0, max(xh, xb), ym + B / 2.0), rect(0, 0, xb, B))

    def g_G(self):
        """Un C fermé en bas à droite par un éperon, et une barre courte qui rentre dans la fente."""
        d = self.S / 2.0
        w = self.w('G', 36)
        cx, cy, rx, ry = self.rond(w)
        n = self.CARRURE
        yb = H * 0.46                                # l'axe de la barre
        y_bec = super_pt(cx, cy, rx, ry, 44, n)[1]   # la coupe du bec, à plat comme celle du C
        xd = cx + rx                                 # l'axe de l'éperon
        fente = (w - self.S) - (self.S + 2 * self.r)  # le blanc entre les deux traits
        x_barre = xd - self.r - d - fente * 0.48     # le bout de la barre, vers le milieu de la fente
        pts = chaine(self.sarc(cx, cy, rx, ry, 30, 350, n=n), [(xd, yb), (x_barre + self.r, yb)])
        g = self.tube(pts)
        return g.difference(rect(cx, yb + d, w + 5, y_bec))

    def g_J(self):
        """Un fût, un pied arrondi qui part à gauche et finit coupé droit."""
        d = self.S / 2.0
        w = self.w('J', 16)
        rx, ry = 11.0, 14.0
        xs = w - d
        pts = chaine([(xs, H)], self.sarc(xs - rx, ry + d, rx, ry, 360, 270, n=2.6), [(0.0, d)])
        return self.tube(pts)

    def g_M(self):
        """Deux fûts et un V qui s'arrête bien au-dessus de la ligne de pied : il reste une encoche en haut, deux fentes en bas."""
        S, d = self.S, self.S / 2.0
        w = self.w('M', 52)
        yv = H * 0.38
        return union(rect(0, 0, S, H), rect(w - S, 0, w, H),
                     self.biais((d, H), (w / 2.0, yv), yv, H, 0, w), self.biais((w - d, H), (w / 2.0, yv), yv, H, 0, w))

    def g_W(self):
        """Quatre obliques ; la pointe du milieu s'arrête aux deux tiers de la hauteur pour laisser entrer le blanc.
        Les deux obliques du milieu finissent sur le même trait : leur union y laisse des sommets en double, qu'on retire,
        sans quoi l'engraissement taille la pointe de travers (décalée d'une unité, une encoche plus étroite que l'autre)."""
        d = self.S / 2.0
        w = self.w('W', 63)
        ym = H * 0.66
        xa, xb = w * 0.29, w * 0.71
        return union(self.biais((d, H), (xa, 0), 0, H), self.biais((xa, 0), (w / 2.0, ym), 0, ym),
                     self.biais((w / 2.0, ym), (xb, 0), 0, ym), self.biais((xb, 0), (w - d, H), 0, H)).simplify(0.001)

    def g_Q(self):
        w = self.w('O', 33)
        queue = self.biais((w * 0.50, H * 0.22), (w * 0.82, -H * 0.12), -H * 0.12, H * 0.22)
        return union(self.O(), queue)

    def g_Oslash(self):
        """Le O, et une barre qui ne traverse pas sa fente (elle n'y laisserait que deux éclats de papier) :
        elle sort en haut à droite et en bas à gauche, d'un seul jet qui passerait par le milieu de la lettre."""
        w = self.w('O', 33)
        cx, cy, rx, ry = self.rond(w)
        axe = self.sarc(cx, cy, rx, ry, 0, 360, n=self.CARRURE)
        o = self.tube(axe + [super_pt(cx, cy, rx, ry, 2, self.CARRURE)])
        y1 = H + 6.0 / self.c                        # le milieu du bout dépasse la capitale de 6 unités
        bout = LineString([(cx, cy), (cx + 0.31 * (y1 - cy), y1)]).difference(Polygon(axe))
        bout = self.tube(list(bout.coords))          # de l'axe du rond jusqu'au bout
        return union(o, bout, affinity.rotate(bout, 180, origin=(cx, cy)))

    def g_Eth(self):
        """Le D, et une barre qui sort franchement à gauche du fût et s'y arrête : l'œil reste d'un seul tenant."""
        S = self.S
        y, d = H * 0.52, self.B * self.fm * 0.46
        return union(self.D(), rect(-9.0, y - d, S, y + d))

    def g_Hbar(self):
        """Le H, et une barre qui ne ferme pas son encoche : elle ne fait que dépasser, de chaque côté, en haut des fûts."""
        S = self.S
        w = self.w('H', 32)
        y, d = H * 0.80, self.B * self.fm / 2.0
        return union(self.g_H(), rect(-7.5, y - d, S, y + d), rect(w - S, y - d, w + 7.5, y + d))

    def g_OE(self):
        """La moitié gauche d'un O, puis un E : entre les deux, une fente."""
        S, d = self.S, self.S / 2.0
        wo = self.w('O', 33)
        cx, cy, rx, ry = self.rond(wo)
        xs = self.w('OE', 29)                        # le fût du E
        demi = self.tube(chaine([(xs + d, H - d)], self.sarc(cx, cy, rx, ry, 90, 270, n=self.CARRURE), [(xs + d, d)]))
        return union(demi, affinity.translate(self.E(), xs, 0))

    def g_Germandbls(self):
        """Le ẞ : un fût, une voûte étroite, une épaule douce à la taille, puis un bol plus large
        qui s'arrête avant de rejoindre le fût. Un seul fil, d'un bout à l'autre."""
        d = self.S / 2.0
        w = self.w('Germandbls', 41)
        n = self.CARRURE
        xr = w - d                                   # le flanc du bol du bas
        xu = xr - 8.0                                # le flanc de la voûte, en retrait
        rxa, rya = (xu - d) / 2.0, 26.0
        ya = H - d - rya                             # là où la voûte quitte les fûts
        yt = H * 0.58                                # la taille
        rxb, ryb = 10.0, 19.0
        pts = chaine([(d, 0.0), (d, ya)], self.sarc(d + rxa, ya, rxa, rya, 180, 0, n=n),
                     bezier((xu, yt + 8.0), (xu, yt - 2.0), (xr, yt - 4.0), (xr, yt - 18.0), 14),
                     [(xr, ryb + d)],
                     self.sarc(xr - rxb, ryb + d, rxb, ryb, 0, -90, n=2.4))
        return self.tube(pts)

    # ------------------------------------------------------------------ les chiffres aux bouts nets
    def g_two(self):
        """Un bol, une diagonale, un socle ; le bout du haut est coupé à plat."""
        S, d = self.S, self.S / 2.0
        w = self.wc()
        cx, rx, ry = w / 2.0, w / 2.0 - d, 25.0
        cy = H - d - ry
        n = 2.4
        y_bout = super_pt(cx, cy, rx, ry, 150, n)[1]
        haut = self.sarc(cx, cy, rx, ry, 168, -35, n=n)
        p = haut[-1]
        pts = chaine(haut, bezier(p, (p[0] - 4.5, p[1] - 10.0), (6.0, 15.0), (d + 0.15, 0.0), 22))
        g = self.tube(pts).difference(rect(-5, cy - ry * 0.25, cx, y_bout)).intersection(rect(0, 0, w, H + 5))
        return union(g, rect(0, 0, w, S))

    def g_three(self):
        """Deux bols ouverts à gauche, une barre courte au milieu ; les deux bouts coupés à plat."""
        d = self.S / 2.0
        w = self.wc()
        ym = H * 0.54
        n = 2.4
        xm = w * 0.30                                # le bout de la barre du milieu
        cxh, rxh, ryh = w / 2.0 - 0.5, w / 2.0 - d - 0.5, (H - d - ym) / 2.0
        cyh = ym + ryh
        cxb, rxb, ryb = w / 2.0, w / 2.0 - d, (ym - d) / 2.0
        cyb = d + ryb
        yh = super_pt(cxh, cyh, rxh, ryh, 146, n)[1]
        yb = super_pt(cxb, cyb, rxb, ryb, 214, n)[1]
        haut = self.tube(chaine(self.sarc(cxh, cyh, rxh, ryh, 165, -90, n=n), [(xm, ym)]))
        bas = self.tube(chaine([(xm, ym)], self.sarc(cxb, cyb, rxb, ryb, 90, -165, n=n)))
        return union(haut.difference(rect(-5, ym + 4, cxh, yh)), bas.difference(rect(-5, yb, cxb, ym - 4)))

    def g_five(self):
        """Une barre, un fût court, un bol : un seul fil, du bout de la barre au bout du bol."""
        d = self.S / 2.0
        w = self.wc()
        xs = 2.0 + d                                 # l'axe du fût, un peu rentré
        yh = H * 0.61                                # l'axe de l'épaule du bol
        n = 2.4
        cx, rx, ry = w / 2.0, w / 2.0 - d, (yh - d) / 2.0
        cy = d + ry
        y_bout = super_pt(cx, cy, rx, ry, 212, n)[1]
        pts = chaine([(w - 2.0, H - d), (xs, H - d), (xs, yh)], self.sarc(cx, cy, rx, ry, 90, -165, n=n))
        return self.tube(pts).difference(rect(-5, y_bout, cx, cy + ry * 0.2))

    def g_six(self):
        """Un bol fermé en bas, et un fût qui monte du flanc gauche et se referme en voûte ; le bec est coupé à plat."""
        d = self.S / 2.0
        w = self.wc()
        n = self.CARRURE
        hb = H * 0.56                                # le dessus du bol
        cx, rx = w / 2.0, w / 2.0 - self.S * 0.515
        ryb = (hb - self.B) / 2.0
        cyb = d + ryb
        bol = self.tube(self.sarc(cx, cyb, rx, ryb, 0, 360, n=n) + [super_pt(cx, cyb, rx, ryb, 2, n)])
        ya, rya = H * 0.70, H * 0.30 - d             # la voûte
        y_bec = super_pt(cx, ya, rx, rya, 42, n)[1]
        tige = self.tube(chaine([(cx - rx, cyb)], self.sarc(cx, ya, rx, rya, 180, 30, n=n)))
        return union(bol, tige.difference(rect(cx, hb + 2, w + 5, y_bec)))

    def g_eight(self):
        """Deux anneaux qui partagent la barre du milieu : chacun garde sa fente."""
        d = self.S / 2.0
        w = self.wc()
        n = self.CARRURE
        ym = H * 0.535
        cx, rx = w / 2.0, w / 2.0 - self.S * 0.515
        g = []
        for y0, y1, rr in ((d, ym, rx), (ym, H - d, rx)):
            cy, ry = (y0 + y1) / 2.0, (y1 - y0) / 2.0
            g.append(self.tube(self.sarc(cx, cy, rr, ry, 0, 360, n=n) + [super_pt(cx, cy, rr, ry, 2, n)]))
        return union(g)

    def g_four(self):
        """Un 4 ouvert en haut : le trait de gauche descend droit jusqu'à la barre, une fente le sépare du fût."""
        d = self.S / 2.0
        w = self.w('quatre', 35)
        xs = w - d - 4.0                             # l'axe du fût ; la barre le dépasse un peu
        yb = H * 0.27                                # l'axe de la barre
        return union(self.tube([(d, H), (d, yb), (w, yb)]), self.tube([(xs, 0.0), (xs, H)]))

    # ------------------------------------------------------------------ les signes
    def g_dollar(self):
        """Le S, et deux bouts de barre qui dépassent en haut et en bas sans traverser ses blancs."""
        d = self.S / 2.0
        s = self.Sl()
        b = s.bounds
        cx = (b[0] + b[2]) / 2.0
        return union(s, self.tube([(cx, H - d), (cx, H * 1.10)]), self.tube([(cx, d), (cx, -H * 0.10)]))

    def g_cent(self):
        """Un C plus petit, avec ses deux bouts de barre : le tout a la hauteur d'une capitale."""
        f, m = 0.80, H * 0.10
        c = affinity.translate(affinity.scale(self.g_C(), 0.94, f, origin=(0, 0)), 0, m)
        b = c.bounds
        cx = (b[0] + b[2]) / 2.0
        return union(c, self.tube([(cx, H - m - f), (cx, H)]), self.tube([(cx, m + f), (cx, 0.0)]))

    def g_Euro(self):
        """Un C bien ouvert et deux barres courtes, séparées par un blanc franc."""
        w = self.w('Euro', 34)
        cx, cy, rx, ry = self.rond(w)
        n = self.CARRURE
        ouv = 54.0
        yh = super_pt(cx, cy, rx, ry, ouv, n)[1]
        c = self.tube(self.sarc(cx, cy, rx, ry, ouv - 16, 360 - ouv + 16, n=n)).difference(rect(cx, H - yh, w + 5, yh))
        dy = (self.gr + 4.5) / self.c / 2.0          # les axes des barres, de part et d'autre du milieu
        return union(c, self.tube([(-4.0, cy + dy), (w * 0.62, cy + dy)]), self.tube([(-4.0, cy - dy), (w * 0.56, cy - dy)]))

    def g_yen(self):
        """Le Y, et deux barres en travers du fût, sous la fourche."""
        y = self.g_Y()
        b = y.bounds
        cx = (b[0] + b[2]) / 2.0
        l = (b[2] - b[0]) * 0.30
        y1 = self.ny(4.6 + self.gr / 2.0)
        y2 = self.ny(4.6 + self.gr * 1.5 + 4.5)
        return union(y, self.tube([(cx - l, y1), (cx + l, y1)]), self.tube([(cx - l, y2), (cx + l, y2)]))

    def g_paragraph(self):
        """Deux fûts séparés par un blanc, une barre en haut, un bol à gauche qui garde son trou."""
        d = self.S / 2.0
        D = self.gr + 5.0                            # d'un axe à l'autre
        y0 = -H * 0.14
        x1, x2 = D + 1.0 + d, 2 * D + 1.0 + d
        yj = H - d - (52.0 - self.gr) / self.c       # là où le bol revient au fût
        cy, ry = (H - d + yj) / 2.0, (H - d - yj) / 2.0
        bol = chaine([(x2, y0), (x2, H - d)], self.sarc(x1, cy, D + 1.0, ry, 90, 270, n=2.3))
        return union(self.tube(bol), self.tube([(x1, y0), (x1, H - d)]))

    def g_ampersand(self):
        """Une boucle en haut, un bol en bas, une jambe qui descend à droite : un seul fil, qui se croise à la taille."""
        w = self.w('ampersand', 48)
        T, Bo = H - self.B / 2.0, self.B / 2.0
        P = lambda fx, y: (w * fx, y)
        pts = chaine(
            bezier(P(0.975, 46), P(0.955, 20), P(0.72, Bo), P(0.47, Bo), 18),
            bezier(P(0.47, Bo), P(0.20, Bo), P(0.025, 12), P(0.025, 28), 14),
            bezier(P(0.025, 28), P(0.025, 44), P(0.28, 52), P(0.44, 61), 14),
            bezier(P(0.44, 61), P(0.60, 70), P(0.70, 76), P(0.70, 85), 10),
            bezier(P(0.70, 85), P(0.70, 95), P(0.58, T), P(0.45, T), 10),
            bezier(P(0.45, T), P(0.32, T), P(0.20, 95), P(0.20, 84), 10),
            bezier(P(0.20, 84), P(0.20, 70), P(0.34, 58), P(0.50, 42), 12),
            [P(0.50, 42), P(1.02, -8)])
        return LineString(pts).buffer(self.S / 2.0, cap_style='flat', join_style='round').intersection(rect(-50, 0, 2 * w, H + 20))

    def g_quoteleft(self):
        """Le guillemet ouvrant penche à l'envers du fermant : au fil, les deux seraient le même trait."""
        return miroir(self.g_quoteright())

    def g_percent(self):
        """Le pour-cent : deux zéros étroits et une barre. Les zéros s'écartent jusqu'à laisser 5 unités de blanc
        de chaque côté de la barre."""
        S, d, c, r = self.S, self.S / 2.0, self.c, self.r
        n = 2.4
        rx = (40.0 - S - 2 * r) / 2.0                    # un zéro : 40 de large à l'œil...
        ry = ((50.0 - 2 * r) / c - S) / 2.0              # ... et 50 de haut

        def zero(cx, cy):
            return self.tube(self.sarc(cx, cy, rx, ry, 0, 360, n=n) + [super_pt(cx, cy, rx, ry, 2, n)])

        def vu(g):                                       # les hauteurs telles qu'on les verra
            return affinity.scale(g, 1.0, c, origin=(0, 0))

        z1 = zero(d + rx, H - d - ry)
        w = 4 * rx + 2 * S
        while True:
            barre = self.biais((w * 0.30, 0.0), (w * 0.70, H), 0.0, H)
            if vu(z1).distance(vu(barre)) - 2 * r >= 5.0 or w > 140:
                break
            w += 0.5
        return union(z1, zero(w - d - rx, d + ry), barre)

    def _ordinal(self, lettre):
        """Une petite lettre soulignée (ª º). La barre du petit A descend, pour qu'il garde son œil ;
        le soulignement se tient à 5 unités sous la lettre."""
        h = H * 0.50
        f = h / H
        p = self.variante(ybar=0.15, W={**self.W, 'A': 36}) if lettre == 'A' else self
        l = affinity.scale(p.dessin(lettre), 0.5 + 0.5 * f, f, origin=(0, 0))
        l = affinity.translate(l, -l.bounds[0], H - h)
        b = l.bounds
        e = (5.0 + 2 * self.r) / self.c
        return union(l, rect(b[0] + (b[2] - b[0]) * 0.06, H - h - e - self.B, b[2] - (b[2] - b[0]) * 0.06, H - h - e))

    def g_degree(self):
        """Le degré : un petit zéro debout, en haut de la ligne, de la famille de ceux du pour-cent."""
        S, d, c, r = self.S, self.S / 2.0, self.c, self.r
        n = 2.4
        rx = (38.0 - S - 2 * r) / 2.0                    # 38 de large à l'œil...
        ry = ((44.0 - 2 * r) / c - S) / 2.0              # ... et 44 de haut
        cx, cy = d + rx, H - d - ry
        return self.tube(self.sarc(cx, cy, rx, ry, 0, 360, n=n) + [super_pt(cx, cy, rx, ry, 2, n)])

    def g_bullet(self):
        """Un gros point : la plume grossit avec lui, son fil reste un point."""
        d = 2 * self.r + 2.6
        return self.v_pt(d / 2.0, self.Hc * 0.48, d, n=2.0)

    def g_minus(self):
        l, _, y = self._calc()
        return self.v_ligne([(0, y), (l, y)], self.gr)

    def g_plus(self):
        l, _, y = self._calc()
        return union(self.v_ligne([(0, y), (l, y)], self.gr), self.v_ligne([(l / 2.0, y - l / 2.0), (l / 2.0, y + l / 2.0)], self.gr))

    def g_equal(self):
        """Deux barres à la graisse de la plume, et un vrai blanc entre elles."""
        l, _, y = self._calc()
        e = (self.gr + 6.0) / 2.0
        return union(self.v_ligne([(0, y + e), (l, y + e)], self.gr), self.v_ligne([(0, y - e), (l, y - e)], self.gr))

    def g_divide(self):
        l, _, y = self._calc()
        T = self.gr
        d = 2 * self.r + 1.1
        e = T / 2.0 + 5.0 + d / 2.0
        return union(self.v_ligne([(0, y), (l, y)], T), self.v_pt(l / 2.0, y + e, d), self.v_pt(l / 2.0, y - e, d))

    def g_question(self):
        """Un crochet au bout coupé à plat, un fût court, un point."""
        T, d, Hc, r = self.gr, self.dpt(), self.Hc, self.r
        w = self.w('question', 49)
        cx, rx, ry = w / 2.0, w / 2.0 - T / 2.0, Hc * 0.245
        cy = Hc - T / 2.0 - ry
        ys = d + max(7.0, 0.30 * T)                  # le bas du fût
        xs = cx - 0.03 * w
        n = 2.4
        haut = [super_pt(cx, cy, rx, ry, u, n) for u in range(200, -53, -4)]
        p = haut[-1]
        y1 = min(ys + 0.13 * Hc, p[1] - 3)
        desc = bezier(p, (p[0] - rx * 0.36, p[1] - ry * 0.34), (xs, y1 + (p[1] - y1) * 0.55), (xs, y1), 12)
        fil = self.v_trace(chaine(haut, desc, [(xs, ys)]), T, libre0=False)
        y_bout = cy + ry * 0.16                      # le dessous du bout, à plat
        fil = fil.difference(rect(self.nx(-20.0), self.ny(cy - ry), self.nx(cx - rx + 5.0), y_bout / self.c))
        return union(fil, self.v_pt(xs, d / 2.0, d))

    # ------------------------------------------------------------------ les accents (unités visibles, autour de l'ancre)
    def _aigu(self, sens=1, x=0.0, large=1.0):
        """Un trait penché, coupé à plat : son bas est pile à la distance voulue de la lettre."""
        a = self.acc
        d = a['h'] * 0.46 * sens * large
        return self.v_biais(x - d / 2.0, a['g'], x + d / 2.0, a['g'] + a['h'])

    def g_uni030B(self):
        """Deux aigus plus raides, avec un vrai blanc entre eux."""
        a = self.acc
        d = a['h'] * 0.40
        pas = (self.gr + 5.0) / math.cos(math.atan2(d, a['h']))     # 5 unités de blanc, mesurées en travers
        return union(self._aigu(1, -pas / 2.0, 0.87), self._aigu(1, pas / 2.0, 0.87))

    def _chapeau(self, sens=1):
        """Deux traits qui se rejoignent en un sommet coupé à plat, comme celui du A."""
        a = self.acc
        g, h, l = a['g'], a['h'] + 2.0, 13.5
        if sens > 0:
            return union(self.v_biais(-l, g, 0.0, g + h), self.v_biais(l, g, 0.0, g + h))
        return union(self.v_biais(0.0, g, -l, g + h), self.v_biais(0.0, g, l, g + h))

    def g_tildecomb(self):
        """Une vraie vague : elle part du bas, fait une crête à gauche, un creux à droite, et finit en haut."""
        a = self.acc
        t, l, amp = self.gr, 19.5, 4.3
        yc = a['g'] + t / 2.0 + amp
        pts = [(l * u / 20.0, yc - amp * math.sin(1.25 * math.pi * u / 20.0)) for u in range(-20, 21)]
        return self.v_trace(pts, t)

    def g_uni0306(self):
        """Une coupe : assez large et assez creuse pour garder son blanc."""
        a = self.acc
        t = self.gr
        rx, ry = (t + 8.0) / 2.0, t / 2.0 + 7.5
        y0 = a['g'] + t / 2.0
        pts = [(rx * math.cos(math.radians(u)), y0 + ry + ry * math.sin(math.radians(u))) for u in range(180, 361, 6)]
        return self.v_trace(pts, t)

    def g_uni030A(self):
        """Le rond en chef : un anneau maigre, qui garde son trou, à la distance des autres accents."""
        a = self.acc
        R, t = a['anneau'], self.gr
        y = a['g'] - 0.4 + R                             # un rond descend d'un rien plus bas qu'un plat
        pts = [((R - t / 2.0) * math.cos(math.radians(u)), y + (R - t / 2.0) * math.sin(math.radians(u)))
               for u in range(0, 361, 8)]
        return self.v_trace(pts, t, libre0=False, libre1=False)

    def g_uni0326(self):
        """La virgule souscrite : un trait penché coupé à plat, comme l'aigu, à la même distance de la lettre."""
        g = self.acc['g']
        return self.v_biais(-2.5, -g - 26.0, 2.5, -g)

    def g_uni0327(self):
        """La cédille : un col qui sort du pied de la lettre, puis un crochet qui part à gauche."""
        t = self.gr
        R = 8.5
        yc = -6.5
        col = [(0.0, 11.0), (0.0, yc)]
        crochet = [(-R + R * math.cos(math.radians(u)), yc + R * math.sin(math.radians(u))) for u in range(0, -91, -9)]
        return self.v_trace(chaine(col, crochet, [(-15.0, yc - R)]), t, libre0=False)

    def g_uni0328(self):
        """L'ogonek : part du pied de la lettre, creuse à gauche, revient finir à droite."""
        t = self.gr
        cx, cy, rx, ry = 3.0, -6.0, 11.0, 8.4
        arc = [(cx + rx * math.cos(math.radians(u)), cy + ry * math.sin(math.radians(u))) for u in range(116, 301, 8)]
        return self.v_trace(chaine([(-1.3, 11.0), (-1.3, 4.0)], arc), t, libre0=False)

    def g_caron_alt(self):
        """Le caron en apostrophe du Ľ : un trait à peine penché, coupé à plat, qui ne revient jamais vers le fût
        (l'ancre est son coin haut gauche)."""
        h, d = self.Hc * 0.27, 4.5
        l = self.gr / math.cos(math.atan2(d, h)) / 2.0 + 1.5   # sa demi-largeur, à l'horizontale, et un peu d'air
        return self.v_biais(l, -h, l + d, 0.0)


class Pingu(Filaire):
    nom = 'pingu'
    BATON = BatonPingu
    R = 10.5
    doux = (1.8, 1.2)
    PET = (0.89, 0.92)           # petites capitales : plume et largeur, par rapport à la capitale
    POINT = 3.5                  # un morceau de fil plus court que ça, en tous sens, est un point
    LIT_MINI = 3.9               # largeur sous laquelle un lit de filet ne descend pas : plus étroit, la presse le bouche par endroits
    REGLAGE = dict(S=2, B=2, k=1.0, n=3.0, o=0.0, ybar=0.26, yR=0.47, abar=1.0, fm=1.0, fb=1.0, Ad=1.0, lg=0.70, ouv=27, coupe=(1, 0.0),
                   W={'L': 19, 'A': 35, 'F': 19, 'E': 21, 'U': 31, 'R': 31, 'S': 30, 'T': 30, 'D': 31, 'O': 33,
                      'B': 33, 'C': 30, 'G': 36, 'H': 32, 'J': 16, 'K': 33, 'M': 52, 'N': 33, 'P': 31, 'V': 35, 'W': 63,
                      'X': 34, 'Y': 35, 'Z': 28, 'chiffre': 31, 'un': 11, 'Germandbls': 41, 'question': 49, 'ampersand': 48,
                      'sterling': 31, 'section': 27, 'hyphen': 30, 'OE': 29, 'quatre': 35, 'Euro': 34},
                   s_kw=dict(bout0=28, bout1=28, cote=1.0, echine=1.0, allonge=0.22, serre=0.02),
                   acc=dict(g=5.0, h=20.0, l=19.0, anneau=12.5, fin=3.5))

    def __init__(self):
        super().__init__()
        self.batons['pet'] = self.b.variante(Hc=H * CORPS['pet'], r=self.R * self.PET[0])
        self.bp = self.batons['pet']

    def pose(self, nom):
        """Une marque flottante du dessus se pose à la hauteur des petites capitales, comme l'accent qui chasse :
        elle est déjà centrée sur une petite capitale moyenne. Posée à zéro, elle tombait dans le pied de la lettre d'avant."""
        rec = super().pose(nom)
        if rec['sorte'] == 'accent' and not rec['chasse'] and rec['dessin'] not in jeu.DESSOUS:
            rec['dy'] = self.hauteur('pet')
        return rec

    def fourche(self, g, r, aire):
        """Arrondit au rayon r le fond des fourches aiguës de g, là où deux bords se rejoignent en pointe. D'une fermeture
        on ne garde que les gros comblements (plus de `aire` : ceux des angles aigus) qui ne soudent ni ne bouchent rien."""
        def compte(h):
            return len(polygones(h)), sum(len(q.interiors) for q in polygones(h))
        n0 = compte(g)
        for q in polygones(g.buffer(r, quad_segs=10).buffer(-r, quad_segs=10).difference(g)):
            if q.area > aire:
                h = union(g, q.buffer(0.01))             # un cheveu de recouvrement : la soudure ne laisse pas de fissure
                if compte(h) == n0:
                    g = h
        return g

    def fil(self, dessin, corps='cap'):
        """Le fil d'un dessin, déjà à sa place, et le rayon de la plume qui va l'engraisser.
        La petite capitale est plus étroite que la capitale, mais moins que sa hauteur : ses fentes restent ouvertes."""
        b = self.batons[corps].pour(dessin)
        g = b.dessin(dessin)
        fx = 1.0
        if corps == 'pet' and dessin not in ACCENTS:
            x0, _, x1, _ = g.bounds
            wl = x1 - x0
            if wl > 6:
                fx = max(0.5, (self.PET[1] * (wl + 2 * self.R) - 2 * b.r) / wl)
        g = affinity.affine_transform(g, [fx, 0, 0, b.c, b.r, b.r])
        return g, b.r

    def manque(self, g, e):
        """Ce qu'il faut ajouter à e pour que le lit, le fil g épaissi de e, ait LIT_MINI de large sur l'essentiel de sa
        longueur. Rien, s'il les a déjà à quelques centièmes près."""
        h = self.LIT_MINI / 2.0

        def tient(d, h):
            a = g.buffer(e + d, quad_segs=8)
            return a.buffer(-h).buffer(h).area > 0.5 * a.area

        if g.is_empty or tient(0.0, h - 0.03):
            return 0.0
        a, b = 0.0, h
        while b - a > 0.01:
            m = (a + b) / 2.0
            a, b = (a, m) if tient(m, h) else (m, b)
        return b

    def ame(self, dessin, petit=False, e=None):
        """Le filet creusé au milieu du trait. Il maigrit avec la plume : un signe allégé garde du noir de chaque côté.
        Un point n'a pas de trait où le creuser : son filet ne serait qu'un trou d'épingle, il reste plein.
        Un fil très fin (tiret, souligné) donnerait un lit si étroit que la presse le pincerait : il garde LIT_MINI."""
        corps = corps_de(petit)
        g, r = self.fil(dessin, corps)
        morceaux = polygones(g)
        traits = [q for q in morceaux if max(q.bounds[2] - q.bounds[0], q.bounds[3] - q.bounds[1]) > self.POINT]
        if len(traits) < len(morceaux):
            g = union(traits)
        if e is None:
            e = max(self.AME * r / self.R, 0.9)
            e += self.manque(g, e)
        a = g.buffer(e, quad_segs=8)
        if dessin not in ACCENTS:
            a = affinity.translate(a, -self.brut(dessin, corps).bounds[0], 0)
        return a
