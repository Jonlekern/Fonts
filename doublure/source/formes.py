"""Les briques : des contours en courbes de Bézier, l'arête évasée, le bras, l'ovale, le filet parallèle."""
import numpy as np, pathops
from pathops import Path, PathOp, op
F = 28.0                                   # le filet : la même largeur partout
K = .5523


class Suite(list):
    """un départ, puis des courbes (a, b, arrivée)"""

def ch(p, *c): return Suite([p, *c])
def inv(s):
    pts = [s[0]] + [c[2] for c in s[1:]]; return Suite([pts[-1]] + [(c[1], c[0], pts[i]) for i, c in reversed(list(enumerate(s[1:])))])
def suite(*l):
    """des suites bout à bout"""
    r = Suite(l[0])
    for s in l[1:]: r += s[1:]
    return Suite(r)
def ar(p, q, w=0, m=.5):
    """une arête de p à q, tirée de w vers l'intérieur : elle s'ouvre surtout aux bouts"""
    if not w: return [p, q]
    vx, vy = q[0]-p[0], q[1]-p[1]; M = (p[0]+vx*m+w, p[1]+vy*m); r = 1-m
    return ch(p, ((p[0]+vx*m*.34+w*.70, p[1]+vy*m*.34), (M[0]-vx*m*.4, M[1]-vy*m*.4), M), ((M[0]+vx*r*.4, M[1]+vy*r*.4), (q[0]-vx*r*.34+w*.70, q[1]-vy*r*.34), q))
def bout(p, q):
    """le bord d'un bras : plat au départ, il s'ouvre vers le bout"""
    vx, vy = q[0]-p[0], q[1]-p[1]; return ch(p, ((p[0]+vx*.45, p[1]+vy*.06), (p[0]+vx*.78, p[1]+vy*.5), q))
def paral(s, d):
    """la courbe parallèle, à d sur la gauche du sens de marche"""
    def pt(a, b, c, e, t): return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*e
    def tg(a, b, c, e, t): v = (1-t)**2*(b-a)+2*(1-t)*t*(c-b)+t*t*(e-c); return v/np.hypot(*v)
    n = lambda v: np.array([-v[1], v[0]]); r = []; p = np.array(s[0], float)
    for a, b, q in s[1:]:
        A = [p, np.array(a, float), np.array(b, float), np.array(q, float)]
        for t0, t1 in ((0, .5), (.5, 1)):
            f = lambda t: pt(*A, t)+d*n(tg(*A, t)); P, Q, M = f(t0), f(t1), f((t0+t1)/2); u, v = tg(*A, t0), tg(*A, t1)
            mat = np.array([u, -v]).T; rhs = (8*M-P-Q)/3-P-Q
            x, y = np.linalg.solve(mat, rhs) if abs(np.linalg.det(mat)) > .03 else (np.hypot(*(Q-P))/3,)*2
            if min(x, y) < 0: x = y = np.hypot(*(Q-P))/3
            if not r: r = [tuple(P)]
            r.append((tuple(P+u*x), tuple(Q-v*y), tuple(Q)))
        p = A[3]
    return Suite(r)


def poly(*s):
    """un contour fermé : des points (droites) et des suites (courbes)"""
    g = Path(); pen = g.getPen(); d = None
    def va(p):
        nonlocal d
        if d is None: pen.moveTo(p)
        elif abs(d[0]-p[0])+abs(d[1]-p[1]) > .01: pen.lineTo(p)
        d = p
    for x in s:
        if isinstance(x, Suite):
            va(x[0])
            for a, b, q in x[1:]: pen.curveTo(a, b, q); d = q
        elif isinstance(x, list):
            for p in x: va(p)
        else: va(x)
    pen.closePath(); return U(g)
def boite(x0, y0, x1, y1): return poly((x0, y0), (x0, y1), (x1, y1), (x1, y0))
def arcs(x0, y0, x1, y1, k=K, kv=None):
    cx, cy, a, b = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2, (y1-y0)/2; kv = kv or k
    return ch((x0, cy), ((x0, cy+b*kv), (cx-a*k, y1), (cx, y1)), ((cx+a*k, y1), (x1, cy+b*kv), (x1, cy)), ((x1, cy-b*kv), (cx+a*k, y0), (cx, y0)), ((cx-a*k, y0), (x0, cy-b*kv), (x0, cy)))
def ov(*a, **k): return poly(arcs(*a, **k))
def U(*g):
    r = Path()
    for x in g: r = op(r, x, PathOp.UNION, fix_winding=True)
    return r
def moins(a, *b):
    for x in b: a = op(a, x, PathOp.DIFFERENCE, fix_winding=True)
    return a
def et(a, b): return op(a, b, PathOp.INTERSECTION, fix_winding=True)
def bouge(g, dx=0, dy=0, sx=1, sy=1): return g.transform(sx, 0, 0, sy, dx, dy)
def bouge_s(s, dx=0, dy=0): m = lambda p: (p[0]+dx, p[1]+dy); return Suite([m(s[0])]+[tuple(map(m, c)) for c in s[1:]])
def tourne(g, cx, cy): return g.transform(-1, 0, 0, -1, 2*cx, 2*cy)


def segments(g):
    """[(points, courbe?)…] par contour, pour écrire ou mesurer"""
    out = []
    for c in g.contours:
        l = []; 
        for v, p in c.segments: l.append((v, p))
        out.append(l)
    return out
def chemin(g):
    d = ''; f = lambda p: f'{p[0]:.2f} {-p[1]:.2f}'
    for c in segments(g):
        for v, p in c:
            if v == 'moveTo': d += 'M'+f(p[0])
            elif v == 'lineTo': d += 'L'+f(p[0])
            elif v == 'curveTo': d += 'C'+' '.join(map(f, p))
            elif v == 'qCurveTo':
                q = list(p)
                for i in range(len(q)-1): e = q[i+1] if i == len(q)-2 else ((q[i][0]+q[i+1][0])/2, (q[i][1]+q[i+1][1])/2); d += 'Q'+f(q[i])+' '+f(e)
            elif v in ('closePath', 'endPath'): d += 'Z'
    return d
def plat(g, n=14):
    """en polygone, pour mesurer"""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    r = None
    for c in segments(g):
        o = []
        for v, p in c:
            if v in ('moveTo', 'lineTo'): o.append(p[0])
            elif v == 'curveTo':
                a = o[-1]; o += [tuple((1-t)**3*a[i]+3*(1-t)**2*t*p[0][i]+3*(1-t)*t*t*p[1][i]+t**3*p[2][i] for i in (0, 1)) for t in np.linspace(0, 1, n+1)[1:]]
            elif v == 'qCurveTo':
                q = list(p)
                for k in range(len(q)-1):
                    e = q[k+1] if k == len(q)-2 else ((q[k][0]+q[k+1][0])/2, (q[k][1]+q[k+1][1])/2); a = o[-1]
                    o += [tuple((1-t)**2*a[i]+2*(1-t)*t*q[k][i]+t*t*e[i] for i in (0, 1)) for t in np.linspace(0, 1, n+1)[1:]]
        if len(o) > 2: P = Polygon(o).buffer(0); r = P if r is None else r.symmetric_difference(P)
    return r
