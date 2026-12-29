"""Les briques : une barre de fer plat qu'on plie, dont le bout s'étire, s'enroule ou s'aplatit, et les opérations sur les contours."""
import math
import numpy as np
from pathops import Path, PathOp, op

rad = math.radians


def U(*g):
    r = Path()
    for x in g: r = op(r, x, PathOp.UNION, fix_winding=True)
    return r
def moins(a, *b):
    for x in b: a = op(a, x, PathOp.DIFFERENCE, fix_winding=True)
    return a
def et(a, b): return op(a, b, PathOp.INTERSECTION, fix_winding=True)
def bouge(g, dx=0, dy=0, sx=1, sy=1): return g.transform(sx, 0, 0, sy, dx, dy)
def miroir(g, x=None): b = g.bounds; return bouge(g, b[0]+b[2] if x is None else 2*x, sx=-1)
def reflet(g, y=350): return bouge(g, 0, 2*y, 1, -1)
def demi_tour(g, cx=0, cy=350): return g.transform(-1, 0, 0, -1, 2*cx, 2*cy)
def tourne(g, a, cx=0, cy=0): c, s = math.cos(rad(a)), math.sin(rad(a)); return g.transform(c, s, -s, c, cx-c*cx+s*cy, cy-s*cx-c*cy)


def poly(*p):
    g = Path(); pen = g.getPen(); pen.moveTo(p[0]); [pen.lineTo(q) for q in p[1:]]; pen.closePath(); return U(g)
def boite(x0, y0, x1, y1): return poly((x0, y0), (x0, y1), (x1, y1), (x1, y0))
def disque(cx, cy, r):
    k = r*4/3*math.tan(math.pi/8); g = Path(); p = g.getPen(); p.moveTo((cx-r, cy))
    for a, b, c in (((-r, k), (-k, r), (0, r)), ((k, r), (r, k), (r, 0)), ((r, -k), (k, -r), (0, -r)), ((-k, -r), (-r, -k), (-r, 0))): p.curveTo(*[(cx+u, cy+v) for u, v in (a, b, c)])
    p.closePath(); return U(g)
def anneau(cx, cy, r, e): """r au milieu du fer, e son épaisseur"""; return moins(disque(cx, cy, r+e/2), disque(cx, cy, r-e/2))


# ---------------------------------------------------------------- une suite de points serrés devient quelques belles courbes
def _unit(v): return v/(np.hypot(*v) or 1)
def _cote(P, i, s):
    """la tangente en i, vue d'un seul côté"""
    a, b = P[i], P[i+s]
    if not 0 <= i+2*s < len(P): return _unit((b-a)*s)
    c = P[i+2*s]; h, k = np.hypot(*(b-a)), np.hypot(*(c-b)); return _unit(s*((b-a)*(2*h+k)/(h*(h+k))-(c-b)*h/(k*(h+k))) if h and k else (b-a)*s)
