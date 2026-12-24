#!/usr/bin/env python3
"""Le bord d'encre : une forme nette devient une forme imprimée, puis un contour de fonte.

1. encre()    : le contour ondule (comme une plaque qui a un peu bavé), les angles s'arrondissent.
2. courbes()  : les polygones deviennent des courbes de Bézier (ajustement de Schneider).
3. dessine()  : les courbes passent dans un stylo fontTools, en courbes quadratiques (TrueType).

Unités : celles de la lettre (hauteur de capitale = 100). dessine() multiplie par l'échelle de la fonte.
"""
import math
import numpy as np
import shapely
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from fontTools.cu2qu import curve_to_quadratic


def polygones(g):
    if g is None or g.is_empty:
        return []
    if g.geom_type == 'Polygon':
        return [g]
    return [q for p in getattr(g, 'geoms', []) for q in polygones(p)]


# ------------------------------------------------------------------ 1. l'encre
OCTAVE = 0.45


class Champ:
    """Un champ de déplacement lisse : quelques ondes de directions et de longueurs tirées au sort.
    longueur : la taille d'une ondulation ; ampleur : le déplacement moyen (écart type)."""

    def __init__(self, graine, longueur=22.0, ampleur=0.85, n=6, octave=None):
        octave = OCTAVE if octave is None else octave
        r = np.random.default_rng(graine)
        ang = r.uniform(0, 2 * np.pi, (2, 2 * n))
        lam = np.concatenate([longueur * r.uniform(0.75, 1.5, (2, n)), longueur * 0.5 * r.uniform(0.75, 1.4, (2, n))], axis=1)
        self.kx, self.ky = np.cos(ang) * 2 * np.pi / lam, np.sin(ang) * 2 * np.pi / lam
        self.ph = r.uniform(0, 2 * np.pi, (2, 2 * n))
        poids = np.concatenate([np.ones(n), np.full(n, octave)])
        self.a = ampleur * poids * math.sqrt(2.0 / (n * (1 + octave * octave)))

    def __call__(self, pts):
        x, y = pts[:, 0:1], pts[:, 1:2]
        return np.stack([(np.sin(x * self.kx[i] + y * self.ky[i] + self.ph[i]) * self.a).sum(1) for i in (0, 1)], axis=1)


def encre(g, graine, longueur=22.0, ampleur=0.85, coule=1.2, pas=1.3, mini=3.0):
    """Passe une forme dans la presse : le bord ondule, puis l'encre coule (les angles s'arrondissent, les fentes se bouchent).
    mini : aire sous laquelle un éclat d'encre ou un trou disparaît."""
    if g is None or g.is_empty:
        return g
    champ = Champ(graine, longueur, ampleur) if ampleur else None
    morceaux = []
    for q in polygones(g):
        if champ is not None:
            q = shapely.segmentize(q, pas)
            ext = np.asarray(q.exterior.coords)[:-1]
            trous = [np.asarray(t.coords)[:-1] for t in q.interiors]
            q = Polygon(ext + champ(ext), [t + champ(t) for t in trous])
        q = q.buffer(0)
        if not q.is_empty:
            morceaux.append(q)
    g = shapely.unary_union(morceaux)
    if coule:
        g = g.buffer(coule, quad_segs=6).buffer(-2 * coule, quad_segs=6).buffer(coule, quad_segs=6)
    out = []
    for q in polygones(g):
        if q.area < mini:
            continue
        out.append(Polygon(q.exterior, [t for t in q.interiors if Polygon(t).area >= mini]))
    return shapely.unary_union(out) if out else Polygon()


# ------------------------------------------------------------------ 2. les courbes
def _points(b, u):
    m = 1 - u
    return (m ** 3)[:, None] * b[0] + (3 * m * m * u)[:, None] * b[1] + (3 * m * u * u)[:, None] * b[2] + (u ** 3)[:, None] * b[3]


def _une(P, u, t0, t1):
    """La meilleure cubique qui part de P[0] dans la direction t0 et arrive en P[-1] par la direction t1."""
    m = 1 - u
    A0, A1 = (3 * m * m * u)[:, None] * t0, (3 * m * u * u)[:, None] * t1
    R = P - ((m ** 3 + 3 * m * m * u)[:, None] * P[0] + (3 * m * u * u + u ** 3)[:, None] * P[-1])
    c00, c01, c11 = (A0 * A0).sum(), (A0 * A1).sum(), (A1 * A1).sum()
    x0, x1 = (A0 * R).sum(), (A1 * R).sum()
    det = c00 * c11 - c01 * c01
    L = float(np.hypot(*(P[-1] - P[0])))
    if abs(det) > 1e-9:
        a0, a1 = (x0 * c11 - x1 * c01) / det, (c00 * x1 - c01 * x0) / det
    else:
        a0 = a1 = L / 3
    if not (1e-3 * L < a0 < 4 * L + 1e-6) or not (1e-3 * L < a1 < 4 * L + 1e-6):
        a0 = a1 = L / 3
    return np.array([P[0], P[0] + t0 * a0, P[-1] + t1 * a1, P[-1]])


