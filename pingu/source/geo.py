#!/usr/bin/env python3
"""La géométrie des lettres : les formes de base et les outils qui les tracent.

Unités : hauteur de capitale = 100, y vers le haut, la ligne de pied est à 0.
Chaque lettre est une forme (shapely) ; les styles la découpent ensuite en deux plaques d'encre.
"""
import math
from shapely.geometry import Polygon, MultiPoint, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

H = 100.0


# ------------------------------------------------------------------ briques
def union(*parts):
    plat = []
    for p in parts:
        if isinstance(p, (list, tuple)):
            plat.extend(p)
        else:
            plat.append(p)
    return unary_union([p for p in plat if p is not None and not p.is_empty])


def rect(x0, y0, x1, y1):
    return box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def poly(*pts):
    return Polygon(pts).buffer(0)


def fut(x0, x1, y0, y1, ev=0.0, bas=True, haut=True, n=14):
    """Un fût vertical. ev = évasement : un bout libre (bas/haut = True) s'élargit de ev de chaque côté ;
    un bout qui rejoint une autre forme (False) reste à la taille du milieu."""
    if not ev:
        return rect(x0, y0, x1, y1)
    g, d = [], []
    for i in range(n + 1):
        t = i / n
        y = y0 + (y1 - y0) * t
        if bas and haut:
            c = ev * (1 - abs(2 * t - 1) ** 2.2)
        elif haut:
            c = ev * (1 - t ** 2.6)
        elif bas:
            c = ev * (1 - (1 - t) ** 2.6)
        else:
            c = ev
        g.append((x0 + c, y))
        d.append((x1 - c, y))
    return Polygon(g + d[::-1]).buffer(0)


def barre(x0, x1, y0, y1, ev=0.0, bas=True, haut=True, n=10):
    """Une barre horizontale qui finit libre à x1. ev = évasement du bout libre, du côté bas et/ou haut."""
    if not ev:
        return rect(x0, y0, x1, y1)
    h, b = [], []
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t
        c = ev * (1 - t ** 2.6)
        h.append((x, y1 - (c if haut else 0)))
        b.append((x, y0 + (c if bas else 0)))
    return Polygon(b + h[::-1]).buffer(0)


def super_pt(cx, cy, rx, ry, a, n=2.0):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    e = 2.0 / n
    return (cx + rx * math.copysign(abs(c) ** e, c), cy + ry * math.copysign(abs(s) ** e, s))


def bande_arc(cx, cy, rxo, ryo, rxi, ryi, a0, a1, n=2.0, ni=None, pas=3.0):
    """Une bande entre deux superellipses, de l'angle a0 à a1 (degrés, sens trigonométrique)."""
    ni = n if ni is None else ni
    k = max(4, int(abs(a1 - a0) / pas))
    ext = [super_pt(cx, cy, rxo, ryo, a0 + (a1 - a0) * i / k, n) for i in range(k + 1)]
    inte = [super_pt(cx, cy, rxi, ryi, a0 + (a1 - a0) * i / k, ni) for i in range(k + 1)]
    if abs(a1 - a0) >= 360:
        return Polygon(ext[:-1], [inte[:-1]]).buffer(0)
    return Polygon(ext + inte[::-1]).buffer(0)


def bezier(p0, c1, c2, p3, n=24):
    pts = []
    for i in range(n + 1):
        t = i / n
        m = 1 - t
        pts.append((m**3 * p0[0] + 3 * m * m * t * c1[0] + 3 * m * t * t * c2[0] + t**3 * p3[0],
                    m**3 * p0[1] + 3 * m * m * t * c1[1] + 3 * m * t * t * c2[1] + t**3 * p3[1]))
    return pts


def arc(cx, cy, rx, ry, a0, a1, pas=4.0):
    k = max(3, int(abs(a1 - a0) / pas))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / k)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / k))) for i in range(k + 1)]


def chaine(*morceaux):
    """Colle des listes de points bout à bout, sans doubler les points de raccord."""
    pts = []
    for m in morceaux:
        for p in m:
            if not pts or math.hypot(p[0] - pts[-1][0], p[1] - pts[-1][1]) > 1e-6:
                pts.append(p)
    return pts