def _courbe(P, t0, t1, tol, prof=0): return [c for c, _ in _coupes(P, t0, t1, tol, prof)]
def _coupes(P, t0, t1, tol, prof=0):
    """une cubique (ou plusieurs) qui suit P, tangentes imposées : [(courbe, indice d'arrivée)]"""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; L = d[-1]; u = d/L; a, b = P[0], P[-1]
    for _ in range(12):
        B = np.array([(1-u)**3, 3*u*(1-u)**2, 3*u*u*(1-u), u**3]); A1, A2 = B[1][:, None]*t0, -B[2][:, None]*t1; R = P-(B[0]+B[1])[:, None]*a-(B[2]+B[3])[:, None]*b
        M = np.array([[(A1*A1).sum(), (A1*A2).sum()], [(A1*A2).sum(), (A2*A2).sum()]]); q = np.array([(A1*R).sum(), (A2*R).sum()]); k = np.linalg.solve(M, q) if abs(np.linalg.det(M)) > 1e-9 else np.array([L/3, L/3])
        if min(k) < L*.02: k = np.array([L/3, L/3])
        c1, c2 = a+k[0]*t0, b-k[1]*t1; X = B[0][:, None]*a+B[1][:, None]*c1+B[2][:, None]*c2+B[3][:, None]*b; e = np.hypot(*(X-P).T); i = int(e.argmax())
        if e[i] <= tol: return [((tuple(c1), tuple(c2), tuple(b)), len(P)-1)]
        d1 = 3*((1-u)**2)[:, None]*(c1-a)+6*(u*(1-u))[:, None]*(c2-c1)+3*(u*u)[:, None]*(b-c2); d2 = 6*(1-u)[:, None]*(c2-2*c1+a)+6*u[:, None]*(b-2*c2+c1)
        n = ((X-P)*d1).sum(1); m = (d1*d1).sum(1)+((X-P)*d2).sum(1); u = np.clip(u-np.where(np.abs(m) > 1e-9, n/np.where(m == 0, 1, m), 0), 0, 1); u[0], u[-1] = 0, 1
    i = min(max(i, 3), len(P)-4)
    if prof > 6 or len(P) < 9: return [((tuple(c1), tuple(c2), tuple(b)), len(P)-1)]
    t = _unit(_cote(P, i, 1)+_cote(P, i, -1)); return _coupes(P[:i+1], t0, t, tol, prof+1)+[(c, i+k) for c, k in _coupes(P[i:], t, t1, tol, prof+1)]
COURT = 20                                         # une courbe plus courte se fond dans sa voisine : l'arrondi la ferait plier
def _seule(P, t0, t1, tol): c = _courbe(P, t0, t1, tol, 99); return c if len(c) == 1 and _ecart(P, c[0]) <= tol else None
def _ecart(P, c):
    """la plus grande distance entre les points et la courbe"""
    t = np.linspace(0, 1, 160)[:, None]; a, b, e = map(np.array, c); X = (1-t)**3*P[0]+3*t*(1-t)**2*a+3*t*t*(1-t)*b+t**3*e; return np.sqrt(((P[:, None]-X[None])**2).sum(2).min(1).max())
def _fond(P, S, tol):
    """S = [(i, j, t0, t1, courbe)] : fond les morceaux trop courts quand la forme n'y perd rien"""
    lg = lambda i, j: np.hypot(*np.diff(P[i:j+1], axis=0).T).sum(); fini = False
    while not fini:
        fini = True; L = [lg(s[0], s[1]) for s in S]
        for k in sorted(range(len(S)), key=L.__getitem__):
            if L[k] >= COURT: break
            for m in sorted((m for m in (k-1, k) if 0 <= m < len(S)-1), key=lambda m: L[m]+L[m+1]):
                a, b = S[m], S[m+1]
                if a[4] is None or b[4] is None or a[3] @ b[2] < .9998: continue
                c = _seule(P[a[0]:b[1]+1], a[2], b[3], tol)
                if c: S[m:m+2] = [(a[0], b[1], a[2], b[3], c[0])]; fini = False; break
            if not fini: break
    return S
