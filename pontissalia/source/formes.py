"""Les briques : les contours en courbes, les opérations sur les contours, et le creux : l'encre arrondit les angles rentrants, jamais les angles sortants."""
import math, re
import numpy as np
from pathops import Path, PathOp, op

rad = math.radians


class Suite(list):
    """un départ, puis des courbes (a, b, arrivée)"""


def U(*g):
    r = Path()
    for x in g: r = op(r, x, PathOp.UNION, fix_winding=True)
    return r
def moins(a, *b):
    for x in b: a = op(a, x, PathOp.DIFFERENCE, fix_winding=True)
    return a
def et(a, b): return op(a, b, PathOp.INTERSECTION, fix_winding=True)
def bouge(g, dx=0, dy=0, sx=1, sy=1): return g.transform(sx, 0, 0, sy, dx, dy)
def miroir(g): b = g.bounds; return bouge(g, b[0]+b[2], sx=-1)
def demi_tour(g, cx, cy): return g.transform(-1, 0, 0, -1, 2*cx, 2*cy)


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
        else: va(x)
    pen.closePath(); return U(g)
def boite(x0, y0, x1, y1): return poly((x0, y0), (x0, y1), (x1, y1), (x1, y0))


def arc(cx, cy, r, a0, a1):
    """un arc de cercle, coupé à chaque quart pour garder un point aux extrêmes"""
    pas = [a0]; s = 1 if a1 > a0 else -1
    q = math.floor(a0/90+1e-9)*90+90 if s > 0 else math.ceil(a0/90-1e-9)*90-90
    while (a1-q)*s > 1e-6: pas.append(q); q += 90*s
    pas.append(a1); p = lambda a: (cx+r*math.cos(rad(a)), cy+r*math.sin(rad(a))); out = Suite([p(a0)])
    for a, b in zip(pas, pas[1:]):
        k = 4/3*math.tan(rad(b-a)/4)*r; A, B = p(a), p(b)
        out.append(((A[0]-k*math.sin(rad(a)), A[1]+k*math.cos(rad(a))), (B[0]+k*math.sin(rad(b)), B[1]-k*math.cos(rad(b))), B))
    return out
def disque(cx, cy, r): return poly(arc(cx, cy, r, 180, -180))
def anneau(cx, cy, r, e): return moins(disque(cx, cy, r+e), disque(cx, cy, r-e))


K = .7                                              # les lettres se dessinent sur 1000 de haut, la capitale fait 700
def D(t):
    """un contour écrit « M x y L x y C … Z », sur 1000 de haut"""
    m = re.findall(r'[MLCZ]|-?\d+\.?\d*(?:e-?\d+)?', t); g = Path(); pen = g.getPen(); i = 0; c = 'M'
    while i < len(m):
        if m[i] in 'MLCZ': c = m[i]; i += 1
        if c == 'Z': pen.closePath(); continue
        n = 6 if c == 'C' else 2; v = [float(x)*K for x in m[i:i+n]]; i += n; p = list(zip(v[::2], v[1::2]))
        {'M': pen.moveTo, 'L': pen.lineTo, 'C': pen.curveTo}[c](*p)
    return U(g)
def bloc(x0, y0, x1, y1): return boite(x0*K, y0*K, x1*K, y1*K)
def fente(x0, x1, y0, y1):
    """une fente à bouts ronds, comme dans la double barre"""
    r = (y1-y0)/2*K; y = (y0+y1)/2*K; return poly(arc(x0*K+r, y, r, 270, 90), arc(x1*K-r, y, r, 90, -90))
def voile(x0, x1, y0, y1, sens=1):
    """la fente ouverte à droite : pointue à gauche, comme une petite voile ; sens -1 : la voile retournée"""
    e = y1-y0; a, b = (y0, y1) if sens > 0 else (y1, y0); e *= sens
    return D(f'M {x1} {a} L {x0} {a} C {x0+6} {a+.6*e} {x0+44} {b} {x0+104} {b} L {x1} {b} Z')
def sur(bez, y):
    """le x d'une courbe (quatre points) à la hauteur y, quand elle ne fait que monter ou descendre"""
    f = lambda t, i: (1-t)**3*bez[0][i]+3*(1-t)**2*t*bez[1][i]+3*(1-t)*t*t*bez[2][i]+t**3*bez[3][i]
    lo, hi = 0., 1.; s = 1 if bez[3][1] > bez[0][1] else -1
    for _ in range(50):
        t = (lo+hi)/2
        if (f(t, 1)-y)*s < 0: lo = t
        else: hi = t
    return f(lo, 0)


