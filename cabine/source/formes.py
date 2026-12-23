# Les formes de Cabine : des blocs, des disques, des polygones, et des cheveux blancs qu'on retire.
import math
from pathops import Path, PathOp, op

H = 700             # hauteur des capitales
C = 44              # la bande : le blanc qui sépare les deux pièces d'une lettre (mesuré sur l'enseigne : de 28 à 58)
F = 245             # un fût (mesuré sur l'enseigne)
K = 0.5522847498    # arc de cercle en courbe


def poly(pts):
    p = Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close(); return p


def rect(x0, y0, x1, y1):
    return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def ell(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    p = Path(); p.moveTo(cx + rx, cy)
    p.cubicTo(cx + rx, cy + K * ry, cx + K * rx, cy + ry, cx, cy + ry)
    p.cubicTo(cx - K * rx, cy + ry, cx - rx, cy + K * ry, cx - rx, cy)
    p.cubicTo(cx - rx, cy - K * ry, cx - K * rx, cy - ry, cx, cy - ry)
    p.cubicTo(cx + K * rx, cy - ry, cx + rx, cy - K * ry, cx + rx, cy)
    p.close(); return p


def plus(*ps):
    out = ps[0]
    for p in ps[1:]:
        out = op(out, p, PathOp.UNION)
    return out


def moins(a, *ps):
    for p in ps:
        a = op(a, p, PathOp.DIFFERENCE)
    return a


def dans(a, b):
    return op(a, b, PathOp.INTERSECTION)


def cheveu(x0, y0, x1, y1, e=C):
    """Un trait blanc de (x0, y0) à (x1, y1), bouts coupés d'équerre."""
    d = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / d * e / 2, (x1 - x0) / d * e / 2
    return poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)])


def demi(cx, cy, rx, ry, cote):
    """Un demi-disque : cote = 'd' (droite), 'g', 'h' (haut), 'b'."""
    G = 5000
    boite = {'d': rect(cx, cy - G, cx + G, cy + G), 'g': rect(cx - G, cy - G, cx, cy + G),
             'h': rect(cx - G, cy, cx + G, cy + G), 'b': rect(cx - G, cy - G, cx + G, cy)}[cote]
    return dans(ell(cx, cy, rx, ry), boite)


def bouge(p, dx=0.0, dy=0.0, sx=1.0, sy=1.0):
    q = Path()
    for verbe, pts in p.segments:
        pts = [(x * sx + dx, y * sy + dy) for x, y in pts]
        if verbe == 'moveTo': q.moveTo(*pts[0])
        elif verbe == 'lineTo': q.lineTo(*pts[0])
        elif verbe == 'qCurveTo': q.quadTo(*pts[0], *pts[1])
        elif verbe == 'curveTo': q.cubicTo(*pts[0], *pts[1], *pts[2])
        elif verbe == 'closePath': q.close()
    return q


def tourne(p, cx, cy):
    """Demi-tour autour de (cx, cy)."""
    return bouge(p, 2 * cx, 2 * cy, -1, -1)


def miroir(p, cx):
    return bouge(p, 2 * cx, 0, -1, 1)
