"""Des couches aux contours : on empile la pierre, on creuse, on soude. Chaque lettre est vérifiée contre un second calcul, en polygones."""
from pathops import Path, PathOp, op
import numpy as np, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
from atelier import bouge, pose


def chemin(C):
    g = Path(); p = g.getPen()
    for c in C:
        if c[0] == 'M': p.moveTo(c[1])
        elif c[0] == 'L': p.lineTo(c[1])
        elif c[0] == 'C': p.curveTo(*c[1:])
        else: p.closePath()
    return op(Path(), g, PathOp.UNION, fix_winding=True)
def U(*g):
    r = Path()
    for x in g: r = op(r, x, PathOp.UNION, fix_winding=True)
    return r
def moins(a, b): return op(a, b, PathOp.DIFFERENCE, fix_winding=True)
def bouge_(g, dx=0, dy=0, k=1): return g.transform(k, 0, 0, k, dx, dy)
def segments(g):
    """les contours d'un chemin : [[(moveTo, (p,)), (lineTo, (p,)), (curveTo, (a, b, p))…]]"""
    o = []
    for v, p in g.segments:
        if v == 'moveTo': o.append([])
        if v not in ('closePath', 'endPath'): o[-1].append((v, p))
    return o
N = 24; TS = np.linspace(0, 1, N+1)[1:]
def _points(S):
    P = []
    for v, p in S:
        if v in ('moveTo', 'M', 'lineTo', 'L'): P.append(p[0])
        elif v in ('curveTo', 'C'):
            a = P[-1]; b, c, d = p; t = TS; x = np.outer((1-t)**3, a)+np.outer(3*t*(1-t)**2, b)+np.outer(3*t*t*(1-t), c)+np.outer(t**3, d); P += list(map(tuple, x))
        elif v == 'qCurveTo':
            q = [P[-1]]+list(p); on = q[0]
            for i in range(1, len(q)-1):
                e = q[i+1] if i == len(q)-2 else ((q[i][0]+q[i+1][0])/2, (q[i][1]+q[i+1][1])/2); t = TS; x = np.outer((1-t)**2, on)+np.outer(2*t*(1-t), q[i])+np.outer(t*t, e); P += list(map(tuple, x)); on = e
    return P
def poly_(C):
    """un contour en polygone ; deux points confondus à un cheveu près n'en font qu'un, sinon le calcul croit que le bord se croise"""
    P = _points([(c[0], c[1:]) for c in C if c[0] != 'Z']); q = Polygon([p for i, p in enumerate(P) if abs(p[0]-P[i-1][0])+abs(p[1]-P[i-1][1]) > 1e-6]); return q if q.is_valid else q.buffer(0)
def plat(g):
    """un chemin en polygones : les pleins moins les vides"""
    r = None
    for s in segments(g):
        P = _points(s)
        if len(P) > 2: q = Polygon(P).buffer(0); r = q if r is None else r.symmetric_difference(q)
    return r if r is not None else Polygon()
def _paquets(L):
    """les couches qui se suivent et font la même chose vont ensemble"""
    o = []
    for s, C in L:
        s = '+' if s in '+f' else '-'
        if o and o[-1][0] == s: o[-1][1].append(C)
        else: o.append((s, [C]))
    return o
def _peint(L, f, u, m):
    r = None
    for s, G in _paquets(L): x = u([f(c) for c in G]); r = (x if r is None else u([r, x])) if s == '+' else (r if r is None else m(r, x))
    return r
def propre(g, seuil=130):
    """sans les miettes ni les trous d'épingle : personne ne les voit, ils salissent juste le contour"""
    r = Path()
    for c in g.contours:
        if abs(c.area) >= seuil: r.addPath(c) if hasattr(r, 'addPath') else c.draw(r.getPen())
    return r
def ecart(a, b): d = a.symmetric_difference(b); return d.buffer(-.3).area
def peint(L, qui=''):
    """les couches '+', 'f' (pierre) et '-', 'e' (creux), dans l'ordre ; rend (chemin, polygones)"""
    vrai = _peint(L, poly_, unary_union, lambda a, b: a.difference(b)); pire = None
    for k in range(12):                                    # quand deux bords se confondent, le calcul exact peut se tromper : on décale chaque pièce d'un rien et on recommence
        r_ = np.random.default_rng(k); d = lambda C: bouge(C, (lambda x, y: lambda p: (p[0]+x, p[1]+y))(*r_.uniform(-.02, .02, 2)*k))
        g = _peint([(s, d(C)) for s, C in L], chemin, lambda G: U(*G), moins); e = ecart(plat(g), vrai)
        if pire is None or e < pire[0]: pire = (e, g)
        if e < 1: break
    if pire[0] >= 1: print('à voir', qui, round(pire[0], 1))
    return propre(pire[1]), vrai