def _cubes(c):
    """un contour en cubiques : [(p0, p1, p2, p3)…]"""
    o = []; d = a = None; t = lambda p, q, k: (p[0]+(q[0]-p[0])*k, p[1]+(q[1]-p[1])*k)
    for v, p in c:
        if v == 'moveTo': d = a = p[0]
        elif v == 'lineTo':
            if math.dist(a, p[0]) > .05: o.append((a, t(a, p[0], 1/3), t(a, p[0], 2/3), p[0])); a = p[0]
        elif v == 'curveTo': o.append((a, *p)); a = p[-1]
        elif v == 'qCurveTo':
            q = list(p)
            for i in range(len(q)-1): e = q[i+1] if i == len(q)-2 else t(q[i], q[i+1], .5); o.append((a, t(a, q[i], 2/3), t(e, q[i], 2/3), e)); a = e
    if d and math.dist(a, d) > .05: o.append((a, t(a, d, 1/3), t(a, d, 2/3), d))
    return [s for s in o if math.dist(s[0], s[3]) > .05]
def _coupe(s, t):
    """une cubique coupée en deux"""
    m = lambda p, q: (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t); a, b, c = m(s[0], s[1]), m(s[1], s[2]), m(s[2], s[3]); d, e = m(a, b), m(b, c); f = m(d, e); return (s[0], a, d, f), (f, e, c, s[3])
def _long(s, n=24):
    f = lambda t: tuple((1-t)**3*s[0][i]+3*(1-t)**2*t*s[1][i]+3*(1-t)*t*t*s[2][i]+t**3*s[3][i] for i in (0, 1)); P = [f(i/n) for i in range(n+1)]; L = [0]
    for p, q in zip(P, P[1:]): L.append(L[-1]+math.dist(p, q))
    return L
def _a(s, l):
    """le t d'une cubique à la longueur l depuis le départ"""
    L = _long(s)
    for i in range(1, len(L)):
        if L[i] >= l: return (i-1+(l-L[i-1])/max(1e-9, L[i]-L[i-1]))/(len(L)-1)
    return 1.
def _dir(s, bout):
    P = s if bout == 0 else s[::-1]
    for q in P[1:]:
        if math.dist(P[0], q) > .02: u = (q[0]-P[0][0], q[1]-P[0][1]); n = math.hypot(*u); return (u[0]/n, u[1]/n) if bout == 0 else (-u[0]/n, -u[1]/n)
def _droite(s):
    (a, b), (c, d) = s[0], s[3]; l = math.dist(s[0], s[3]) or 1; return all(abs((c-a)*(y-b)-(d-b)*(x-a))/l < .05 for x, y in s[1:3])
def creux(g, r, seuil=14):
    """l'encre remplit les angles rentrants : chaque coin creux devient une petite courbe"""
    if not r: return g
    g = U(g); g.simplify(fix_winding=True, keep_starting_points=False, clockwise=True); o = Path(); pen = o.getPen()
    for c in segments(g):
        S = _cubes(c); n = len(S)
        if n < 2: continue
        L = [_long(s)[-1] for s in S]; deb, fin, arr = [0.]*n, [0.]*n, {}
        for i in range(n):
            j = (i+1) % n; u, v = _dir(S[i], 1), _dir(S[j], 0); cr = u[0]*v[1]-u[1]*v[0]; th = math.atan2(cr, u[0]*v[0]+u[1]*v[1])
            if th > rad(seuil): l = min(r*math.tan(min(th, rad(150))/2), 2.2*r, .46*L[i], .46*L[j]); fin[i] = l; deb[j] = l; arr[i] = th
        T = []
        for i, s in enumerate(S):
            a = _a(s, deb[i]) if deb[i] else 0.; b = _a(s, L[i]-fin[i]) if fin[i] else 1.
            if b < 1: s = _coupe(s, b)[0]
            if a > 0: s = _coupe(s, a/b)[1]
            T.append(s)
        pen.moveTo(T[0][0])
        for i, s in enumerate(T):
            pen.lineTo(s[3]) if _droite(s) else pen.curveTo(*s[1:])
            if i in arr:
                q = T[(i+1) % n]; u, v = _dir(s, 1), _dir(q, 0); th = max(.1, math.atan2(u[0]*v[1]-u[1]*v[0], u[0]*v[0]+u[1]*v[1])); k = 4/3*math.tan(th/4)*math.dist(s[3], q[0])/(2*math.sin(th/2)); pen.curveTo((s[3][0]+k*u[0], s[3][1]+k*u[1]), (q[0][0]-k*v[0], q[0][1]-k*v[1]), q[0])
        pen.closePath()
    return o