def lisse(P, noeuds, tol=.22):
    """[(arrivée,) ou (a, b, arrivée)] : droites et cubiques, un nœud à chaque extrême"""
    P = np.asarray(P, float); noeuds = sorted(set(noeuds) | {0, len(P)-1}); droit = {}
    for i, j in zip(noeuds, noeuds[1:]): c = _unit(P[j]-P[i]); q = P[i:j+1]-P[i]; droit[i, j] = c if np.abs(q[:, 0]*c[1]-q[:, 1]*c[0]).max() < .03 else None
    def tan(k):
        g = [x for x in noeuds if x < k]; d = [x for x in noeuds if x > k]; a = droit[g[-1], k] if g else None; b = droit[k, d[0]] if d else None
        if a is None and g: a = _cote(P, k, -1)
        if b is None and d: b = _cote(P, k, 1)
        if a is None: return b, b
        if b is None: return a, a
        if a @ b < math.cos(rad(9)): return a, b                      # un vrai angle reste un angle
        if droit[g[-1], k] is not None: return a, a
        if droit[k, d[0]] is not None: return b, b
        m = _unit(a+b); return m, m
    T = {k: tan(k) for k in noeuds}; S = []
    for i, j in zip(noeuds, noeuds[1:]):
        if droit[i, j] is not None: S.append((i, j, None, None, None)); continue
        dP = np.diff(P[i:j+1], axis=0); h = np.sign(np.where(np.abs(dP) < 1e-7, 0, dP)); c = {i, j}
        for ax in (0, 1):
            for k in np.nonzero(h[1:, ax]*h[:-1, ax] < 0)[0]:
                if 5 < k+1 < j-i-5: c.add(i+int(k)+1)
        c = sorted(c)
        for a, b in zip(c, c[1:]):
            def ex(k, s):
                if k in T: return T[k][s]
                t = _unit(_cote(P, k, 1)+_cote(P, k, -1)); return np.array([np.sign(t[0]), 0.]) if abs(t[0]) > abs(t[1]) else np.array([0., np.sign(t[1])])
            q = a; t = ex(a, 1)
            for c3, k in _coupes(P[a:b+1], t, ex(b, 0), tol): S.append((q, a+k, t, _unit(np.array(c3[2])-c3[1]), c3)); q, t = a+k, S[-1][3]
    return [(tuple(P[j]),) if c is None else c for _, j, _, _, c in _fond(P, S, 1.6*tol)]