def _tangentes(pts):
    n = len(pts)
    out = []
    for i in range(n):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy) or 1.0
        out.append((dx / l, dy / l))
    return out


def longueurs(pts):
    s = [0.0]
    for i in range(1, len(pts)):
        s.append(s[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    return s


def bande(pts, hw, coupe0=None, coupe1=None):
    """Un trait d'épaisseur variable le long d'une ligne de points, bouts coupés droit.

    hw : demi-épaisseur : un nombre, ou une fonction hw(i, s, total, (tx, ty)).
    coupe0, coupe1 : direction de la coupe au départ et à l'arrivée (par défaut : perpendiculaire au trait).
    """
    tg = _tangentes(pts)
    s = longueurs(pts)
    total = s[-1]
    bords = []
    for i, (p, t) in enumerate(zip(pts, tg)):
        w = hw(i, s[i], total, t) if callable(hw) else hw
        nx, ny = -t[1], t[0]
        if i == 0 and coupe0 is not None:
            nx, ny, w = _coupe(coupe0, nx, ny, w)
        if i == len(pts) - 1 and coupe1 is not None:
            nx, ny, w = _coupe(coupe1, nx, ny, w)
        bords.append(((p[0] + nx * w, p[1] + ny * w), (p[0] - nx * w, p[1] - ny * w)))
    quads = []
    for i in range(len(bords) - 1):
        q = MultiPoint([bords[i][0], bords[i][1], bords[i + 1][0], bords[i + 1][1]]).convex_hull
        if q.geom_type == 'Polygon':
            quads.append(q)
    return unary_union(quads)


def _coupe(c, nx, ny, w):
    l = math.hypot(*c) or 1.0
    cx, cy = c[0] / l, c[1] / l
    if cx * nx + cy * ny < 0:
        cx, cy = -cx, -cy
    proj = max(0.25, cx * nx + cy * ny)
    return cx, cy, w / proj


def ep_dir(B, S):
    """Demi-épaisseur selon la direction du trait : B quand il file à plat, S quand il monte ou descend."""
    def hw(i, s, total, t):
        return (B + (S - B) * t[1] * t[1]) / 2
    return hw


def plume(pts, W, e, angle, coins=None):
    """Un trait de pinceau plat : la plume (W de large, e d'épais, tenue à `angle` degrés) glisse le long des points.
    Les montées et descentes sont grasses, les traits à plat plus maigres ; les bouts gardent la forme du pinceau."""
    a = math.radians(angle)
    ux, uy = math.cos(a) * W / 2, math.sin(a) * W / 2
    vx, vy = -math.sin(a) * e / 2, math.cos(a) * e / 2
    coins = [(ux + vx, uy + vy), (ux - vx, uy - vy), (-ux - vx, -uy - vy), (-ux + vx, -uy + vy)]
    morceaux = []
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        m = MultiPoint([(x0 + cx, y0 + cy) for cx, cy in coins] + [(x1 + cx, y1 + cy) for cx, cy in coins]).convex_hull
        if m.geom_type == 'Polygon':
            morceaux.append(m)
    return unary_union(morceaux)


def adoucir(g, convexe=2.0, concave=1.5, seg=10):
    """Arrondit les angles comme de l'encre qui a coulé : les creux se remplissent, les pointes s'émoussent."""
    if concave:
        g = g.buffer(concave, quad_segs=seg).buffer(-concave, quad_segs=seg)
    if convexe:
        g = g.buffer(-convexe, quad_segs=seg).buffer(convexe, quad_segs=seg)
    return g


def polygones(g):
    if g is None or g.is_empty:
        return []
    if g.geom_type == 'Polygon':
        return [g]
    return [q for q in getattr(g, 'geoms', []) for q in polygones(q)]


def chemin_geo(g, tol=0.12):
    """Une forme shapely -> un chemin SVG (à remplir en evenodd : les trous restent des trous)."""
    d = []
    for q in polygones(g):
        q = q.simplify(tol) if tol else q
        for anneau in [q.exterior] + list(q.interiors):
            pts = list(anneau.coords)[:-1]
            if len(pts) >= 3:
                d.append("M" + " L".join("%.1f,%.1f" % (x, y) for x, y in pts) + " Z")
    return " ".join(d)


def poser(g, s, ox, oy, angle=0.0, centre=None):
    """Passe des unités de la lettre aux pixels de l'affiche (y vers le bas), avec une petite rotation au besoin."""
    if angle:
        g = affinity.rotate(g, angle, origin=centre or 'centroid')
    return affinity.affine_transform(g, [s, 0, 0, -s, ox, oy])


# ------------------------------------------------------------------ le S, partagé par toutes les structures droites
def s_ligne(w, S, B, o=1.5, milieu=0.52, bout0=30, bout1=30, serre=0.035, pente=None, allonge=0.29, h=H):
    """La ligne médiane du S : deux bols reliés par une échine en diagonale. Renvoie (points, indice du milieu, pente)."""
    T = h + o - B / 2
    Bo = -o + B / 2
    Mi = h * milieu
    xlu = S * 0.48 + w * serre                 # le bol du haut est plus étroit que celui du bas
    xru = w - S * 0.48 - w * (serre + 0.012)
    xll = S * 0.48
    xrl = w - S * 0.48
    cxu = (xlu + xru) / 2 + w * 0.012
    cxl = (xll + xrl) / 2 - w * 0.012
    yU = (T + Mi) / 2 + h * 0.012
    yL = (Mi + Bo) / 2 - h * 0.012
    if pente is None:                          # plus le S est étroit, plus l'échine est raide
        corde = math.degrees(math.atan2(yU - yL, xrl - xlu))
        pente = corde * 0.66
    th = math.radians(pente)
    dx, dy = math.cos(th), -math.sin(th)
    A2, A3, A4 = (xlu, yU), (w / 2, Mi), (xrl, yL)
    haut = chaine(arc(cxu, yU, xru - cxu, T - yU, bout0, 90), arc(cxu, yU, cxu - xlu, T - yU, 90, 180))
    e1 = bezier(A2, (xlu, yU - (yU - Mi) * 0.78), (A3[0] - dx * w * allonge, A3[1] - dy * w * allonge), A3, 20)
    e2 = bezier(A3, (A3[0] + dx * w * allonge, A3[1] + dy * w * allonge), (xrl, yL + (Mi - yL) * 0.78), A4, 20)
    bas = chaine(arc(cxl, yL, xrl - cxl, yL - Bo, 0, -90), arc(cxl, yL, cxl - xll, yL - Bo, -90, -180 + bout1))
    pts = chaine(haut, e1)
    im = len(pts) - 1
    return chaine(pts, e2, bas), im, pente


def s_forme(w, S, B, o=1.5, cote=0.93, echine=1.0, renfle=0.0, coupe=None, **kw):
    """Le S. renfle : les deux bouts s'épaississent (un bout « en goutte »). coupe : (dx, dy) direction de la coupe du bout du haut
    (celle du bas est la même, retournée) ; par défaut la coupe est d'équerre."""
    pts, im, pente = s_ligne(w, S, B, o, **kw)
    s = longueurs(pts)
    sm = s[im]
    Sc = S * cote
    bosse = max(0.0, S * echine - (B + (Sc - B) * math.sin(math.radians(pente)) ** 2)) / 2

    def hw(i, si, total, t):
        e = (B + (Sc - B) * t[1] * t[1]) / 2 + bosse * math.exp(-((si - sm) / (0.20 * w + 6)) ** 2)
        if renfle:
            e += renfle * (math.exp(-(si / (S * 0.45)) ** 2) + math.exp(-((total - si) / (S * 0.45)) ** 2))
        return e
    c0 = coupe
    c1 = (-coupe[0], -coupe[1]) if coupe else None
    return bande(pts, hw, c0, c1)


# ------------------------------------------------------------------ structure « bloc » : bâtons gras, réglables
class Bloc:
    """Capitales bâtons. S = fût, B = barre, k = largeur des blancs, n = carrure des ronds (2 = ellipse),
    ev = évasement des bouts libres, emp = empattement (0 = aucun), Be = épaisseur de l'empattement, bec = hauteur des becs."""

    def __init__(self, S=27, B=23, k=1.0, n=2.0, o=1.5, ev=0.0, emp=0.0, Be=14, bec=0.0, W=None, ybar=0.13, s_kw=None, yR=0.43,
                 abar=0.82, fm=0.88, fb=0.92, Ad=1.10):
        self.S, self.B, self.k, self.n, self.o, self.ev = S, B, k, n, o, ev
        self.emp, self.Be, self.bec, self.W = emp, Be, bec, W or {}
        self.ybar, self.s_kw, self.yR = ybar, s_kw or {}, yR
        self.abar, self.fm, self.fb, self.Ad = abar, fm, fb, Ad

    def w(self, nom, defaut):
        return self.W.get(nom, defaut)

    # -- petits outils
    def fut(self, x0, y0=0, y1=H, haut=True, bas=True, gauche=True, droite=True, libre_bas=True, libre_haut=True):
        """Un fût de largeur S posé à x0, avec ses empattements s'il y en a (haut/bas : où en mettre)."""
        S, e, Be = self.S, self.emp, self.Be
        g = [fut(x0, x0 + S, y0, y1, self.ev, libre_bas, libre_haut)]
        if e:
            xa = x0 - (e if gauche else 0)
            xb = x0 + S + (e if droite else 0)
            if bas:
                g.append(rect(xa, y0, xb, y0 + Be))
            if haut:
                g.append(rect(xa, y1 - Be, xb, y1))
        return union(g)

    def bras(self, x0, x1, y0, y1, bec=0, cote='milieu'):
        """Une barre qui finit libre à x1. bec : +1 un bec qui descend, -1 un bec qui monte.
        cote : 'bas' (barre posée sur la ligne de pied), 'haut' (sous la ligne de tête) ou 'milieu'."""
        g = [barre(x0, x1, y0, y1, self.ev * 0.9, bas=(cote != 'bas'), haut=(cote != 'haut'))]
        if self.emp and bec:
            bw = self.S * 0.44
            h = self.bec or self.Be * 0.9
            if bec == 1:
                g.append(rect(x1 - bw, y0 - h, x1, y1))
            if bec == -1:
                g.append(rect(x1 - bw, y0, x1, y1 + h))
        return union(g)

    # -- les onze lettres de LAFLEURSTUDIO
    def L(self):
        S, B = self.S, self.B
        w = self.w('L', S + 36 * self.k)
        return union(self.fut(0, bas=False), self.bras(-self.emp, w, 0, B, -1, 'bas'))

    def E(self):
        S, B = self.S, self.B
        w = self.w('E', S + 39 * self.k)
        bm = B * self.fm
        ym = H * 0.515
        return union(self.fut(0, haut=False, bas=False),
                     self.bras(-self.emp, w - 1.5 * self.k, H - B, H, 1, 'haut'),
                     self.bras(S / 2, w - 7 * self.k, ym - bm / 2, ym + bm / 2),
                     self.bras(-self.emp, w, 0, B, -1, 'bas'))

    def F(self):
        S, B = self.S, self.B
        w = self.w('F', S + 37 * self.k)
        bm = B * self.fm
        ym = H * 0.49
        return union(self.fut(0, haut=False),
                     self.bras(-self.emp, w, H - B, H, 1, 'haut'),
                     self.bras(S / 2, w - 7.5 * self.k, ym - bm / 2, ym + bm / 2))

    def T(self):
        S, B = self.S, self.B
        w = self.w('T', S + 53 * self.k)
        d = self.bras(w / 2, w, H - B, H, 1, 'haut')
        return union(self.fut((w - S) / 2, haut=False, libre_haut=False), d, affinity.scale(d, -1, 1, origin=(w / 2, 0)))

    def I(self):
        return self.fut(0)

    def U(self):
        S, B, ev = self.S, self.B, self.ev
        w = self.w('U', 2 * S + 30 * self.k)
        ryo = min(w / 2, 47.0)
        yc = ryo - self.o
        bol = bande_arc(w / 2, yc, w / 2 - ev, ryo, w / 2 - S + ev, ryo - B, 180, 360, self.n, self.n * 0.94)
        return union(bol, self.fut(0, yc, H, bas=False, libre_bas=False), self.fut(w - S, yc, H, bas=False, libre_bas=False))

    def D(self):
        S, B = self.S, self.B
        w = self.w('D', 2 * S + 31 * self.k)
        xc = S + (w - 2 * S) * 0.16
        rxo, ryo = w - xc, H / 2
        bol = bande_arc(xc, H / 2, rxo, ryo, rxo - S * 1.02, ryo - B, -90, 90, self.n, self.n * 0.94)
        e = self.emp
        return union(self.fut(0, haut=False, bas=False), rect(-e, H - B, xc, H), rect(-e, 0, xc, B), bol)

    def O(self):
        S, B = self.S, self.B
        w = self.w('O', 2 * S + 44 * self.k)
        return bande_arc(w / 2, H / 2, w / 2, H / 2 + self.o, w / 2 - S * 1.03, H / 2 + self.o - B, 0, 360, self.n, self.n * 0.94)

    def R(self):
        S, B = self.S, self.B
        w = self.w('R', 2 * S + 27 * self.k)
        yb = H * self.yR
        Bb = B * self.fb
        xc = S + (w - 2 * S) * 0.28
        wb = w * 0.955
        rxo, ryo, cy = wb - xc, (H - yb) / 2, (H + yb) / 2
        bol = bande_arc(xc, cy, rxo, ryo, rxo - S * 0.98, ryo - Bb, -90, 90, self.n, self.n * 0.94)
        Sd = S * 1.12
        xa = S + (w - 2 * S) * 0.30
        ev = self.ev
        jambe = poly((xa, yb + Bb * 0.6), (xa + Sd, yb + Bb * 0.6), (w + ev, 0), (w - Sd - ev, 0))
        e = self.emp
        g = [self.fut(0, haut=False), rect(-e, H - Bb, xc, H), rect(S / 2, yb, xc, yb + Bb), bol, jambe]
        if e:
            g.append(rect(w - Sd - e * 0.3, 0, w + e, self.Be))
        return union(g)

    def A(self):
        S, B = self.S, self.B
        Sd = S * self.Ad
        w = self.w('A', 2 * Sd + 40 * self.k)
        ta = S * (0.62 if not self.emp else 0.95)
        m = (w / 2 - ta / 2) / H
        ys = (w - 2 * Sd) / (2 * m)
        yb0 = H * self.ybar
        yb1 = yb0 + B * self.abar
        dehors = poly((0, 0), (w / 2 - ta / 2, H), (w / 2 + ta / 2, H), (w, 0))
        bas = poly((Sd, 0), (w - Sd, 0), (w - Sd - m * yb0, yb0), (Sd + m * yb0, yb0))
        g = dehors.difference(bas)
        if ys > yb1 + 2:
            g = g.difference(poly((Sd + m * yb1, yb1), (w - Sd - m * yb1, yb1), (w / 2, ys)))
        e = self.emp
        if e:
            g = union(g, rect(-e, 0, Sd + e, self.Be), rect(w - Sd - e, 0, w + e, self.Be),
                      rect(w / 2 - ta / 2 - e * 0.8, H - self.Be * 0.9, w / 2 + ta / 2, H))
        return g

    def Sl(self):
        S, B = self.S, self.B
        w = self.w('S', 1.9 * S + 24 * self.k)
        kw = dict(self.s_kw)
        if self.ev and 'renfle' not in kw:
            kw['renfle'] = self.ev * 0.9
        return s_forme(w, S, B, self.o, **kw)

    def lettre(self, c):
        g = {'L': self.L, 'A': self.A, 'F': self.F, 'E': self.E, 'U': self.U, 'R': self.R,
             'S': self.Sl, 'T': self.T, 'D': self.D, 'I': self.I, 'O': self.O}[c]()
        x0 = g.bounds[0]
        g = affinity.translate(g, -x0, 0)
        return g, g.bounds[2]


# côtés des lettres, pour l'espacement : d = droit, r = rond, o = ouvert
COTES = {'L': 'do', 'A': 'oo', 'F': 'do', 'E': 'de', 'U': 'dd', 'R': 'dj', 'S': 'ss', 'T': 'tt', 'D': 'dr', 'I': 'dd', 'O': 'rr'}
PART = {'d': 1.0, 'r': 0.55, 'o': 0.30, 'e': 0.62, 'j': 0.55, 's': 0.66, 't': 0.28}


def approches(c, a):
    g, d = COTES[c]
    return a * PART[g], a * PART[d]