def _recale(b, P, u):
    d1 = 3 * (b[1:] - b[:-1])
    d2 = 2 * (d1[1:] - d1[:-1])
    m = 1 - u
    Q = _points(b, u) - P
    Q1 = (m * m)[:, None] * d1[0] + (2 * m * u)[:, None] * d1[1] + (u * u)[:, None] * d1[2]
    Q2 = m[:, None] * d2[0] + u[:, None] * d2[1]
    den = (Q1 * Q1).sum(1) + (Q * Q2).sum(1)
    den = np.where(np.abs(den) < 1e-12, 1e-12, den)
    return np.clip(u - (Q * Q1).sum(1) / den, 0.0, 1.0)


def _tangente(P, i, k=2):
    a, b = P[max(0, i - k)], P[min(len(P) - 1, i + k)]
    t = b - a
    return t / (np.hypot(*t) or 1.0)


def _ajuste(P, t0, t1, tol, out):
    n = len(P)
    if n <= 2:
        d = float(np.hypot(*(P[-1] - P[0]))) / 3
        out.append(np.array([P[0], P[0] + t0 * d, P[-1] + t1 * d, P[-1]]))
        return
    s = np.r_[0.0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    u = s / s[-1]
    b = _une(P, u, t0, t1)
    for tour in range(5):
        e = ((_points(b, u) - P) ** 2).sum(1)
        i = int(e.argmax())
        if e[i] <= tol * tol:
            out.append(b)
            return
        if e[i] > (6 * tol) ** 2:
            break
        u = _recale(b, P, u)
        b = _une(P, u, t0, t1)
    e = ((_points(b, u) - P) ** 2).sum(1)
    i = int(e.argmax())
    if e[i] <= tol * tol:
        out.append(b)
        return
    i = min(max(i, 1), n - 2)
    tc = _tangente(P, i)
    _ajuste(P[:i + 1], t0, -tc, tol, out)
    _ajuste(P[i:], tc, t1, tol, out)


def _coins(P, seuil):
    """Les vrais angles d'un anneau fermé : là où le contour tourne d'un coup, sur un seul point."""
    a = P - np.roll(P, 1, axis=0)
    b = np.roll(P, -1, axis=0) - P
    ang = np.degrees(np.abs(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1))))
    return [int(i) for i in np.nonzero(ang > seuil)[0]]


def anneau_en_courbes(P, tol=0.3, coin=50.0):
    """Un anneau fermé (points, sans répéter le premier) -> une liste de cubiques qui se suivent et se referment."""
    P = np.asarray(P, dtype=float)
    garde = np.r_[True, np.hypot(*(P[1:] - P[:-1]).T) > 1e-6]
    P = P[garde]
    if len(P) > 1 and np.hypot(*(P[0] - P[-1])) < 1e-6:
        P = P[:-1]
    if len(P) < 3:
        return []
    coins = _coins(P, coin)
    out = []
    if not coins:                                   # tout est lisse : on part de l'endroit le plus droit
        a = P - np.roll(P, 2, axis=0)
        b = np.roll(P, -2, axis=0) - P
        tourne = np.abs(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1)))
        i0 = int(tourne.argmin())
        Q = np.vstack([np.roll(P, -i0, axis=0), P[i0]])
        t = (Q[1] - Q[-2])
        t = t / (np.hypot(*t) or 1.0)
        _ajuste(Q, t, -t, tol, out)
        return out
    n = len(P)
    for j, c in enumerate(coins):
        d = coins[(j + 1) % len(coins)]
        idx = [(c + k) % n for k in range(((d - c) % n or n) + 1)]
        Q = P[idx]
        t0 = Q[min(1, len(Q) - 1)] - Q[0]
        t1 = Q[max(len(Q) - 2, 0)] - Q[-1]
        _ajuste(Q, t0 / (np.hypot(*t0) or 1.0), t1 / (np.hypot(*t1) or 1.0), tol, out)
    return out


def courbes(g, tol=0.3):
    """Une forme -> une liste de contours ; chaque contour est une liste de cubiques (tableaux 4x2).
    Le dehors tourne dans le sens des aiguilles d'une montre, les trous dans l'autre (règle TrueType)."""
    contours = []
    for q in polygones(g):
        q = orient(q, sign=-1.0)
        for anneau in [q.exterior] + list(q.interiors):
            c = anneau_en_courbes(np.asarray(anneau.coords)[:-1], tol)
            if c:
                contours.append(c)
    return contours


# ------------------------------------------------------------------ 3. le stylo
def dessine(contours, stylo, echelle=7.0, dx=0.0, dy=0.0, erreur=1.0):
    """Trace les contours dans un stylo TrueType : points entiers, courbes quadratiques."""
    for c in contours:
        pts = [np.round((b + (dx, dy)) * echelle) for b in c]
        for i in range(len(pts)):                    # les raccords tombent sur le même point entier
            pts[i][0] = pts[i - 1][3]
        stylo.moveTo(tuple(map(int, pts[0][0])))
        for b in pts:
            if np.allclose(b[0], b[3]):
                continue
            corde = b[3] - b[0]
            long = float(np.hypot(*corde))
            droite = all(abs(float(v[0] * corde[1] - v[1] * corde[0])) < 0.6 * long for v in (b[1] - b[0], b[2] - b[0]))
            if droite:
                stylo.lineTo(tuple(map(int, b[3])))
            else:
                q = curve_to_quadratic([tuple(p) for p in b], erreur)
                stylo.qCurveTo(*[(int(round(x)), int(round(y))) for x, y in q[1:]])
        stylo.closePath()


def compte(contours):
    return sum(len(c) for c in contours)