class Ruban:
    """L'axe du ruban, comme une tortue : tout droit ou au compas, toujours sans angle.
    ax / ay : avance jusqu'à ce x / ce y ; to(r, a) : tourne de a degrés (plus = à gauche) ; ici(nom) : une marque."""
    def __init__(s, x, y, d): s.x, s.y, s.d, s.l, s.m = x, y, d, [], {}
    def av(s, l):
        assert l > -1e-6, ('le ruban recule', l)
        if l > 1e-6: q = (s.x+l*math.cos(rad(s.d)), s.y+l*math.sin(rad(s.d))); s.l.append(('L', (s.x, s.y), q, s.d)); s.x, s.y = q
        return s
    def ax(s, x): return s.av((x-s.x)/math.cos(rad(s.d)))
    def ay(s, y): return s.av((y-s.y)/math.sin(rad(s.d)))
    def to(s, r, a):
        g = 1 if a > 0 else -1; k = s.d+90*g; c = (s.x+r*math.cos(rad(k)), s.y+r*math.sin(rad(k))); a0 = k-180
        s.l.append(('A', c, r, a0, a0+a)); s.x, s.y = c[0]+r*math.cos(rad(a0+a)), c[1]+r*math.sin(rad(a0+a)); s.d += a; return s
    def ici(s, n): s.m[n] = len(s.l); return s
    def cale(s, x, y):
        """pousse tout le ruban pour que son bout actuel soit en (x, y)"""
        u, v = x-s.x, y-s.y; t = lambda p: (p[0]+u, p[1]+v)
        s.l = [('L', t(i[1]), t(i[2]), i[3]) if i[0] == 'L' else ('A', t(i[1]), *i[2:]) for i in s.l]; s.x, s.y = x, y; return s

    def _bord(s, l, e):
        """le bord du ruban, à e sur la gauche de l'axe"""
        o = []
        for i in l:
            if i[0] == 'L': n = (-math.sin(rad(i[3]))*e, math.cos(rad(i[3]))*e); o += [(i[1][0]+n[0], i[1][1]+n[1]), (i[2][0]+n[0], i[2][1]+n[1])]
            else: _, c, r, a0, a1 = i; o.append(arc(c[0], c[1], r-e if a1 > a0 else r+e, a0, a1))
        return o
    def plein(s, e, de=None, a=None):
        l = s.l[s.m[de] if de else 0:s.m[a] if a else None]; g = s._bord(l, e); d = s._bord([('L', i[2], i[1], i[3]+180) if i[0] == 'L' else ('A', i[1], i[2], i[4], i[3]) for i in reversed(l)], e)
        return poly(*g, *d)
    def fente(s, e, de=None, a=None):
        """le ruban élargi, morceau par morceau : ce qu'il efface dans ce qui passe dessous"""
        r = []
        for i in s.l[s.m[de] if de else 0:s.m[a] if a else None]:
            t = Ruban(0, 0, 0)
            if i[0] == 'L' or i[2]-e > .5: t.l = [i]; r.append(t.plein(e))
            else: _, c, q, a0, a1 = i; r.append(poly(c, arc(c[0], c[1], q+e, a0, a1)))
        return U(*r)


def trait(x0, y0, x1, y1, e):
    """un ruban tout droit, coupé net aux deux bouts"""
    d = math.degrees(math.atan2(y1-y0, x1-x0)); return Ruban(x0, y0, d).av(math.hypot(x1-x0, y1-y0)).plein(e)


def segments(g):
    """[(verbe, points)…] par contour, pour écrire ou mesurer"""
    return [[(v, p) for v, p in c.segments] for c in g.contours]
def chemin(g):
    """le dessin en SVG"""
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
