#!/usr/bin/env python3
"""L'alphabet bâton complet : capitales, chiffres, ponctuation, signes, accents.

Une seule description des lettres ; cinq structures la règlent à leur façon (fût S, barre B, blancs k, carrure n,
évasement ev, empattements emp). Avec S = B = 2 ou 3 et une plume de rayon r, les mêmes lettres donnent le fil
qu'on engraisse ensuite (structures filaires : le trait fini fait S + 2r).

Unités : hauteur de capitale = 100, ligne de pied à 0, y vers le haut.
Les lettres et les chiffres sont décrits en coordonnées « nominales » (celles du fil).
La ponctuation et les accents sont décrits en coordonnées « visibles » (celles du trait fini) : les outils v_... font
la conversion, qui ne change rien pour les structures pleines (r = 0).
"""
import math
from shapely.geometry import LineString, Point, Polygon
from shapely import affinity
from geo import (H, Bloc, union, rect, poly, bande, bande_arc, bezier, arc, chaine, super_pt, s_forme, longueurs)

BLOC = ('S', 'B', 'k', 'n', 'o', 'ev', 'emp', 'Be', 'bec', 'W', 'ybar', 's_kw', 'yR', 'abar', 'fm', 'fb', 'Ad')

# épaisseur de trait qu'un signe compliqué peut porter (structures pleines) ...
MAXI = {'at': 10.5, 'percent': 13.5, 'ampersand': 21.0, 'section': 15.5, 'numbersign': 13.5, 'sterling': 24.0,
        'paragraph': 30.0, 'Euro': 25.0, 'dollar': 30.0, 'cent': 26.0, 'yen': 27.0, 'question': 25.0, 'questiondown': 25.0}
# ... et la part de la plume qu'il garde (structures filaires)
PLUME = {'at': 0.50, 'percent': 0.58, 'ampersand': 0.86, 'section': 0.70, 'numbersign': 0.62, 'asterisk': 0.56,
         'copyright': 0.42, 'registered': 0.42, 'trademark': 0.42, 'ordfeminine': 0.50, 'ordmasculine': 0.50, 'degree': 0.50,
         'braceleft': 0.70, 'braceright': 0.70, 'parenleft': 0.78, 'parenright': 0.78, 'bracketleft': 0.78, 'bracketright': 0.78,
         'less': 0.74, 'greater': 0.74, 'plus': 0.78, 'minus': 0.78, 'equal': 0.66, 'multiply': 0.74, 'divide': 0.66,
         'asciicircum': 0.66, 'asciitilde': 0.70, 'guillemotleft': 0.70, 'guillemotright': 0.70, 'guilsinglleft': 0.70,
         'guilsinglright': 0.70, 'bar': 0.78, 'slash': 0.80, 'backslash': 0.80, 'underscore': 0.70, 'quotedbl': 0.80,
         'quotesingle': 0.80, 'quoteleft': 0.84, 'quoteright': 0.84, 'quotedblleft': 0.84, 'quotedblright': 0.84,
         'quotesinglbase': 0.84, 'quotedblbase': 0.84, 'dollar': 0.90, 'cent': 0.90, 'yen': 0.92, 'Euro': 0.92, 'sterling': 0.92,
         'paragraph': 0.74, 'hyphen': 0.90, 'endash': 0.86, 'emdash': 0.86}
ACCENTS = ('gravecomb', 'acutecomb', 'uni0302', 'tildecomb', 'uni0304', 'uni0306', 'uni0307', 'uni0308', 'uni030A', 'uni030B',
           'uni030C', 'uni0326', 'uni0327', 'uni0328', 'caron.alt')


def miroir(g, x=None):
    """Retourne une forme autour de la verticale x (par défaut : son milieu)."""
    if x is None:
        b = g.bounds
        x = (b[0] + b[2]) / 2
    return affinity.scale(g, -1, 1, origin=(x, 0))


def renverse(g, cx=None, cy=None):
    """Demi-tour autour d'un point (par défaut : le milieu de la forme)."""
    b = g.bounds
    cx = (b[0] + b[2]) / 2 if cx is None else cx
    cy = (b[1] + b[3]) / 2 if cy is None else cy
    return affinity.rotate(g, 180, origin=(cx, cy))


def _raccourcit(pts, d0, d1):
    """Enlève d0 au début et d1 à la fin d'une ligne de points."""
    if d0 <= 0 and d1 <= 0:
        return list(pts)
    s = longueurs(pts)
    tot = s[-1]
    if tot <= d0 + d1 + 0.02:
        m = ((pts[0][0] + pts[-1][0]) / 2.0, (pts[0][1] + pts[-1][1]) / 2.0)
        return [m, (m[0] + 0.01, m[1])]

    def a(d):
        for i in range(1, len(pts)):
            if s[i] >= d:
                t = (d - s[i - 1]) / ((s[i] - s[i - 1]) or 1.0)
                return i, (pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * t, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * t)
        return len(pts) - 1, pts[-1]
    i0, p0 = a(d0)
    i1, p1 = a(tot - d1)
    return chaine([p0], pts[i0:i1], [p1])