class Fer:
    """L'axe de la barre, comme une tortue. av(l) : tout droit ; ax / ay : jusqu'à ce x / ce y ; arc(r, a) : pliée (a > 0 vers la gauche) ; vol(r0, r1, a) : enroulée, le rayon passe de r0 à r1."""
    PAS = 2.0
    def __init__(s, x, y, d): s.p, s.n, s.j, s.sens, s.droit = [(x, y, rad(d))], [0.], [0], 1, []
    x = property(lambda s: s.p[-1][0]); y = property(lambda s: s.p[-1][1]); d = property(lambda s: math.degrees(s.p[-1][2])); L = property(lambda s: s.n[-1])
    def copie(s): g = Fer(0, 0, 0); g.p, g.n, g.j, g.sens, g.droit = list(s.p), list(s.n), list(s.j), s.sens, list(s.droit); return g
    def _pas(s, ds, dt): x, y, t = s.p[-1]; m = t+dt/2; k = ds*(math.sin(dt/2)/(dt/2) if dt else 1); s.p.append((x+k*math.cos(m), y+k*math.sin(m), t+dt)); s.n.append(s.n[-1]+ds)
    def av(s, l):
        assert l > -1e-6, ('la barre recule', l)
        if l > 1e-6: n = max(4, math.ceil(l/s.PAS)); [s._pas(l/n, 0) for _ in range(n)]; s.j.append(len(s.p)-1)
        return s
    def ax(s, x): return s.av((x-s.x)/math.cos(s.p[-1][2]))
    def ay(s, y): return s.av((y-s.y)/math.sin(s.p[-1][2]))
    def vol(s, r0, r1, a):
        n = max(8, math.ceil(abs(rad(a))*max(r0, r1)/s.PAS)); da = rad(a)/n; [s._pas(abs(da)*r0*(r1/r0)**((i+.5)/n), da) for i in range(n)]; s.j.append(len(s.p)-1); return s
    def arc(s, r, a): return s.vol(r, r, a)
    def cale(s, x=None, y=None):
        """pousse toute la barre pour que son bout soit en (x, y)"""
        u, v = 0 if x is None else x-s.x, 0 if y is None else y-s.y; return s.pousse(u, v)
    def pousse(s, u, v): s.p = [(a+u, b+v, t) for a, b, t in s.p]; s.droit = [(a+u, b+v) for a, b in s.droit]; return s
    def haut(s): return max(p[1] for p in s.p)
    def bas(s): return min(p[1] for p in s.p)

    @staticmethod
    def largeur(sorte, u):
        """la largeur, de 0 au bout à 1 en pleine barre"""
        u = min(u, 1)
        if sorte == 'plat': return 1
        if sorte == 'pointe': return 1-(1-u)**1.9                                                    # un sabre
        if sorte == 'corne': return 1.08*math.sin(math.pi/2*u/.62)**.95 if u < .62 else 1.08-.48*((u-.62)/.38)**1.6      # part fin, gonfle, finit en pointe
        if sorte == 'corne1': return 1.08*math.sin(math.pi/2*u/.62)**.95 if u < .62 else 1.08-.08*((u-.62)/.38)**1.6
        if sorte == 'boule': return .46+.54*u*u*(3-2*u)+.10*math.exp(-(u/.045)**2)                    # une volute
        if sorte == 'patin': return .46+.54*u                                                        # un pied aplati
    def forge(s, e, debut='plat', fin='plat', l0=0, l1=0):
        L = s.L; G, D = [], []; w = lambda q: e*(s.largeur(debut, q/l0) if l0 else 1)*(s.largeur(fin, (L-q)/l1) if l1 else 1)
        N = set(s.j)
        for l, c, f in ((l0, debut, lambda v: v), (l1, fin, lambda v: L-v)):
            if l:
                for v in ([l, l*.62] if c.startswith('corne') else [l]):
                    if 0 < f(v) < L: N.add(int(np.abs(np.array(s.n)-f(v)).argmin()))
        N = sorted(N); N = [i for k, i in enumerate(N) if k == 0 or i == len(s.p)-1 or (i-N[k-1] > 3 and len(s.p)-1-i > 3)]
        for (x, y, t), q in zip(s.p, s.n):
            a = b = w(q)/2
            if fin == 'patin' and L-q < l1: a, b = (2*a-e/2, e/2) if s.sens > 0 else (e/2, 2*a-e/2)
            G.append((x-a*math.sin(t), y+a*math.cos(t))); D.append((x+b*math.sin(t), y-b*math.cos(t)))
        n = len(s.p)-1; g = Path(); pen = g.getPen(); pen.moveTo(G[0]); tr = lambda l: [pen.lineTo(q[0]) if len(q) == 1 else pen.curveTo(*q) for q in l]
        def bout(i, a, b):
            """le bout rond d'une volute : un demi-tour de A[i] à B[i]"""
            c = s.p[i]; r = math.dist(a, b)/2; t = c[2]+(0 if i else math.pi); k = 4/3*math.tan(math.pi/8)*r; X, Y = (math.cos(t), math.sin(t)), ((a[0]-c[0])/r, (a[1]-c[1])/r); P = lambda u, v: (c[0]+u*X[0]+v*Y[0], c[1]+u*X[1]+v*Y[1])
            pen.curveTo(P(k, r), P(r, k), P(r, 0)); pen.curveTo(P(r, -k), P(k, -r), P(0, -r))
        tr(lisse(G, N))
        if fin == 'boule': bout(n, G[-1], D[-1])
        elif math.dist(G[-1], D[-1]) > .01: pen.lineTo(D[-1])
        tr(lisse(D[::-1], [n-i for i in N]))
        if debut == 'boule': bout(0, D[0], G[0])
        pen.closePath(); return U(g)


def trait(x0, y0, x1, y1, e):
    """une barre toute droite, coupée net aux deux bouts"""
    d = math.atan2(y1-y0, x1-x0); s, c = math.sin(d)*e/2, math.cos(d)*e/2; return poly((x0-s, y0+c), (x1-s, y1+c), (x1+s, y1-c), (x0+s, y0-c))
def regle(f, but, a, b):
    """cherche le réglage qui donne la bonne cote"""
    fa = f(a)-but
    for _ in range(50):
        m = (a+b)/2; fm = f(m)-but
        if (fm > 0) == (fa > 0): a, fa = m, fm
        else: b = m
    return (a+b)/2


def bouche(g, aire=420):
    """remplit les vides trop petits pour se lire (avant de percer les rivets)"""
    r = Path(); r.fillType = g.fillType; A = [abs(c.area) for c in g.contours]
    for c, a in zip(g.contours, A):
        if a > aire: [getattr(r, dict(moveTo='moveTo', lineTo='lineTo', curveTo='cubicTo', qCurveTo='quadTo', closePath='close', endPath='close')[v])(*[t for q in p for t in q]) for v, p in c.segments]
    return U(r)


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