class Baton(Bloc):
    """Toutes les lettres. Les onze premières (L A F E U R S T D I O) viennent de geo.Bloc."""

    def __init__(self, ouv=38.0, coupe=None, boule=0.0, acc=None, r=0.0, Hc=H, lg=1.0, plume=1.0, cadre=None, pt=None,
                 signes=None, maxi=None, lbarre=0.49, **p):
        """ouv : demi-ouverture du C (degrés). coupe : direction de la coupe des bouts ronds (None = d'équerre).
        boule : renflement du bout des traits ronds (structures à empattements).
        r : rayon de la plume pour les structures filaires (0 = structure pleine). Hc : hauteur visible des capitales.
        lg : largeur générale des signes (1 = normale). acc : réglages des accents.
        cadre : (bas, haut), les limites que rien ne dépasse (une fonte qui vit dans une plaque). pt : diamètre imposé du point.
        signes : graisses imposées aux petits signes (cercle et lettre de © ®, tm, ordinal et sa barre, degre), et haut,
        la hauteur de la lettre de © ® (part de la capitale) ; ce qui manque suit le calcul courant.
        maxi : graisses maxi propres à la fonte, qui passent avant celles de MAXI.
        lbarre : la hauteur où la barre du Ł croise son fût (part de la capitale)."""
        super().__init__(**{k: v for k, v in p.items() if k in BLOC})
        self.params = dict(p, ouv=ouv, coupe=coupe, boule=boule, acc=acc, r=r, Hc=Hc, lg=lg, plume=plume, cadre=cadre, pt=pt,
                           signes=signes, maxi=maxi, lbarre=lbarre)
        self.ouv, self.coupe, self.boule = ouv, coupe, boule
        self.r, self.Hc, self.lg, self.plume = r, Hc, lg, plume
        self.cadre, self.pt = cadre, pt
        self.signes, self.maxi, self.lbarre = signes or {}, maxi or {}, lbarre
        self.c = (Hc - 2 * r) / H if r else 1.0
        self.gr = self.S + 2 * r                 # la graisse visible d'un fût
        self.grb = self.B + 2 * r                # celle d'une barre
        self.bt = boule + 0.9 * self.ev         # renflement des bouts libres
        # les accents : g le blanc sous l'accent, h sa hauteur, l sa demi-largeur, anneau le rayon du rond,
        # fin le plus petit blanc entre deux morceaux, gras la graisse en plus, creux le plus petit blanc dans un signe,
        # plein la cédille et l'ogonek en goutte pleine, oeil le blanc gardé dans l'anneau,
        # haut le plafond d'un accent au-dessus de sa lettre (0 : aucun),
        # bague la graisse imposée de l'anneau (0 : le calcul courant),
        # onde (graisse, hauteur) imposées du tilde : là où le trait courant l'aplatit en macron (None : le calcul courant)
        self.acc = dict(g=6.0, h=17.0, l=23.0, anneau=11.5, fin=3.0, gras=1.0, creux=0.0, plein=False, oeil=0.0, haut=0.0,
                        bague=0.0, onde=None)
        self.acc.update(acc or {})

    # ------------------------------------------------------------------ variantes
    def variante(self, **ch):
        return type(self)(**{**self.params, **ch})

    def allege(self, f):
        """La même structure, au trait plus maigre (les blancs ne bougent pas)."""
        if self.r:
            return self.variante(r=self.r * f, plume=self.plume * f)
        return self.variante(S=self.S * f, B=self.B * f, emp=self.emp * f, Be=self.Be * f, bec=self.bec * f, ev=self.ev * f,
                             pt=self.dpt())

    def petit(self, f=0.8, poids=0.95, large=1.04, barre=None, bec=None):
        """La structure des petites capitales : dessinée plus grasse et plus large, elle retrouve sa graisse une fois réduite de f.
        poids : la part de la graisse des fûts qu'elle garde ; barre : la même pour les barres (par défaut : comme les fûts) ;
        bec : la même pour la longueur des becs (par défaut : comme les barres)."""
        barre = poids if barre is None else barre
        bec = barre if bec is None else bec
        s_kw = dict(self.s_kw)
        if 'renfle' in s_kw:
            s_kw['renfle'] = s_kw['renfle'] * poids / f
        return self.variante(S=self.S * poids / f, B=self.B * barre / f, k=self.k * large, o=self.o * 0.9 / f, ev=self.ev / f,
                             emp=self.emp * poids / f, Be=self.Be * barre / f, bec=self.bec * bec / f, boule=self.boule / f,
                             s_kw=s_kw)

    def pour(self, nom):
        """La structure qui dessine ce glyphe : la même, ou une version allégée pour les signes compliqués."""
        if self.r:
            f = PLUME.get(nom, 0.62 if nom in ACCENTS else 1.0)
            return self.allege(f) if f != 1.0 else self
        m = self.maxi.get(nom, MAXI.get(nom))
        if m and self.S > m:
            return self.allege(m / self.S)
        return self

    def w(self, nom, defaut):
        v = self.W.get(nom, defaut)
        if isinstance(v, tuple):
            return v[0] * self.S + v[1] * self.k
        return v

    # ------------------------------------------------------------------ outils nominaux
    def droit(self, p0, p1, ep, boite=None, ext0=80.0, ext1=80.0):
        """Un trait droit d'épaisseur ep (mesurée en travers), prolongé puis coupé par une boîte."""
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        l = math.hypot(dx, dy) or 1.0
        ux, uy = dx / l, dy / l
        g = LineString([(p0[0] - ux * ext0, p0[1] - uy * ext0), (p1[0] + ux * ext1, p1[1] + uy * ext1)]).buffer(ep / 2.0, cap_style='flat')
        return g.intersection(boite) if boite is not None else g

    def sarc(self, cx, cy, rx, ry, a0, a1, pas=4.0, n=None):
        """Des points le long d'un arc de superellipse (la carrure de la structure)."""
        n = self.n if n is None else n
        kk = max(3, int(abs(a1 - a0) / pas))
        return [super_pt(cx, cy, rx, ry, a0 + (a1 - a0) * i / kk, n) for i in range(kk + 1)]

    def trace(self, pts, cote=0.95, coupe0=None, coupe1=None, gras=1.0, mince=None, bouts=(0.0, 0.0)):
        """Un trait courbe : épais (S) quand il monte ou descend, mince (B) quand il file à plat, comme le S.
        bouts : ce qu'on ajoute à la demi-épaisseur au départ et à l'arrivée (un bout qui s'évase)."""
        S, B = self.S * cote * gras, (self.B if mince is None else mince) * gras
        s = longueurs(pts)
        tot = s[-1] or 1.0
        port = max(self.S * 0.45, 3.0)

        def hw(i, si, total, t):
            e = (B + (S - B) * t[1] * t[1]) / 2.0
            if bouts[0]:
                e += bouts[0] * math.exp(-(si / port) ** 2)
            if bouts[1]:
                e += bouts[1] * math.exp(-((tot - si) / port) ** 2)
            return e
        return bande(pts, hw, coupe0, coupe1)

    def anneau(self, w, n=None, h0=0.0, h1=H, S=None, B=None, a0=0.0, a1=360.0):
        """L'anneau du O : dehors de 0 à w et de h0-o à h1+o."""
        S = self.S if S is None else S
        B = self.B if B is None else B
        n = self.n if n is None else n
        cy, ry = (h0 + h1) / 2.0, (h1 - h0) / 2.0 + self.o
        return bande_arc(w / 2.0, cy, w / 2.0, ry, max(w / 2.0 - S * 1.03, 0.3), max(ry - B, 0.3), a0, a1, n, n * 0.94)

    def plein_o(self, w, n=None, h0=0.0, h1=H):
        n = self.n if n is None else n
        cy, ry = (h0 + h1) / 2.0, (h1 - h0) / 2.0 + self.o
        return Polygon([super_pt(w / 2.0, cy, w / 2.0, ry, a, n) for a in range(0, 360, 3)])

    def coupe_c(self, w, ouv=None, n=None, plancher=None, h0=0.0, h1=H):
        """Ce qu'on enlève à l'anneau pour ouvrir un C : entre deux coupes qui partent des bouts.
        plancher : à la place de la coupe du bas, une ligne horizontale (le G). Renvoie (forme, bout du haut, bout du bas)."""
        ouv = self.ouv if ouv is None else ouv
        n = self.n if n is None else n
        cx, cy = w / 2.0, (h0 + h1) / 2.0
        rxm, rym = w / 2.0 - self.S * 0.5, (h1 - h0) / 2.0 + self.o - self.B / 2.0
        c = self.coupe
        loin = w
        pu = super_pt(cx, cy, rxm, rym, ouv, n)
        pl = super_pt(cx, cy, rxm, rym, -ouv, n)
        if c is None:                                    # d'équerre : la coupe suit le rayon
            cu = (pu[0] - cx, pu[1] - cy)
            cl = (pl[0] - cx, pl[1] - cy)
        else:
            cu, cl = (c[0], c[1]), (c[0], -c[1])

        def ligne(p, d, x):
            return (x, p[1] + d[1] * (x - p[0]) / (d[0] or 1e-6))
        haut_pts = [ligne(pu, cu, cx), ligne(pu, cu, cx + loin)]
        if plancher is not None:
            bas_pts = [(cx + loin, plancher), (cx, plancher)]
        else:
            bas_pts = [ligne(pl, cl, cx + loin), ligne(pl, cl, cx)]
        return Polygon(haut_pts + bas_pts).buffer(0), pu, pl

    def goutte(self, p, r):
        return Polygon([(p[0] + r * math.cos(math.radians(a)), p[1] + r * math.sin(math.radians(a))) for a in range(0, 360, 10)]) if r > 0 else None

    def bol(self, x_fut, y0, y1, wb, c=0.28, Bb=None, Sb=None):
        """Le bol d'un B, P, R : de y0 à y1, jusqu'à wb à droite. Renvoie (forme, x du raccord)."""
        S = self.S
        Bb = self.B * self.fb if Bb is None else Bb
        Sb = S * 0.98 if Sb is None else Sb
        xc = x_fut + S + (wb - x_fut - 2 * S) * c
        rxo, ryo, cy = wb - xc, (y1 - y0) / 2.0, (y0 + y1) / 2.0
        return bande_arc(xc, cy, rxo, ryo, max(rxo - Sb, 0.4), max(ryo - Bb, 0.4), -90, 90, self.n, self.n * 0.94), xc

    def flanc(self, g, x0=0.0, y0=0.0, y1=H):
        """Le flanc gauche d'un fût évasé reste lisse : les barres qui s'y accrochent ne dépassent pas de sa courbe."""
        if not self.ev or self.emp or self.r:
            return g
        pts = []
        for i in range(29):
            u = i / 28.0
            pts.append((x0 + self.ev * (1 - abs(2 * u - 1) ** 2.2), y0 + (y1 - y0) * u))
        return g.difference(Polygon([(x0 - 60, y0 - 1), (x0, y0 - 1)] + pts + [(x0, y1 + 1), (x0 - 60, y1 + 1)]))

    def arche(self, cx, y0, y1, x1, a0, a1, Sb=None, Bb=None, n=None):
        """Un bol sans fût (ceux du 3, du 5, du ?) : la bande entre deux ovales de centre cx, dehors de y0 à y1 et jusqu'à x1
        à droite, de l'angle a0 à l'angle a1. Renvoie (forme, milieu du bout a0, milieu du bout a1)."""
        Sb = self.S * 0.97 if Sb is None else Sb
        Bb = self.B * 0.95 if Bb is None else Bb
        n = max(self.n, 2.05) if n is None else n
        cy, ryo, rxo = (y0 + y1) / 2.0, (y1 - y0) / 2.0, x1 - cx
        rxi, ryi = max(rxo - Sb, 0.4), max(ryo - Bb, 0.4)

        def milieu(a):
            po, pi = super_pt(cx, cy, rxo, ryo, a, n), super_pt(cx, cy, rxi, ryi, a, n * 0.94)
            return ((po[0] + pi[0]) / 2.0, (po[1] + pi[1]) / 2.0)
        return bande_arc(cx, cy, rxo, ryo, rxi, ryi, a0, a1, n, n * 0.94), milieu(a0), milieu(a1)

    def blanc_min(self, defaut=0.0):
        """Le blanc entre deux morceaux d'un même signe : jamais moins que ce que la fonte demande (acc['fin'])."""
        return max(defaut, self.acc['fin'])

    def creux_min(self, defaut=0.0):
        """Le blanc pris à l'intérieur d'un signe (entre deux barres d'un même morceau) : jamais moins que acc['creux']."""
        return max(defaut, self.acc['creux'])

    def plancher(self, y):
        """Une hauteur sous la ligne de pied, ramenée dans le cadre s'il y en a un."""
        return max(y, self.cadre[0]) if self.cadre else y

    def plafond(self, y):
        return min(y, self.cadre[1]) if self.cadre else y

    # ------------------------------------------------------------------ outils visibles
    def nx(self, x):
        return x - self.r

    def ny(self, y):
        return (y - self.r) / self.c

    def v_pt(self, x, y, d, n=None):
        """Un point : centre et diamètre visibles."""
        rx = max(d / 2.0 - self.r, 0.55)
        ry = max((d / 2.0 - self.r) / self.c, 0.55)
        n = self.n if n is None else n
        return Polygon([super_pt(self.nx(x), self.ny(y), rx, ry, a, n) for a in range(0, 360, 6)])

    def v_rect(self, x0, y0, x1, y1):
        """Une barre : ses quatre bords visibles."""
        r, c = self.r, self.c
        return rect(x0, y0 / c, max(x1 - 2 * r, x0 + 0.9), max((y1 - 2 * r) / c, y0 / c + 0.9))

    def v_ligne(self, pts, t, libre0=True, libre1=True, joint='mitre'):
        """Un trait d'épaisseur visible t le long de points visibles, bouts coupés droit pile aux points."""
        r = self.r
        if not r:
            return LineString(pts).buffer(t / 2.0, cap_style='flat', join_style=joint, mitre_limit=4.0)
        q = _raccourcit(list(pts), r * libre0, r * libre1)
        e = max(t - 2 * r, 0.9)
        return LineString([(self.nx(x), self.ny(y)) for x, y in q]).buffer(e / 2.0, cap_style='flat', join_style=joint, mitre_limit=4.0)

    def v_trace(self, pts, t, t2=None, libre0=True, libre1=True, bouts=(0.0, 0.0)):
        """Un trait courbe entre des points visibles. t : épaisseur quand il monte ; t2 : quand il file à plat (par défaut : pareil)."""
        r = self.r
        t2 = t if t2 is None else t2
        if r:
            q = _raccourcit(list(pts), r * libre0, r * libre1)
            e = max(min(t, t2) - 2 * r, 0.9)
            return LineString([(self.nx(x), self.ny(y)) for x, y in q]).buffer(e / 2.0, cap_style='flat', join_style='round')
        s = longueurs(pts)
        tot = s[-1] or 1.0
        port = max(t * 0.45, 3.0)

        def hw(i, si, total, tg):
            e = (t2 + (t - t2) * tg[1] * tg[1]) / 2.0
            if bouts[0]:
                e += bouts[0] * math.exp(-(si / port) ** 2)
            if bouts[1]:
                e += bouts[1] * math.exp(-((tot - si) / port) ** 2)
            return e
        return bande(pts, hw)

    def monte(self, g, dy):
        """Déplace une forme de dy unités visibles vers le haut."""
        return affinity.translate(g, 0, dy / self.c)

    def haut_v(self, g):
        """Le haut visible d'une forme nominale."""
        return self.c * g.bounds[3] + 2 * self.r

    def larg(self, g):
        """La largeur visible d'une forme nominale."""
        b = g.bounds
        return b[2] - b[0] + 2 * self.r

    def cote_a_cote(self, g, n, ecart):
        """n copies d'une forme, séparées par un écart visible."""
        pas = self.larg(g) + ecart
        return union([affinity.translate(g, pas * i, 0) for i in range(n)])

    def dpt(self):
        """Le diamètre visible du point."""
        if self.pt:
            return self.pt
        return self.gr * (1.04 if not self.r else 1.0)

    # ------------------------------------------------------------------ les capitales qui manquaient
    def E(self):
        return self.flanc(super().E())

    def F(self):
        return self.flanc(super().F())

    def L(self):
        return self.flanc(super().L())

    def D(self):
        return self.flanc(super().D())

    def R(self):
        return self.flanc(super().R())

    def Sl(self):
        """Le S de geo.Bloc ; le renflement des bouts ne dépasse pas ce que le bol peut porter."""
        if self.r:
            return super().Sl()
        S, B = self.S, self.B
        w = self.w('S', 1.9 * S + 24 * self.k)
        kw = dict(self.s_kw)
        if self.ev and 'renfle' not in kw:
            kw['renfle'] = self.ev * 0.9
        if kw.get('renfle'):
            ry = (H + self.o - B / 2.0 - H * kw.get('milieu', 0.52)) / 2.0 - H * 0.012      # le rayon du bol du haut
            e = (B + (S * kw.get('cote', 0.93) - B) * 0.3) / 2.0                            # la demi-épaisseur du bout
            kw['renfle'] = max(0.0, min(kw['renfle'], ry - e - 1.8))
        return s_forme(w, S, B, self.o, **kw)

    def g_B(self):
        S, B, e = self.S, self.B, self.emp
        w = self.w('B', 2 * S + 28 * self.k)
        Bb = B * self.fb
        ym = H * 0.535
        haut, xh = self.bol(0, ym - Bb / 2, H, w * 0.925, 0.24)
        bas, xb = self.bol(0, 0, ym + Bb / 2, w, 0.26)
        return self.flanc(union(self.fut(0, haut=False, bas=False), haut, bas,
                                rect(-e, H - Bb, xh, H), rect(S / 2, ym - Bb / 2, max(xh, xb), ym + Bb / 2), rect(-e, 0, xb, Bb)))

    def g_P(self):
        S, B, e = self.S, self.B, self.emp
        w = self.w('P', 2 * S + 26 * self.k)
        Bb = B * self.fb
        yb = H * (self.yR - 0.035)
        b, xc = self.bol(0, yb, H, w, 0.28)
        return self.flanc(union(self.fut(0, haut=False), b, rect(-e, H - Bb, xc, H), rect(S / 2, yb, xc, yb + Bb)))

    def g_Thorn(self):
        S, B = self.S, self.B
        w = self.w('P', 2 * S + 26 * self.k)
        Bb = B * self.fb
        y0, y1 = H * 0.19, H * 0.80
        b, xc = self.bol(0, y0, y1, w, 0.28)
        return union(self.fut(0), b, rect(S / 2, y1 - Bb, xc, y1), rect(S / 2, y0, xc, y0 + Bb))

    def g_C(self):
        w = self.w('C', 2 * self.S + 39 * self.k)
        trou, pu, pl = self.coupe_c(w)
        g = self.anneau(w).difference(trou)
        if self.boule:
            g = union(g, self.goutte(pu, self.B / 2 + self.boule), self.goutte(pl, self.B / 2 + self.boule * 0.6))
        return g

    def g_G(self):
        S, B = self.S, self.B
        w = self.w('G', 2 * S + 43 * self.k)
        yb = H * 0.515                                     # le dessus de la barre
        Bg = B * self.fm
        trou, pu, pl = self.coupe_c(w, plancher=yb)
        g = self.anneau(w).difference(trou)
        plein = self.plein_o(w)
        barre_g = rect(w / 2.0 + w * 0.03, yb - Bg, w + 5, yb).intersection(plein)
        eperon = rect(w - S * 0.99, H * 0.25, w, yb).intersection(plein)
        g = union(g, barre_g, eperon)
        if self.boule:
            g = union(g, self.goutte(pu, B / 2 + self.boule))
        return g

    def g_H(self):
        S, B = self.S, self.B
        w = self.w('H', 2 * S + 34 * self.k)
        Bm = B * self.fm
        ym = H * 0.52
        return union(self.fut(0), self.fut(w - S), rect(S / 2, ym - Bm / 2, w - S / 2, ym + Bm / 2))

    def g_J(self):
        S, B = self.S, self.B
        w = self.w('J', 2 * S + 14 * self.k)
        ryo = min(w / 2.0, 44.0)
        yc = ryo - self.o
        a0 = 200.0
        ev = self.ev if not self.r else 0.0                # le crochet rejoint le fût là où il est le plus fin
        g = union(bande_arc(w / 2.0, yc, w / 2.0 - ev, ryo, max(w / 2.0 - S + ev, 0.3), max(ryo - B, 0.3), a0, 360, self.n, self.n * 0.94),
                  self.fut(w - S, yc, H, bas=False, libre_bas=False, droite=False))
        if self.boule:
            g = union(g, self.goutte(super_pt(w / 2.0, yc, w / 2.0 - S / 2, ryo - B / 2, a0 + 8, self.n), S * 0.5 + self.boule * 0.4))
        return g

    def g_K(self):
        S, B, e = self.S, self.B, self.emp
        w = self.w('K', 2 * S + 32 * self.k)
        Sd = S * self.Ad * 0.96
        boite = rect(S * 0.5, 0, w + 30, H)
        yj = H * 0.40                                      # là où le bras touche le fût
        hx = w - Sd * 0.56
        bras_k = self.droit((S * 0.9, yj), (hx, H), Sd * 0.80, boite)
        t = 0.36                                           # la jambe part du bras, à cette fraction
        px, py = S * 0.9 + (hx - S * 0.9) * t, yj + (H - yj) * t
        jambe = self.droit((px, py), (w - Sd * 0.50 + self.ev, 0), Sd * 0.86, rect(S * 0.5, 0, w + 30, py + Sd * 0.35), ext0=Sd * 0.25)
        g = [self.fut(0), bras_k, jambe]
        if e:
            g += [rect(hx - Sd * 0.70 - e * 0.5, H - self.Be, hx + Sd * 0.55 + e * 0.6, H), rect(w - Sd * 1.2 - e * 0.3, 0, w + e + self.ev, self.Be)]
        return union(g)

    def _v(self, w, Sd, ta, sommet=0.0, haut=H):
        """Un V : deux obliques qui partent des coins du haut et se rejoignent en bas, sur un plat de largeur ta."""
        m = (w / 2.0 - ta / 2.0) / (haut - sommet)
        yi = haut - (w / 2.0 - Sd) / m
        dehors = poly((0, haut), (w, haut), (w / 2.0 + ta / 2.0, sommet), (w / 2.0 - ta / 2.0, sommet))
        if yi > sommet + 1.5:
            dehors = dehors.difference(poly((Sd, haut + 0.01), (w - Sd, haut + 0.01), (w / 2.0, yi)))
        return dehors

    def g_V(self):
        S, e = self.S, self.emp
        Sd = S * self.Ad
        w = self.w('V', 2 * Sd + 38 * self.k)
        ta = S * (0.62 if not e else 0.95)
        g = [self._v(w, Sd, ta)]
        if e:
            g += [rect(-e * 0.8, H - self.Be, Sd + e * 0.8, H), rect(w - Sd - e * 0.8, H - self.Be, w + e * 0.8, H)]
        return union(g)

    def g_W(self):
        S, e = self.S, self.emp
        Sd = S * self.Ad * 0.94
        wv = self.w('W', 2 * Sd + 27 * self.k)
        ta = S * (0.60 if not e else 0.9)
        v = self._v(wv, Sd, ta)
        pas = wv - Sd * 1.02
        g = [v, affinity.translate(v, pas, 0)]
        if e:
            g += [rect(-e * 0.8, H - self.Be, Sd + e * 0.8, H), rect(pas + wv - Sd - e * 0.8, H - self.Be, pas + wv + e * 0.8, H)]
        return union(g)

    def g_M(self):
        S, e = self.S, self.emp
        w = self.w('M', 2 * S + 56 * self.k)
        Sd = S * 0.93
        ta = S * 0.56
        if self.r:
            v = self._v(w, Sd, ta)
        else:                                              # les obliques partent du coin des fûts ; à empattements, la pointe s'arrête au-dessus d'eux
            d = S - Sd
            v = affinity.translate(self._v(w - 2 * d, Sd, ta, sommet=(self.Be + 7.0) if e else 0.0), d, 0)
        g = [self.fut(0, haut=False, droite=True), self.fut(w - S, haut=False), v]
        if e:
            g += [rect(-e, H - self.Be, S * 0.9, H), rect(w - S * 0.9, H - self.Be, w + e, H)]
        return union(g)

    def g_N(self):
        S, e = self.S, self.emp
        w = self.w('N', 2 * S + 36 * self.k)
        d = poly((0, H), (S, H), (w, 0), (w - S, 0))
        g = [self.fut(0, haut=False), self.fut(w - S, bas=False), d]
        if e:
            g += [rect(-e, H - self.Be, S * 0.9, H)]
        return union(g)

    def g_X(self):
        S, e = self.S, self.emp
        Sd = S * self.Ad * 0.98
        w = self.w('X', 2 * Sd + 32 * self.k)
        g = [poly((0, H), (Sd, H), (w, 0), (w - Sd, 0)), poly((w, H), (w - Sd, H), (0, 0), (Sd, 0))]
        if e:
            for x0 in (0, w - Sd):
                g += [rect(x0 - e * 0.8, 0, x0 + Sd + e * 0.8, self.Be), rect(x0 - e * 0.8, H - self.Be, x0 + Sd + e * 0.8, H)]
        return union(g)

    def g_Y(self):
        S, e = self.S, self.emp
        Sd = S * self.Ad * 0.98
        w = self.w('Y', 2 * Sd + 37 * self.k)
        yj = H * 0.43
        v = self._v(w, Sd, S, sommet=yj)
        g = [v, self.fut((w - S) / 2.0, 0, yj + 1.0, haut=False, libre_haut=False)]
        if e:
            g += [rect(-e * 0.8, H - self.Be, Sd + e * 0.8, H), rect(w - Sd - e * 0.8, H - self.Be, w + e * 0.8, H)]
        return union(g)

    def g_Z(self):
        S, B = self.S, self.B
        w = self.w('Z', S + 50 * self.k)
        Sz = S * 1.06
        d = poly((w - Sz, H - B * 0.6), (w, H - B * 0.6), (Sz, B * 0.6), (0, B * 0.6))
        l = w - 1.5 * self.k
        haut = affinity.translate(miroir(self.bras(0, l, H - B, H, 1, 'haut'), l / 2.0), 1.5 * self.k, 0)
        bas = self.bras(0, w, 0, B, -1, 'bas')
        return union(d, haut, bas)

    def g_Q(self):
        w = self.w('O', 2 * self.S + 44 * self.k)
        yq = -H * 0.105 if not self.cadre else max(-H * 0.105, self.cadre[0] + self.B * 0.42)
        queue = self.droit((w * 0.50, H * 0.215), (w * 0.86, yq), self.B * 0.98, ext0=0, ext1=0)
        return union(self.O(), queue)

    # ------------------------------------------------------------------ les lettres en plus
    def g_Oslash(self):
        w = self.w('O', 2 * self.S + 44 * self.k)
        return union(self.O(), self.droit((w * 0.14, -5.0), (w * 0.86, H + 5.0), max(self.B * 0.56, self.S * 0.42), ext0=0, ext1=0))

    def g_Eth(self):
        S, B = self.S, self.B
        w = self.w('D', 2 * S + 31 * self.k)
        Bm = B * self.fm * 0.92
        return union(self.D(), rect(-S * 0.36 - self.emp, H * 0.52 - Bm / 2, S + (w - 2 * S) * 0.36, H * 0.52 + Bm / 2))

    def g_Lslash(self):
        S, B = self.S, self.B
        d, y = S * 0.92 + 9, H * self.lbarre
        return union(self.L(), self.droit((S / 2 - d, y - d * 0.52), (S / 2 + d, y + d * 0.52), B * 0.78, ext0=0, ext1=0))

    def g_Hbar(self):
        S, B = self.S, self.B
        w = self.w('H', 2 * S + 34 * self.k)
        Bh = B * 0.46
        return union(self.g_H(), rect(-S * 0.22 - self.emp, H * 0.80 - Bh / 2, w + S * 0.22 + self.emp, H * 0.80 + Bh / 2))

    def g_AE(self):
        S, B, e = self.S, self.B, self.emp
        Sd = S * self.Ad
        plein = not self.r                                 # une lettre pleine : jambe plus fine et E plus loin, le blanc du A reste ouvert
        xs = Sd + (37 if plein else 31) * self.k           # le fût du E
        boite = rect(-40, 0, xs + S, H)
        jambe = self.droit((Sd * 0.5, 0), (xs + S * 0.42, H), Sd * (0.74 if plein else 0.80), boite)
        E = affinity.translate(self.E(), xs, 0)
        yb0 = H * (self.ybar + (0.02 if plein else 0.045))
        Ba = B * self.abar * 0.9
        pente = (xs + S * 0.42 - Sd * 0.5) / H
        barre_a = rect(Sd * 0.5 + pente * yb0, yb0, xs + S * 0.5, yb0 + Ba)
        if plein:                                          # le raccord du haut suit le bord de la jambe, sans la dépasser
            dj = Sd * 0.74 / 2.0 * math.hypot(1.0, pente)
            xg = lambda y: Sd * 0.5 + pente * y - dj
            raccord = poly((xg(H), H), (xs + S * 0.5, H), (xs + S * 0.5, H - B), (xg(H - B), H - B))
        else:
            raccord = rect(xs - S * 0.2, H - B, xs + S * 0.5, H)
        g = [jambe, E, barre_a, raccord]
        if e:
            g += [rect(-e, 0, Sd + e, self.Be)]
        return union(g)

    def g_OE(self):
        S, B, o = self.S, self.B, self.o
        wo = self.w('O', 2 * S + 44 * self.k)
        xs = wo * 0.50 + 5 * self.k                        # le fût du E
        demi = self.anneau(wo, a0=90.0, a1=270.0)
        E = affinity.translate(self.E(), xs, 0)
        x0, x1 = wo / 2.0 - 0.5, xs + S * 0.5
        if self.r:
            return union(demi, rect(x0, H - B, x1, H), rect(x0, 0, x1, B), E)
        # les deux ponts rattrapent en pente douce le dépassement du rond
        return union(demi, poly((x0, H + o), (x1, H), (x1, H - B), (x0, H + o - B)),
                     poly((x0, -o), (x1, 0), (x1, B), (x0, -o + B)), E)

    def g_Germandbls(self):
        """Le ẞ capital : un B dont l'épaule est ronde, et dont la taille et le pied ne touchent pas le fût."""
        S, B, e = self.S, self.B, self.emp
        w = self.w('Germandbls', 2 * S + 33 * self.k)
        Bb = B * self.fb
        ym = H * 0.535
        haut, xh = self.bol(0, ym - Bb / 2, H, w * 0.915, 0.30)
        bas, xb = self.bol(0, 0, ym + Bb / 2, w, 0.34)
        fut = self.fut(0, haut=False, bas=True, droite=False)
        if not self.r:
            fut = union(fut, rect(S * 0.5, 0, S, H))                       # le flanc qui borde le blanc reste droit
        g = union(fut, haut, bas,
                  rect(0, H - Bb, xh, H), rect(S / 2, ym - Bb / 2, max(xh, xb), ym + Bb / 2), rect(S / 2, 0, xb, Bb))
        vide = (12.0 * self.k) if not self.r else (2 * self.r + 5.0)      # le blanc entre le fût et la taille
        vide = self.creux_min(vide)
        g = g.difference(rect(S, ym - Bb / 2 - 0.5, S + vide, ym + Bb / 2 + 0.5))
        g = g.difference(rect(S, -5, S + vide * 0.9, Bb + 0.5))
        rr = min(w * 0.36, H * 0.34)                                      # l'épaule ronde, en haut à gauche
        coin = rect(-e - 1, H - rr, rr, H + 5).difference(Polygon([(rr + rr * math.cos(math.radians(a)), H - rr + rr * math.sin(math.radians(a))) for a in range(0, 360, 5)]))
        return g.difference(coin)

    # ------------------------------------------------------------------ les chiffres
    def wc(self):
        """La largeur commune des chiffres."""
        return self.w('chiffre', 2 * self.S + 29 * self.k)

    def g_zero(self):
        return self.anneau(self.wc(), n=max(self.n, 2.25))

    def g_one(self):
        S, B, e = self.S, self.B, self.emp
        F = self.w('un', S * 0.62 + 7 * self.k)            # l'avancée du drapeau
        xs = F
        x1 = xs + 1 + (self.ev + S * 0.25 if not self.r else 0.0)      # le drapeau mord sur le fût
        drapeau = poly((x1, H), (x1, H - B * 1.18), (0, H - B * 1.18 - F * 0.50), (0, H - F * 0.50 - B * 0.16))
        g = [self.fut(xs, haut=False, libre_haut=False), drapeau]
        if e:
            g += [rect(xs - e * 1.3, 0, xs + S + e * 1.3, self.Be)]
        return union(g)

    def g_two(self):
        S, B = self.S, self.B
        w = self.wc()
        T = H + self.o - B / 2.0
        cx, ry = w / 2.0, H * 0.275
        cy = T - ry
        rx = w / 2.0 - S * 0.48
        p_fin = (S * (0.50 if self.r else 0.36), B * 0.62)
        haut = self.sarc(cx, cy, rx, ry, 162, -22, n=min(self.n, 2.3))
        p = haut[-1]
        desc = bezier(p, (p[0] - rx * 0.16, p[1] - ry * 0.62), (p_fin[0] + w * 0.16, p_fin[1] + H * 0.20), p_fin, 22)
        col = self.trace(chaine(haut, desc), 0.95, bouts=(self.bt, 0))
        if not self.r:
            col = col.intersection(rect(0, B * 0.3, w + 20, H + 20))
        return union(col, self.bras(0, w, 0, B, -1, 'bas'))

    def _fil_three(self):
        S, B = self.S, self.B
        w = self.wc()
        T, Bo = H + self.o - B / 2.0, -self.o + B / 2.0
        ym = H * 0.535
        cxh, rxh = w * 0.47, w * 0.47 - S * 0.48
        cxb, rxb = w * 0.50, w * 0.50 - S * 0.48
        ryh, ryb = (T - ym) / 2.0, (ym - Bo) / 2.0
        n = min(self.n, 2.3)
        haut = chaine(self.sarc(cxh, T - ryh, rxh, ryh, 150, -90, n=n), [(cxh - rxh * 0.42, ym)])
        bas = chaine([(cxb - rxb * 0.48, ym)], self.sarc(cxb, Bo + ryb, rxb, ryb, 90, -150, n=n))
        return union(self.trace(haut, 0.95, bouts=(self.bt, 0)), self.trace(bas, 0.97, bouts=(0, self.bt)))

    def g_three(self):
        if self.r:
            return self._fil_three()
        S, B = self.S, self.B
        w = self.wc()
        Bm = B * 0.90
        ym = H * 0.535
        cxh, cxb = w * 0.45, w * 0.47
        haut, th, _ = self.arche(cxh, ym - Bm / 2.0, H + self.o, w * 0.94, 146, -90, Bb=Bm)
        bas, _, tb = self.arche(cxb, -self.o, ym + Bm / 2.0, w, 90, -146, Bb=Bm)
        g = [haut, bas, rect(cxh - S * 0.30, ym - Bm / 2.0, cxb + 1.0, ym + Bm / 2.0)]          # le nez du milieu
        if self.boule:
            g += [self.goutte(th, Bm * 0.5 + self.boule * 0.7), self.goutte(tb, Bm * 0.5 + self.boule * 0.7)]
        return union(g)

    def g_four(self):
        S, B, e = self.S, self.B, self.emp
        w = self.wc() + 4 * self.k
        xs = w - S - max(S * 0.30, 5 * self.k)
        yb = H * 0.215
        B4 = B * 0.95
        Sd = S * 0.98
        d = poly((0, yb + B4 * 0.9), (Sd * 1.12, yb + B4 * 0.9), (xs + S, H), (xs + S - Sd * 1.05, H))
        g = [self.fut(xs, haut=False, libre_haut=False), rect(0, yb, w, yb + B4), d]
        if e:
            g += [rect(xs - e, 0, xs + S + e, self.Be)]
        return union(g)

    def _fil_five(self):
        S, B = self.S, self.B
        w = self.wc()
        Bo = -self.o + B / 2.0
        x0 = w * 0.085
        yh = H * 0.625                                     # le haut du bol
        cy = (yh + Bo) / 2.0
        ry = (yh - Bo) / 2.0
        cx = w * 0.47
        rx = w - S * 0.48 - cx
        n = min(self.n, 2.3)
        bol = chaine([(x0 + S * 0.42, yh - B * 0.10)], self.sarc(cx, cy, rx, ry, 100, -90, n=n), self.sarc(cx, cy, cx - S * 0.46, ry, -90, -150, n=n))
        return union(self.trace(bol, 0.97, bouts=(0, self.bt)),
                     rect(x0, H * 0.50, x0 + S * 0.94, H),
                     affinity.translate(self.bras(0, w * 0.93 - x0, H - B, H, 1, 'haut'), x0, 0))

    def g_five(self):
        if self.r:
            return self._fil_five()
        S, B = self.S, self.B
        w = self.wc()
        x0 = w * 0.085
        yh = H * 0.635                                     # le haut du bol
        Bb = B * 0.95
        cx = w * 0.46
        bol, _, tb = self.arche(cx, -self.o, yh, w, 90, -146, Bb=Bb)
        g = [bol, rect(x0 + S * 0.3, yh - Bb, cx + 1.0, yh),                       # du fût au bol
             rect(x0, yh - Bb, x0 + S * 0.94, H),                                  # le fût
             affinity.translate(self.bras(0, w * 0.93 - x0, H - B, H, 1, 'haut'), x0, 0)]
        if self.boule:
            g.append(self.goutte(tb, Bb * 0.5 + self.boule * 0.7))
        return union(g)

    def _fil_six(self):
        S, B = self.S, self.B
        w = self.wc()
        T = H + self.o - B / 2.0
        h1 = H * 0.655
        an = self.anneau(w, n=max(self.n, 2.1), h0=0.0, h1=h1)
        xg = S * 0.50
        tige = chaine(bezier((xg, h1 * 0.52), (xg, H * 0.80), (w * 0.24, T), (w * 0.54, T), 20),
                      bezier((w * 0.54, T), (w * 0.72, T), (w * 0.86, H * 0.90), (w * 0.895, H * 0.775), 12))
        return union(an, self.trace(tige, 0.99, bouts=(0, self.bt)))

    def g_six(self):
        if self.r:
            return self._fil_six()
        S, B = self.S, self.B
        w = self.wc()
        n = max(self.n, 2.1)
        Bb = B * 0.92                                      # les barres du bol, un peu plus fines : le blanc reste ouvert
        h1 = H * 0.605 - self.o
        bol = self.anneau(w, n=n, h0=0.0, h1=h1, B=Bb)
        ry = H / 2.0 + self.o
        a0 = 46.0
        dos = bande_arc(w / 2.0, H / 2.0, w / 2.0, ry, max(w / 2.0 - S, 0.4), max(ry - B, 0.4), a0, 180, n, n * 0.94)
        g = [bol, dos, rect(0, h1 / 2.0, S, H / 2.0)]      # le dos tombe droit sur le flanc du bol
        if self.boule:
            po, pi = super_pt(w / 2.0, H / 2.0, w / 2.0, ry, a0, n), super_pt(w / 2.0, H / 2.0, w / 2.0 - S, ry - B, a0, n * 0.94)
            g.append(self.goutte(((po[0] + pi[0]) / 2.0, (po[1] + pi[1]) / 2.0), B * 0.5 + self.boule * 0.7))
        return union(g)

    def g_nine(self):
        return renverse(self.g_six(), self.wc() / 2.0, H / 2.0)

    def g_seven(self):
        S, B = self.S, self.B
        w = self.wc()
        Sd = S * 1.04
        x7 = w * 0.20
        d = poly((w - Sd * 1.08, H - B * 0.5), (w, H - B * 0.5), (x7 + Sd, 0), (x7, 0))
        haut = miroir(self.bras(0, w, H - B, H, 1, 'haut'), w / 2.0)
        return union(d, haut)

    def g_eight(self):
        S, B = self.S, self.B
        w = self.wc()
        Bm = B * 0.90
        ym = H * 0.535
        n = max(self.n, 2.05)
        wh = w * 0.905
        haut = affinity.translate(self.anneau(wh, n=n, h0=ym - Bm / 2.0 + self.o, h1=H, S=S * 0.95, B=Bm), (w - wh) / 2.0, 0)
        bas = self.anneau(w, n=n, h0=0.0, h1=ym + Bm / 2.0 - self.o, B=Bm)
        return union(haut, bas)

    # ------------------------------------------------------------------ la ponctuation (coordonnées visibles)
    def g_period(self):
        d = self.dpt()
        return self.v_pt(d / 2, d / 2 - 0.3 * self.o, d)

    def virgule(self):
        d, T = self.dpt(), self.gr
        if self.r:
            return self.v_ligne([(0.78 * T, 1.0 * T), (0.34 * T, -0.58 * T)], T)
        r = d / 2
        cx, cy = r, r - 0.3 * self.o
        yb = self.plancher(-0.70 * d)
        q = yb / (-0.70 * d)
        bout = (cx - 0.80 * r, yb)
        ext = bezier((cx + r, cy), (cx + r, cy - 1.25 * r), (cx + 0.25 * r, -0.50 * d * q), bout, 12)
        inte = bezier(bout, (cx - 0.20 * r, -0.36 * d * q), (cx - 0.02 * r, cy - 0.95 * r), (cx - 0.12 * r, cy - 0.5 * r), 12)
        return union(self.v_pt(cx, cy, d), Polygon(ext + inte).buffer(0))

    def g_comma(self):
        return self.virgule()

    def g_colon(self):
        d = self.dpt()
        return union(self.v_pt(d / 2, d / 2 - 0.3 * self.o, d), self.v_pt(d / 2, self._pt_haut(), d))

    def g_semicolon(self):
        d = self.dpt()
        x = 0.72 * self.gr if self.r else d / 2
        return union(self.virgule(), self.v_pt(x, self._pt_haut(), d))

    def _pt_haut(self):
        """La hauteur du centre du point du haut (deux-points, point-virgule)."""
        return max(self.Hc * 0.60, self.dpt() * 1.5 + self.blanc_min(8.0))

    def g_ellipsis(self):
        return self.cote_a_cote(self.g_period(), 3, self.blanc_min(max(6.0, 0.30 * self.gr)))

    def g_periodcentered(self):
        d = self.dpt() * 0.94
        return self.v_pt(d / 2, self.Hc * 0.48, d)

    def g_bullet(self):
        d = max(self.dpt() * 1.22, 30.0)
        return self.v_pt(d / 2, self.Hc * 0.48, d, n=2.0)

    def g_exclam(self):
        T, d = self.gr, self.dpt()
        g = self.blanc_min(max(7.0, 0.30 * T))
        if self.r:
            corps = self.v_ligne([(T / 2, self.Hc), (T / 2, d + g)], T)
            return union(corps, self.v_pt(T / 2, d / 2 - 0.3 * self.o, d))
        corps = poly((0, H), (1.06 * T, H), (0.80 * T, d + g), (0.26 * T, d + g))
        return union(corps, self.v_pt(0.53 * T, d / 2 - 0.3 * self.o, d))

    def g_exclamdown(self):
        return renverse(self.g_exclam(), None, H / 2)

    def _fil_question(self):
        T, Tb, d, Hc = self.gr, self.grb, self.dpt(), self.Hc
        g = max(7.0, 0.30 * T)
        w = self.w('question', 1.80 * T + 23 * self.k * self.lg)
        top = Hc + self.o - Tb / 2
        rx, ry, cx = w / 2 - T * 0.48, Hc * 0.238, w / 2
        cy = top - ry
        ys = d + g                                         # le bas du fût
        xs = cx - 0.03 * w
        haut = [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in range(170, -53, -4)]
        p = haut[-1]
        y1 = min(ys + 0.13 * Hc, p[1] - 3)
        desc = bezier(p, (p[0] - rx * 0.36, p[1] - ry * 0.34), (xs, y1 + (p[1] - y1) * 0.55), (xs, y1), 12)
        pts = chaine(haut, desc, [(xs, ys)])
        return union(self.v_trace(pts, T * 0.97, Tb, bouts=(self.bt, 0)), self.v_pt(xs, d / 2 - 0.3 * self.o, d))

    def g_question(self):
        if self.r:
            return self._fil_question()
        T, Tb, d, Hc = self.gr, self.grb, self.dpt(), self.Hc
        w = self.w('question', 1.85 * T + 21 * self.k)
        ys = d + self.blanc_min(max(7.0, 0.30 * T))            # le bas du fût
        ts = T * 0.94
        yb = ys + max(T * 0.26, 6.0)                       # le dessous de l'arche
        cx = w * 0.50
        arche, th, _ = self.arche(cx, yb, Hc + self.o, w, 162, -90, Sb=T * 0.97, Bb=Tb * 0.95)
        xs = cx - ts * 0.16
        g = [arche, rect(xs - ts / 2.0, ys, xs + ts / 2.0, yb + Tb * 0.95), self.v_pt(xs, d / 2.0 - 0.3 * self.o, d)]
        if self.boule:
            g.append(self.goutte(th, Tb * 0.5 + self.boule * 0.7))
        return union(g)

    def g_questiondown(self):
        return renverse(self.g_question(), None, H / 2)

    def g_quotesingle(self):
        T, Hc = self.gr, self.Hc
        h = Hc * 0.36
        if self.r:
            return self.v_ligne([(T / 2, Hc), (T / 2, Hc - h)], T)
        t = T * 0.70
        return poly((0, H), (t, H), (t * 0.80, H - h), (t * 0.20, H - h))

    def g_quotedbl(self):
        return self.cote_a_cote(self.g_quotesingle(), 2, self.blanc_min(max(5.0, 0.24 * self.gr)))

    def g_quoteright(self):
        v = self.virgule()
        return self.monte(v, self.Hc - self.haut_v(v))

    def g_quoteleft(self):
        return renverse(self.g_quoteright())

    def g_quotesinglbase(self):
        return self.virgule()

    def g_quotedblright(self):
        return self.cote_a_cote(self.g_quoteright(), 2, self.blanc_min(max(4.5, 0.2 * self.gr)))

    def g_quotedblleft(self):
        return self.cote_a_cote(self.g_quoteleft(), 2, self.blanc_min(max(4.5, 0.2 * self.gr)))

    def g_quotedblbase(self):
        return self.cote_a_cote(self.virgule(), 2, self.blanc_min(max(4.5, 0.2 * self.gr)))

    # -- les tirets et les signes de calcul
    def _tiret(self, l, y=None, t=None):
        y = self.Hc * 0.44 if y is None else y
        t = self.grb * 0.86 if t is None else t
        return self.v_rect(0, y - t / 2, l, y + t / 2)

    def g_hyphen(self):
        return self._tiret(self.w('hyphen', (12 + 0.9 * self.gr) * self.lg))

    def g_endash(self):
        return self._tiret(self.Hc * 0.58 * self.lg)

    def g_emdash(self):
        return self._tiret(self.Hc * 0.94 * self.lg)

    def g_underscore(self):
        t = self.grb * 0.62
        y = self.plancher(-self.Hc * 0.20)
        return self.v_rect(0, y, self.Hc * 0.62 * self.lg, y + t)

    def _calc(self):
        """Largeur et épaisseur des signes de calcul, et la hauteur de leur axe."""
        l = self.Hc * 0.60 * (0.5 + 0.5 * self.lg)
        t = 0.74 * (self.grb * 0.55 + self.gr * 0.45)
        return l, t, self.Hc * 0.48

    def g_minus(self):
        l, t, y = self._calc()
        return self.v_rect(0, y - t / 2, l, y + t / 2)

    def g_plus(self):
        l, t, y = self._calc()
        return union(self.v_rect(0, y - t / 2, l, y + t / 2), self.v_rect(l / 2 - t / 2, y - l / 2, l / 2 + t / 2, y + l / 2))

    def g_equal(self):
        l, t, y = self._calc()
        t *= 0.88
        e = self.blanc_min(max(t * 0.62, 7.0))
        return union(self.v_rect(0, y + e / 2, l, y + e / 2 + t), self.v_rect(0, y - e / 2 - t, l, y - e / 2))

    def g_multiply(self):
        l, t, y = self._calc()
        a = l * 0.43
        return union(self.v_ligne([(l / 2 - a, y - a), (l / 2 + a, y + a)], t), self.v_ligne([(l / 2 - a, y + a), (l / 2 + a, y - a)], t))

    def g_divide(self):
        l, t, y = self._calc()
        d = max(t * 0.98, self.dpt() * 0.60)
        e = self.blanc_min(max(5.0, t * 0.42))
        return union(self.v_rect(0, y - t / 2, l, y + t / 2), self.v_pt(l / 2, y + t / 2 + e + d / 2, d), self.v_pt(l / 2, y - t / 2 - e - d / 2, d))

    def _chevron(self, l, h, y, t):
        """Un chevron « < » : pointe à gauche en x = 0, large de l, haut de 2h. Renvoie (forme, épaisseur à plat du trait)."""
        xa = t * 0.6
        for i in range(4):                                 # la pointe du coin tombe en x = 0
            th = math.atan2(h, l - xa)
            xa = (t / 2) / math.sin(th)
        self._pente = th
        if self.r:
            return self.v_ligne([(l, y + h), (xa, y), (l, y - h)], t), t / math.sin(th)
        ux, uy = (l - xa), h
        n = math.hypot(ux, uy)
        ux, uy = ux / n * t, uy / n * t
        g = self.v_ligne([(l + ux, y + h + uy), (xa, y), (l + ux, y - h - uy)], t)
        return g.intersection(rect(-5, y - h, l + 4 * t, y + h)), t / math.sin(th)

    def g_less(self):
        l, t, y = self._calc()
        return self._chevron(l * 0.90, self.Hc * 0.30, y, t * 0.92)[0]

    def g_greater(self):
        return miroir(self.g_less())

    def _guillemet(self, n):
        t = min(self.grb * 0.78, 15.5) if not self.r else self.grb
        l = max(self.Hc * 0.22 * (0.4 + 0.6 * self.lg), t * 1.5)
        g, th = self._chevron(l, self.Hc * 0.215, self.Hc * 0.44, t)
        if n == 1:
            return g
        pas = th + max(self.acc['fin'] * (1.0 if self.r else 1.1), 0.42 * t, 6.5) / math.sin(self._pente)
        return union(g, affinity.translate(g, pas, 0))

    def g_guilsinglleft(self):
        return self._guillemet(1)

    def g_guillemotleft(self):
        return self._guillemet(2)

    def g_guilsinglright(self):
        return miroir(self._guillemet(1))

    def g_guillemotright(self):
        return miroir(self._guillemet(2))

    def g_asciicircum(self):
        l, t, y = self._calc()
        t *= 0.84
        Hc, h = self.Hc, self.Hc * 0.36
        if self.r:
            return self.v_ligne([(0, Hc - h), (l * 0.44, Hc - t * 0.5), (l * 0.88, Hc - h)], t)
        g = self.v_ligne([(-l * 0.1, Hc - h * 1.2), (l * 0.44, Hc - t * 0.6), (l * 0.98, Hc - h * 1.2)], t)
        return g.intersection(rect(-50, Hc - h, 2 * l, Hc + 20))

    def g_asciitilde(self):
        l, t, y = self._calc()
        t *= 0.90
        a = self.Hc * 0.085
        l *= 1.04
        pts = chaine(bezier((t * 0.3, y - a * 0.55), (l * 0.16, y + a * 1.9), (l * 0.34, y + a * 1.5), (l * 0.5, y), 14),
                     bezier((l * 0.5, y), (l * 0.66, y - a * 1.5), (l * 0.84, y - a * 1.9), (l - t * 0.3, y + a * 0.55), 14))
        return self.v_trace(pts, t)

    def g_bar(self):
        t = self.gr * (0.60 if not self.r else 1.0)
        return self.v_rect(0, self.plancher(-self.Hc * 0.18), t, self.plafond(self.Hc * 1.08))

    def g_slash(self):
        t = self.gr * (0.62 if not self.r else 1.0)
        l = self.Hc * 0.40 * (0.45 + 0.55 * self.lg)
        y0, y1 = -self.Hc * 0.10, self.Hc * 1.06
        if self.r:
            return self.v_ligne([(t * 0.5, y0), (l + t * 0.5, y1)], t)
        dx = l / (y1 - y0) * 8
        g = self.v_ligne([(t * 0.55 - dx, y0 - 8), (l + t * 0.55 + dx, y1 + 8)], t)
        return g.intersection(rect(-40, y0, l + 80, y1))

    def g_backslash(self):
        return miroir(self.g_slash())

    def g_parenleft(self):
        T, Hc = self.gr, self.Hc
        tm, tb = T * (0.74 if not self.r else 1.0), T * (0.42 if not self.r else 1.0)
        y1, y0 = self.plafond(Hc * 1.09), self.plancher(-Hc * 0.21)
        prof = Hc * 0.17 * (0.5 + 0.5 * self.lg)
        a = 58.0
        ry = (y1 - y0) / 2 / math.sin(math.radians(a))
        rx = prof / (1 - math.cos(math.radians(a)))
        cy, cx = (y0 + y1) / 2, rx + tm / 2
        plus = 0.0 if self.r else 5.0
        us = [(a + plus) - 2 * (a + plus) * i / 44 for i in range(45)]
        pts = [(cx - rx * math.cos(math.radians(u)), cy + ry * math.sin(math.radians(u))) for u in us]
        if self.r:
            return self.v_trace(pts, tm)

        def hw(i, si, total, tg):
            u = abs(2 * si / total - 1)
            return (tm - (tm - tb) * u ** 1.6) / 2
        return bande(pts, hw).intersection(rect(-20, y0, 200, y1))

    def g_parenright(self):
        return miroir(self.g_parenleft())

    def g_bracketleft(self):
        T, Tb, Hc = self.gr, self.grb, self.Hc
        ts, tb = T * (0.62 if not self.r else 1.0), Tb * (0.62 if not self.r else 1.0)
        y1, y0 = self.plafond(Hc * 1.08), self.plancher(-Hc * 0.20)
        l = max(ts * 1.9, Hc * 0.25 * (0.5 + 0.5 * self.lg))
        return union(self.v_rect(0, y0, ts, y1), self.v_rect(0, y1 - tb, l, y1), self.v_rect(0, y0, l, y0 + tb))

    def g_bracketright(self):
        return miroir(self.g_bracketleft())

    def g_braceleft(self):
        T, Hc = self.gr, self.Hc
        t = T * (0.56 if not self.r else 1.0)
        y1, y0 = self.plafond(Hc * 1.08), self.plancher(-Hc * 0.20)
        ym = (y0 + y1) / 2
        l = max(t * 2.5, Hc * 0.30 * (0.5 + 0.5 * self.lg))
        xm = l * 0.50                                      # l'axe du fût
        q = Hc * 0.15
        pts = chaine(bezier((l, y1 - t / 2), (xm + (l - xm) * 0.2, y1 - t / 2), (xm, y1 - t / 2 - q * 0.2), (xm, y1 - t / 2 - q), 10),
                     [(xm, ym + q * 1.15)],
                     bezier((xm, ym + q * 1.15), (xm, ym + q * 0.2), (xm * 0.6, ym), (t * 0.5, ym), 10),
                     bezier((t * 0.5, ym), (xm * 0.6, ym), (xm, ym - q * 0.2), (xm, ym - q * 1.15), 10),
                     [(xm, y0 + t / 2 + q)],
                     bezier((xm, y0 + t / 2 + q), (xm, y0 + t / 2 + q * 0.2), (xm + (l - xm) * 0.2, y0 + t / 2), (l, y0 + t / 2), 10))
        return self.v_trace(pts, t)

    def g_braceright(self):
        return miroir(self.g_braceleft())

    def g_asterisk(self):
        T, Hc = self.gr, self.Hc
        t = min(T * 0.40, 11.0) if not self.r else T
        R = max(Hc * 0.235, t * 1.55)
        cx, cy = R, Hc - R * 0.96
        g = []
        for a in (90, 30, 150):
            dx, dy = R * math.cos(math.radians(a)), R * math.sin(math.radians(a))
            g.append(self.v_ligne([(cx - dx, cy - dy), (cx + dx, cy + dy)], t))
        return union(g)

    def g_numbersign(self):
        T, Tb, Hc = self.gr, self.grb, self.Hc
        w = Hc * 0.80 * (0.45 + 0.55 * self.lg)
        p = Hc * 0.13                                      # la pente des montants
        g = [self.v_rect(0, Hc * y - Tb * 0.5, w, Hc * y + Tb * 0.5) for y in (0.33, 0.67)]
        for fx in (0.33, 0.70):
            x = w * fx - p / 2
            if self.r:
                g.append(self.v_ligne([(x, 0), (x + p, Hc)], T))
            else:
                g.append(self.v_ligne([(x - p * 0.1, -Hc * 0.1), (x + p * 1.1, Hc * 1.1)], T * 0.96).intersection(rect(-50, 0, w + 50, Hc)))
        return union(g)

    # ------------------------------------------------------------------ les signes (coordonnées nominales, comme les lettres)
    def g_dollar(self):
        S, B = self.S, self.B
        s = self.Sl()
        b = s.bounds
        cx = (b[0] + b[2]) / 2
        if self.r:
            return union(s, rect(cx - S / 2, -H * 0.10, cx + S / 2, H * 1.10))
        t = max(S * 0.40, 7.0)
        d = H * 0.105
        return union(s, rect(cx - t / 2, H - B * 0.5, cx + t / 2, H + d), rect(cx - t / 2, -d, cx + t / 2, B * 0.5))

    def g_cent(self):
        S, B = self.S, self.B
        f = 0.80
        if self.r:
            c = affinity.scale(self.g_C(), 0.86, f, origin=(0, 0))
            b = c.bounds
            cx = (b[0] + b[2]) / 2
            return union(c, rect(cx - S / 2, -H * 0.11, cx + S / 2, H * f + H * 0.11))
        c = affinity.scale(self.petit(f).g_C(), f, f, origin=(0, 0))
        b = c.bounds
        cx = (b[0] + b[2]) / 2
        t = max(S * 0.40, 7.0)
        d = H * 0.11
        return union(c, rect(cx - t / 2, H * f - B * 0.5, cx + t / 2, H * f + d), rect(cx - t / 2, -d, cx + t / 2, B * 0.5))

    def g_Euro(self):
        S, B = self.S, self.B
        w = self.w('C', 2 * S + 39 * self.k)
        c = self.g_C()
        t = max(B * 0.46, S * 0.34) if not self.r else B
        e = self.creux_min(max(t * 0.62, 5.0)) if not self.r else H * 0.14
        y = H * 0.50
        x0, x1 = -w * 0.085 - (2 if self.r else 0), w * 0.60
        return union(c, rect(x0, y + e / 2, x1, y + e / 2 + t), rect(x0, y - e / 2 - t, x1 - w * 0.04, y - e / 2))

    def g_yen(self):
        S, B = self.S, self.B
        y = self.g_Y()
        b = y.bounds
        cx = (b[0] + b[2]) / 2
        t = max(B * 0.44, S * 0.32) if not self.r else B
        l = (b[2] - b[0]) * 0.34 + S * 0.5
        e = self.creux_min(max(t * 0.7, 5.5)) if not self.r else H * 0.15
        y0 = max(H * 0.335 - 2 * t - e, (self.Be + 4.0) if self.emp else 0.0)
        return union(y, rect(cx - l, y0 + t + e, cx + l, y0 + 2 * t + e), rect(cx - l, y0, cx + l, y0 + t))

    def g_sterling(self):
        S, B = self.S, self.B
        w = self.w('sterling', 1.75 * S + 34 * self.k)
        T = H + self.o - B / 2.0
        xs = w * 0.20 + S * 0.5                            # l'axe du fût
        xr = w - S * 0.50
        cx, rx, ry = (xs + xr) / 2, (xr - xs) / 2, H * 0.255
        haut = chaine([(cx + rx * math.cos(math.radians(a)), T - ry + ry * math.sin(math.radians(a))) for a in range(18, 181, 6)],
                      [(xs, H * 0.36), (xs, B * 0.5)])
        Bm = B * 0.74
        return union(self.trace(haut, 0.97, bouts=(self.bt, 0)), self.bras(0, w, 0, B, -1, 'bas'),
                     rect(0, H * 0.47 - Bm / 2, xs + (w - xs) * 0.50, H * 0.47 + Bm / 2))

    def g_section(self):
        S, B = self.S, self.B
        h = H * 1.20 / 1.52
        w = self.w('section', 1.75 * S + 21 * self.k)
        kw = dict(self.s_kw)
        kw.pop('renfle', None)
        s = s_forme(w, S, B, self.o, h=h, **kw)
        g = union(affinity.translate(s, 0, h * 0.52), s)
        return affinity.translate(g, 0, -H * 0.115)

    def g_paragraph(self):
        S, B = self.S, self.B
        t = S * (0.46 if not self.r else 1.0)
        e = self.creux_min(max(t * 0.62, 5.0)) if not self.r else H * 0.17
        y0 = -H * 0.14
        ry = H * 0.27                                      # le bol : sa demi-hauteur, sa largeur
        xb = ry if not self.r else ry * 0.8
        x1 = xb + t + e
        bol = Polygon([(xb + xb * math.cos(math.radians(a)), H - ry + ry * math.sin(math.radians(a))) for a in range(90, 271, 6)])
        if self.r:
            bol = bol.difference(bol.buffer(-S, quad_segs=6))
        return union(bol, rect(xb - 0.5, H - B * (0.9 if not self.r else 1.0), x1 + t, H), rect(xb, y0, xb + t, H), rect(x1, y0, x1 + t, H))

    def g_ampersand(self):
        S, B = self.S, self.B
        w = self.w('ampersand', 2 * S + 50 * self.k)
        T, Bo = H + self.o - B / 2.0, -self.o + B / 2.0
        P = lambda fx, y: (w * fx, y)
        pts = chaine(
            bezier(P(0.93, 49), P(0.90, 21), P(0.66, Bo), P(0.42, Bo), 18),
            bezier(P(0.42, Bo), P(0.17, Bo), P(0.055, 13), P(0.065, 28), 14),
            bezier(P(0.065, 28), P(0.075, 44), P(0.30, 53), P(0.45, 62), 14),
            bezier(P(0.45, 62), P(0.58, 70), P(0.66, 77), P(0.655, 85), 10),
            bezier(P(0.655, 85), P(0.65, 96), P(0.54, T), P(0.45, T), 10),
            bezier(P(0.45, T), P(0.33, T), P(0.25, 94), P(0.25, 84), 10),
            bezier(P(0.25, 84), P(0.25, 71), P(0.36, 59), P(0.50, 45), 12),
            [P(0.50, 45), P(1.02, -6)])
        g = self.trace(pts, 0.96)
        return g.intersection(rect(-50, -self.o - 0.01, 2 * w, H + 20))

    def g_at(self):
        t = self.S
        Dy = H * 1.13
        w = self.w('at', Dy * (0.40 + 0.60 * self.lg))
        cx, cy = w / 2, H * 0.445
        Rx, Ry = w / 2 - t / 2, Dy / 2 - t / 2
        rx1, ry1 = w * 0.205 - t / 2, Dy * 0.215 - t / 2    # le petit rond du milieu
        cx1 = cx - w * 0.035
        xs = cx1 + rx1                                     # le fût du « a »
        a0, a1 = -24.0, 291.0
        pj = (cx + Rx * math.cos(math.radians(a0)), cy + Ry * math.sin(math.radians(a0)))
        tx, ty = -Rx * math.sin(math.radians(a0)), Ry * math.cos(math.radians(a0))
        l = math.hypot(tx, ty)
        tx, ty = tx / l, ty / l
        d = math.hypot(pj[0] - xs, pj[1] - (cy - ry1 * 0.5))
        queue = bezier((xs, cy - ry1 * 0.45), (xs, cy - ry1 * 0.45 - d * 0.55), (pj[0] - tx * d * 0.5, pj[1] - ty * d * 0.5), pj, 16)
        dehors = arc(cx, cy, Rx, Ry, a0, a1, 3.0)
        ligne = chaine([(xs, cy + ry1 * 1.02)], queue, dehors)
        g = LineString(ligne).buffer(t / 2.0, cap_style='flat', join_style='round')
        rond = bande_arc(cx1, cy, rx1 + t / 2, ry1 + t / 2, max(rx1 - t / 2, 0.3), max(ry1 - t / 2, 0.3), 0, 360)
        return union(g, rond)

    def g_percent(self):
        S = self.S
        t = S
        ry = H * 0.215
        rx = ry * (0.50 + 0.50 * self.lg) + (0 if self.r else (t - 9) * 0.35)
        e = H * 0.20 * (0.4 + 0.6 * self.lg)
        w = 4 * rx + e
        r1 = bande_arc(rx, H - ry + self.o * 0.5, rx, ry, max(rx - t, 0.3), max(ry - t * 0.86, 0.3), 0, 360, max(self.n, 2.0))
        r2 = affinity.translate(r1, w - 2 * rx, -(H - 2 * ry + self.o))
        barre = self.droit((w * 0.285, 0), (w * 0.715, H), t * 0.92, rect(-50, 0, w + 50, H))
        if not self.r:                                     # la barre garde ses distances avec les deux zéros
            manque = self.acc['fin'] - barre.distance(r1)
            if manque > 0:
                dx = manque / math.cos(math.atan2(w * 0.43, H))
                r2 = affinity.translate(r2, 2 * dx, 0)
                barre = affinity.translate(barre, dx, 0)
        return union(r1, r2, barre)

    def _petite(self, nom, haut, trait):
        """Une petite lettre (pour © ® ™ ª º) : haute de `haut`, au trait de `trait`."""
        f = haut / H
        if self.r:
            return affinity.scale(self.dessin(nom), 0.5 + 0.5 * f, f, origin=(0, 0))
        fac = trait / f / self.S
        s_kw = dict(self.s_kw)
        s_kw.pop('renfle', None)
        p = self.variante(S=self.S * fac, B=self.B * fac * (1.0 if self.B / self.S > 0.9 else 1.06), k=self.k * 1.12,
                          emp=self.emp * fac, Be=self.Be * fac, bec=self.bec * fac, ev=0.0, boule=self.boule * fac, s_kw=s_kw)
        return affinity.scale(p.dessin(nom), f, f, origin=(0, 0))

    def _cercle(self, lettre):
        S, sg = self.S, self.signes
        t = (sg.get('cercle') or min(S * 0.36, 9.5)) if not self.r else S
        D = H * 1.0
        Rx = D / 2 * (0.42 + 0.58 * self.lg) if self.r else D / 2
        an = bande_arc(Rx, H / 2, Rx, D / 2 + self.o, Rx - t, D / 2 + self.o - t, 0, 360)
        l = self._petite(lettre, H * sg.get('haut', 0.47), sg.get('lettre') or max(t * 1.05, 8.5))
        b = l.bounds
        place = 2 * (Rx - t) * 0.70
        if b[2] - b[0] > place:
            l = affinity.scale(l, place / (b[2] - b[0]), 1, origin=(b[0], 0))
            b = l.bounds
        l = affinity.translate(l, Rx - (b[0] + b[2]) / 2 + (H * 0.012 if lettre == 'C' else 0), H / 2 - (b[1] + b[3]) / 2)
        return union(an, l)

    def g_copyright(self):
        return self._cercle('C')

    def g_registered(self):
        return self._cercle('R')

    def g_trademark(self):
        t = self.signes.get('tm') or max(min(self.S * 0.38, 9.5), 7.5)
        h = H * 0.46
        a = self._petite('T', h, t)
        m = self._petite('M', h, t)
        e = self.blanc_min(4.5) + 2 * self.r
        g = union(affinity.translate(a, -a.bounds[0], 0), affinity.translate(m, -m.bounds[0] + (a.bounds[2] - a.bounds[0]) + e, 0))
        return affinity.translate(g, 0, H - h)

    def _ordinal(self, lettre):
        t = self.signes.get('ordinal') or max(min(self.S * 0.40, 10.5), 8.0)
        h = H * 0.50
        l = self._petite(lettre, h, t)
        l = affinity.translate(l, -l.bounds[0], H - h)
        b = l.bounds
        tb = (self.signes.get('barre') or t * 0.72) if not self.r else self.B
        e = self.blanc_min(5.0) + 2 * self.r
        y = H - h if self.r else b[1]
        return union(l, rect(b[0] + (b[2] - b[0]) * 0.06, y - e - tb, b[2] - (b[2] - b[0]) * 0.06, y - e))

    def g_ordfeminine(self):
        return self._ordinal('A')

    def g_ordmasculine(self):
        return self._ordinal('O')

    def g_degree(self):
        S = self.S
        t = (self.signes.get('degre') or min(S * 0.42, 11.0)) if not self.r else S
        R = H * 0.20 if not self.r else H * 0.16
        return bande_arc(R, H - R + self.o, R, R, R - t, R - t, 0, 360)

    # ------------------------------------------------------------------ les accents (coordonnées visibles, autour de l'ancre)
    def _aigu(self, sens=1, x=0.0, large=1.0):
        a = self.acc
        g, h, T = a['g'], a['h'], self.gr
        d = h * 0.55 * sens                                # le haut penche de ce côté
        if self.r:
            return self.v_ligne([(x - d / 2, g), (x + d / 2, g + h)], T)
        tt = min(T * 0.72, 19.0 * a['gras']) * large
        tb = tt * 0.52
        return poly((x - d / 2 - tb / 2, g), (x - d / 2 + tb / 2, g), (x + d / 2 + tt / 2, g + h), (x + d / 2 - tt / 2, g + h))

    def g_acutecomb(self):
        return self._aigu(1)

    def g_gravecomb(self):
        return self._aigu(-1)

    def g_uni030B(self):
        a = self.acc
        e = (min(self.gr * 0.72, 19.0 * a['gras']) * 0.80 + a['fin'] * 1.15) / 2 if not self.r else (self.gr + max(3.0, a['fin'])) / 2
        return union(self._aigu(1, -e, 0.80), self._aigu(1, e, 0.80))

    def _chapeau(self, sens=1):
        a = self.acc
        g, h, l, T = a['g'], a['h'], a['l'], self.gr
        t = min(T * 0.40, 10.5 * a['gras']) if not self.r else T
        y0, y1 = (g, g + h) if sens > 0 else (g + h, g)
        if self.r:
            return self.v_ligne([(-l, y0), (0, y1), (l, y0)], t)
        ang = math.atan2(h, l)
        th, tv = t / math.sin(ang), t / math.cos(ang)
        s = 1 if sens > 0 else -1
        return poly((-l, y0), (0, y1), (l, y0), (l - th, y0), (0, y1 - s * tv), (-l + th, y0))

    def g_uni0302(self):
        return self._chapeau(1)

    def g_uni030C(self):
        return self._chapeau(-1)

    def g_uni0308(self):
        a = self.acc
        d = min(self.gr * 0.70, 17.5 * a['gras']) if not self.r else self.gr
        e = max(a['fin'], d * 0.34)
        y = a['g'] + d / 2
        return union(self.v_pt(-(d + e) / 2, y, d), self.v_pt((d + e) / 2, y, d))

    def g_uni0307(self):
        a = self.acc
        d = min(self.gr * 0.76, 19.0 * a['gras']) if not self.r else self.gr
        if a['haut'] and not self.r:                       # un plafond : l'accent ne monte pas plus haut au-dessus de sa lettre
            d = min(d, a['haut'] - a['g'])
        return self.v_pt(0, a['g'] + d / 2, d)

    def g_uni0304(self):
        a = self.acc
        t = min(self.grb * 0.58, 12.5 * a['gras']) if not self.r else self.grb
        y = a['g'] + 1.0
        return self.v_rect(-a['l'] * 0.92, y, a['l'] * 0.92, y + t)

    def g_tildecomb(self):
        a = self.acc
        g, h, l = a['g'], a['h'] * 0.86, a['l'] * 1.02
        t = min(self.gr * 0.40, 10.5 * a['gras']) if not self.r else self.gr
        if a['onde'] and not self.r:
            t, h = a['onde']
        y0, y1 = g + t / 2, g + h - t / 2
        m, q = (y0 + y1) / 2, (y1 - y0)
        pts = chaine(bezier((-l + t * 0.2, y0 + q * 0.18), (-l * 0.70, y1 + q * 0.55), (-l * 0.30, y1 + q * 0.25), (0, m), 12),
                     bezier((0, m), (l * 0.30, y0 - q * 0.25), (l * 0.70, y0 - q * 0.55), (l - t * 0.2, y1 - q * 0.18), 12))
        return self.v_trace(pts, t)

    def g_uni0306(self):
        a = self.acc
        g, h, l = a['g'], a['h'] * 0.90, a['l'] * 0.88
        tb = min(self.grb * 0.50, 11.0 * a['gras']) if not self.r else self.grb
        ts = min(self.gr * 0.36, 9.5 * a['gras']) if not self.r else self.gr
        if self.r:
            pts = [((l - ts / 2) * math.cos(math.radians(u)), g + h + (h - ts / 2) * math.sin(math.radians(u))) for u in range(180, 361, 6)]
            return self.v_trace(pts, ts, libre0=False, libre1=False)
        return bande_arc(0, g + h, l, h, l - ts, h - tb, 180, 360)

    def g_uni030A(self):
        a = self.acc
        R = a['anneau']
        t = min(self.gr * 0.30, 7.2 * a['gras'], R * 0.62, R - a['oeil'] / 2.0) if not self.r else self.gr      # l'œil de l'anneau reste ouvert
        g = a['g'] - (1.0 if self.r or a['g'] < 9 else 0.0)
        if a['haut'] and not self.r:
            R = min(R, (a['haut'] - g) / 2.0)
            t = min(t, R - a['oeil'] / 2.0) if a['oeil'] else t
        if a['bague'] and not self.r:                      # une fonte cernée : l'anneau gras, son œil réduit à un point
            t = min(a['bague'], R - 1.0)
        if self.r:
            R = max(R, t / 2 + 3.0)
            pts = [((R - t / 2) * math.cos(math.radians(u)), g + R + (R - t / 2) * math.sin(math.radians(u))) for u in range(0, 361, 8)]
            return self.v_trace(pts, t, libre0=False, libre1=False)
        return bande_arc(0, g + R, R, R, R - t, R - t, 0, 360)

    def g_uni0326(self):
        """La virgule souscrite."""
        if self.cadre and not self.r:                      # dans une plaque : une goutte courte, qui reste dans le cadre
            g = self.acc['fin'] + 0.6                       # sous une lettre ronde, qui déborde un peu, le blanc reste assez large
            h = -self.cadre[0] + 0.6 - g
            l = min(self.gr * 0.50, 15.0)
            return poly((-l * 0.48, -g), (l * 0.52, -g), (l * 0.16, -g - h), (-l * 0.30, -g - h))
        v = self.virgule()
        f = 0.80 if not self.r else 1.0
        v = affinity.scale(v, f, f, origin=(0, 0))
        b = v.bounds
        v = affinity.translate(v, -(b[0] + b[2]) / 2 - self.r, 0)
        return self.monte(v, -self.acc['g'] * (0.9 if self.r else 1.0) - self.haut_v(v))

    def _goutte_dessous(self, sens):
        """Une marque pleine sous la lettre : une tête ronde qui mord sur elle, une queue qui file d'un côté
        (sens -1 : vers la gauche, la cédille ; +1 : vers la droite, l'ogonek)."""
        d = min(self.gr * 0.60, 15.0 * self.acc['gras'])
        r = d / 2.0
        cx, cy = 0.0, -r * 0.42
        yb = cy - r - d * 0.74
        bout = (cx - 0.95 * r, yb)
        ext = bezier((cx + r, cy), (cx + r, cy - 1.25 * r), (cx + 0.30 * r, yb + d * 0.22), bout, 12)
        inte = bezier(bout, (cx - 0.25 * r, yb + d * 0.36), (cx - 0.05 * r, cy - 0.95 * r), (cx - 0.15 * r, cy - 0.5 * r), 12)
        g = union(Point(cx, cy).buffer(r, quad_segs=12), Polygon(ext + inte).buffer(0), rect(cx - r * 0.8, cy, cx + r * 0.8, 3.0))
        return g if sens < 0 else affinity.scale(g, -1, 1, origin=(cx, 0))

    def g_uni0327(self):
        """La cédille : un col, puis une boucle ouverte à gauche."""
        T = self.gr
        if self.acc['plein'] and not self.r:
            return self._goutte_dessous(-1)
        if self.r:
            t, R = T, max(6.0, T * 0.42)
            yc = -T * 0.5 - R
        else:
            t = min(T * 0.34, 9.0 * self.acc['gras'])
            prof = 17.6 + t * 0.52                          # jusqu'où elle descend
            q = min(1.0, (-self.plancher(-prof) - t * 0.52) / 17.6)
            R, yc = 6.6 * q, -11.0 * q
        col = [(1.5, 2.5), (-0.5, yc + R)]
        boucle = [(-0.5 + R * 0.92 * math.sin(math.radians(u)), yc + R * math.cos(math.radians(u))) for u in range(0, 226, 9)]
        return self.v_trace(chaine(col, boucle), t * 1.05, t * 0.92, libre0=False)

    def g_uni0328(self):
        """L'ogonek : part du pied de la lettre, creuse à gauche, finit en remontant à droite."""
        T = self.gr
        if self.acc['plein'] and not self.r:
            return affinity.translate(self._goutte_dessous(1), -min(T * 0.60, 15.0 * self.acc['gras']) * 0.5, 0)
        t = min(T * 0.34, 9.0 * self.acc['gras']) if not self.r else T
        p = 17.0 if not self.r else max(15.0, T * 0.9)
        if not self.r:
            p = min(p, (-self.plancher(-p * 0.92 - t * 0.55) - t * 0.55) / 0.92)
        pts = chaine(bezier((0, 2.5), (-p * 0.50, -p * 0.20), (-p * 0.62, -p * 0.62), (-p * 0.34, -p * 0.84), 12),
                     bezier((-p * 0.34, -p * 0.84), (-p * 0.14, -p * 1.0), (p * 0.14, -p * 0.98), (p * 0.30, -p * 0.80), 8))
        return self.v_trace(pts, t * 1.05, t * 0.95, libre0=False)

    def g_caron_alt(self):
        """Le caron en apostrophe du Ľ : un coin posé en haut à droite du fût (l'ancre est son coin haut gauche)."""
        T, Hc = self.gr, self.Hc
        h = Hc * 0.30
        if self.r:
            return self.v_ligne([(T * 0.62, 0), (T * 0.30, -h)], T)
        t = min(T * 0.62, 16.5 * self.acc['gras'])
        return poly((0, 0), (t, 0), (t * 0.62, -h), (t * 0.18, -h))

    # ------------------------------------------------------------------ répartition
    NOMS = {'A': 'A', 'D': 'D', 'E': 'E', 'F': 'F', 'I': 'I', 'L': 'L', 'O': 'O', 'R': 'R', 'S': 'Sl', 'T': 'T', 'U': 'U'}

    def dessin(self, nom):
        """La forme brute d'un glyphe, dessinée par cette structure-ci."""
        if nom in self.NOMS:
            return getattr(self, self.NOMS[nom])()
        return getattr(self, 'g_' + nom.replace('.', '_'))()

    def a(self, nom):
        return nom in self.NOMS or hasattr(self, 'g_' + nom.replace('.', '_'))
