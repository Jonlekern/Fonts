"""Du squelette au contour, aux trois positions du curseur, avec les mêmes points partout.

À chaque position on écrit vraiment la lettre (la réunion de tous les coups de plume). Puis on apparie les coins des trois contours :
chaque coin du repos sait où la plume l'emmène. Entre deux coins appariés, le bord est lisse partout : on y passe les mêmes courbes.
"""
import math
import numpy as np
from shapely.geometry import MultiPoint, Polygon
from shapely.ops import unary_union
from plume import PAS, DOSES, REPOS

TOL = 0.55             # l'écart toléré entre la courbe et le vrai bord
SOUCIS = []            # ce qui ne s'apparie pas : (glyphe, position du curseur, quoi)


def denses(par_dose, doses=DOSES):
    """par_dose : pour chaque torsion, la liste des Trace. Rend, pour chaque tracé, ses points serrés à chaque torsion."""
    out = []
    for a in range(len(par_dose[REPOS])):
        trs = [d[a] for d in par_dose]
        ref = trs[REPOS].pts
        assert len({len(t.pts) for t in trs}) == 1, 'un tracé change de nombre de points'
        n = [max(1, math.ceil(math.dist(ref[i], ref[i+1]) / PAS)) for i in range(len(ref) - 1)]
        pts = []
        for q, t in zip(doses, trs):
            P = [t.pts[0]]
            for i in range(len(ref) - 1):
                for j in range(1, n[i] + 1): P.append(t.pts[i] + (t.pts[i+1] - t.pts[i]) * j / n[i])
            pts.append(t.plie(np.array(P), q))
        out.append((pts, trs[REPOS].bec()))
    return out


def encre(tr, k):
    """La réunion des coups de plume à la position k."""
    f = []
    for pts, B in tr:
        P = pts[k]
        if len(B) == 1: f.append(Polygon(P).buffer(0)); continue          # une épine : sa forme telle quelle
        f += [MultiPoint(np.vstack([P[i] + B, P[i+1] + B])).convex_hull for i in range(len(P) - 1)]
    g = unary_union(f)
    g = g.buffer(0.7, join_style=2, mitre_limit=4).buffer(-1.4, join_style=2, mitre_limit=4).buffer(0.7, join_style=2, mitre_limit=4)          # ni fil blanc ni cheveu
    return unary_union([Polygon(_sans_cran(p.exterior), [_sans_cran(r) for r in p.interiors if Polygon(r).area > 25]).buffer(0) for p in getattr(g, 'geoms', [g])])


CRAN, ELAN = 16.0, 26.0


def _sans_cran(ring):
    """Là où deux coups de plume se rejoignent mal, il reste un petit cran : un coin d'un côté, un coin de l'autre, tout près.
    Si les deux bords se croisent, on les prolonge jusqu'à leur vrai coin. S'ils se suivent, on passe de l'un à l'autre en douceur."""
    X = np.array(ring.coords)[:-1]
    for _ in range(16):
        X = X[np.hypot(*(X - np.roll(X, 1, 0)).T) > 0.05]; n = len(X)
        d = np.hypot(*(np.roll(X, -1, 0) - X).T); s = np.r_[0, np.cumsum(d)]; L = s[-1]; F = np.vstack([X, X[:1]])
        if L < 160: return X
        lieu = lambda u: np.column_stack([np.interp(np.mod(u, L), s, F[:, 0]), np.interp(np.mod(u, L), s, F[:, 1])])
        A, B = X - lieu(s[:-1] - 3.0), lieu(s[:-1] + 3.0) - X
        t = np.degrees(np.arctan2(A[:, 0]*B[:, 1] - A[:, 1]*B[:, 0], (A*B).sum(1)))
        loin = lambda i, j: min(abs(s[i] - s[j]), L - abs(s[i] - s[j]))
        c = [i for i in np.flatnonzero(np.abs(t) > 22) if all(j == i or loin(i, j) >= 3.0 or (abs(t[j]), -j) < (abs(t[i]), -i) for j in np.flatnonzero(np.abs(t) > 22))]
        m = len(c); fait = False
        for k in range(m):
            g = [c[k]]
            while len(g) < min(5, m) and t[g[-1]] * t[c[(k + len(g)) % m]] < 0 and (s[c[(k + len(g)) % m]] - s[g[-1]]) % L < CRAN: g.append(c[(k + len(g)) % m])
            if len(g) < 2: continue
            a, b = s[g[0]], s[g[0]] + (s[g[-1]] - s[g[0]]) % L
            av, ap = (a - s[c[k - 1]]) % L or L, (s[c[(k + len(g)) % m]] - b) % L or L          # la place libre avant et après
            if min(av, ap) < 5.5: continue
            p, q = lieu(np.array([a - min(12, .9*av), a - .5])), lieu(np.array([b + .5, b + min(12, .9*ap)])); u, v = p[1] - p[0], q[1] - q[0]; u, v = u / math.hypot(*u), v / math.hypot(*v)
            det = u[0]*v[1] - u[1]*v[0]; neuf = None
            if abs(det) > .3:
                w = q[0] - p[1]; x = (w[0]*v[1] - w[1]*v[0]) / det; y = (w[0]*u[1] - w[1]*u[0]) / det
                if -min(20, .8*av) < x < 24 and -24 < y < min(20, .8*ap): neuf = (a + min(x, 0) - 1.6, b + max(y, 0) + 1.6, (p[1] + u*x)[None])
            if neuf is None and abs(sum(t[i] for i in g)) < 75:
                e0, e1 = min(ELAN, .85*av), min(ELAN, .85*ap); P = lieu(np.array([a - e0 - 2, a - e0, b + e1, b + e1 + 2])); h = math.dist(P[1], P[2]) / 3
                u, v = (P[1] - P[0]) / math.dist(P[0], P[1]), (P[3] - P[2]) / math.dist(P[2], P[3]); z = np.linspace(0, 1, 15)[:, None]
                neuf = (a - e0, b + e1, (1-z)**3*P[1] + 3*z*(1-z)**2*(P[1] + u*h) + 3*z*z*(1-z)*(P[2] - v*h) + z**3*P[2])
            if neuf is None: continue
            a, b, N = neuf; reste = [i for i in range(n) if (s[i] - b) % L < (a - b) % L]; reste.sort(key=lambda i: (s[i] - b) % L)
            Y = np.vstack([lieu(np.array([b])), X[reste], lieu(np.array([a])), N])
            if Polygon(Y).is_valid and abs(Polygon(Y).area - Polygon(X).area) < 260: X = Y; fait = True; break
        if not fait: return X
    return X


class Bord:
    """Un contour fermé, l'encre à droite (TrueType), avec ses coins."""
    def __init__(self, ring, trou):
        X = np.array(ring.coords)[:-1]
        if ring.is_ccw != trou: X = X[::-1]
        g = np.hypot(*(X - np.roll(X, 1, 0)).T) > 0.02; X = X[g]
        self.trou = trou; self.X = X; n = len(X)
        d = np.hypot(*(np.roll(X, -1, 0) - X).T); self.s = np.r_[0, np.cumsum(d)]; self.L = self.s[-1]
        self.F = np.vstack([X, X[:1]])
        # l'angle mesuré à 3 unités de part et d'autre : les facettes ne comptent pas, les vrais coins oui
        A = self.lieu(self.s[:-1] - 3.0) - X; B = self.lieu(self.s[:-1] + 3.0) - X
        self.tour = np.degrees(np.arctan2(-A[:, 0]*B[:, 1] + A[:, 1]*B[:, 0], -(A*B).sum(1)))
        c = [i for i in range(n) if abs(self.tour[i]) > 15]
        c = [i for i in c if not any(j != i and min(abs(self.s[i]-self.s[j]), self.L - abs(self.s[i]-self.s[j])) < 3.5 and (abs(self.tour[j]), -j) > (abs(self.tour[i]), -i) for j in c)]
        long = [i for i in range(n) if d[i] > 16]                         # un bord de plume : ses deux bouts comptent aussi
        for i in long:
            for j in (i, (i+1) % n):
                if all(min(abs(self.s[j]-self.s[m]), self.L - abs(self.s[j]-self.s[m])) > 3.5 for m in c): c.append(j)
        if len(c) < 3:                                                    # un contour tout rond : ses quatre points extrêmes servent de coins
            for i in (X[:, 0].argmin(), X[:, 1].argmax(), X[:, 0].argmax(), X[:, 1].argmin()):
                if all(min(abs(self.s[i]-self.s[m]), self.L - abs(self.s[i]-self.s[m])) > 3.5 for m in c): c.append(int(i))
        self.coins = sorted(c)

    def lieu(self, s):
        s = np.mod(s, self.L)
        return np.column_stack([np.interp(s, self.s, self.F[:, 0]), np.interp(s, self.s, self.F[:, 1])])


def bords(poly):
    out = []
    for p in getattr(poly, 'geoms', [poly]):
        if p.area < 60: continue
        out.append(Bord(p.exterior, False)); out += [Bord(r, True) for r in p.interiors if Polygon(r).area > 25]
    return out


def _aligne(a, pred, b):
    """Apparie les coins de a (déjà déplacés : pred) à ceux de b, dans l'ordre du contour. Rend les couples (i, j)."""
    na, nb = len(a.coins), len(b.coins)
    Q = b.X[b.coins]; C = np.hypot(pred[:, None, 0] - Q[None, :, 0], pred[:, None, 1] - Q[None, :, 1])
    ta, tb = a.tour[a.coins], b.tour[b.coins]
    C = C + 0.12 * np.abs(ta[:, None] - tb[None, :]); VIDE = 26.0
    best = None
    for f in np.argsort(C.ravel())[:3]:
        i0, j0 = divmod(int(f), nb)
        c = np.roll(np.roll(C, -i0, 0), -j0, 1)
        D = np.zeros((na + 1, nb + 1)); D[:, 0] = np.arange(na + 1) * VIDE; D[0] = np.arange(nb + 1) * VIDE; T = np.zeros((na + 1, nb + 1), int)
        for i in range(1, na + 1):
            for j in range(1, nb + 1):
                o = (D[i-1, j-1] + c[i-1, j-1], D[i-1, j] + VIDE, D[i, j-1] + VIDE); m = min(range(3), key=o.__getitem__); D[i, j] = o[m]; T[i, j] = m
        if best is None or D[na, nb] < best[0] - 1e-6:
            i, j, p = na, nb, []
            while i and j:
                if T[i, j] == 0: p.append(((i-1+i0) % na, (j-1+j0) % nb)); i -= 1; j -= 1
                elif T[i, j] == 1: i -= 1
                else: j -= 1
            best = (D[na, nb], p[::-1])
    return best[1]


def _monotone(cles, val, L):
    """Une fonction croissante de l'abscisse du repos vers celle d'un autre contour, qui boucle."""
    o = np.argsort(cles); x, y = np.array(cles)[o], np.array(val)[o]
    return x, np.r_[y[0], y[0] + np.cumsum(np.mod(np.diff(y), L))]


def apparier(tr, nom='?', K=range(len(DOSES))):
    """Pour chaque contour : les coupures (abscisse au repos), et leur abscisse à chaque position."""
    B = [bords(encre(tr, k)) for k in K]; ref = B[REPOS]
    pts = np.vstack([np.vstack([p[REPOS] + c for c in bec]) for p, bec in tr])
    dep = [np.vstack([np.vstack([p[k] + c for c in bec]) for p, bec in tr]) for k in K]
    def predit(X, k):
        d = ((X[:, None] - pts[None])**2).sum(2); i = d.argmin(1)
        return X + dep[k][i] - pts[i]
    for k in K:
        if len(B[k]) != len(ref): SOUCIS.append((nom, k, '%d contours au lieu de %d' % (len(B[k]), len(ref))))
    sortie = []
    for r in ref:
        P = [None] * len(B); ok = True
        cr = r.s[r.coins]
        for k in K:
            if k == REPOS: continue
            pred = predit(r.X[r.coins], k); ce = predit(r.X, k).mean(0)
            cand = [b for b in B[k] if b.trou == r.trou]
            if not cand: ok = False; break
            b = min(cand, key=lambda b: math.dist(b.X.mean(0), ce) + .3 * abs(b.L - r.L))
            cp = _aligne(r, pred, b)
            if len(cp) < 2: ok = False; break
            P[k] = [b, [(r.s[r.coins[i]], b.s[b.coins[j]]) for i, j in cp], {j for _, j in cp}]
        if not ok: SOUCIS.append((nom, -1, 'contour perdu en %s' % np.round(r.X.mean(0)))); continue
        coup = list(cr)
        for k in K:                                             # un coin qui n'existe qu'ailleurs coupe aussi le repos
            if k == REPOS: continue
            b, cp, pris = P[k]; x, y = _monotone([c[0] for c in cp], [c[1] for c in cp], b.L)
            for j, c in enumerate(b.coins):
                if j in pris: continue
                s = b.s[c]; s = s + b.L * math.ceil((y[0] - s) / b.L)
                coup.append(float(np.interp(s, np.r_[y, y[0] + b.L], np.r_[x, x[0] + r.L]) % r.L))
        coup = sorted(coup); net = [c for i, c in enumerate(coup) if i == 0 or c - coup[i-1] > 0.4]
        if len(net) > 1 and net[0] + r.L - net[-1] < 0.4: net.pop()
        A = {}
        for k in K:
            if k == REPOS: A[k] = np.array(net); continue
            b, cp, _ = P[k]; x, y = _monotone([c[0] for c in cp], [c[1] for c in cp], b.L)
            c = np.array(net); av = c < x[0] - 1e-9
            A[k] = np.interp(np.where(av, c + r.L, c), np.r_[x, x[0] + r.L], np.r_[y, y[0] + b.L]) - np.where(av, b.L, 0.0)
        sortie.append(([r if k == REPOS else P[k][0] for k in K], A))
    return sortie


# ---------------------------------------------------------------- les courbes
def _cubique(X, u, v):
    """La meilleure courbe de X[0] à X[-1], qui part vers u et arrive en venant de v. Rend les deux poignées et l'erreur."""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]; L = d[-1]
    if L < 0.5: return X[0] + (X[-1] - X[0]) / 3, X[0] + (X[-1] - X[0]) * 2 / 3, 0.0
    t = d / L
    for _ in range(4):
        b0, b1, b2, b3 = (1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3
        Rr = X - np.outer(b0 + b1, X[0]) - np.outer(b2 + b3, X[-1])
        A1, A2 = np.outer(b1, u), np.outer(b2, -v)
        a, b, c = (A1*A1).sum(), (A1*A2).sum(), (A2*A2).sum(); e, f = (A1*Rr).sum(), (A2*Rr).sum()
        det = a*c - b*b
        al, be = ((e*c - f*b) / det, (a*f - b*e) / det) if abs(det) > 1e-9 else (L/3, L/3)
        if not (0.05*L < al < 1.4*L and 0.05*L < be < 1.4*L): al = be = L/3
        P1, P2 = X[0] + al*u, X[-1] - be*v
        Y = np.outer(b0, X[0]) + np.outer(b1, P1) + np.outer(b2, P2) + np.outer(b3, X[-1])
        dY = 3*np.outer((1-t)**2, P1 - X[0]) + 6*np.outer(t*(1-t), P2 - P1) + 3*np.outer(t*t, X[-1] - P2)
        g = (dY*dY).sum(1); t = np.clip(t - ((Y - X)*dY).sum(1) / np.maximum(g, 1e-9), 0, 1); t[0], t[-1] = 0, 1
    return P1, P2, float(np.hypot(*(Y - X).T).max())


def _tan(X, i):
    n = len(X); w = max(1, min(2, n // 6))
    v = X[min(n-1, i+w)] - X[max(0, i-w)]
    if i == 0 and n > 2: v = 4*X[w] - 3*X[0] - X[min(n-1, 2*w)]
    elif i == n-1 and n > 2: v = 3*X[-1] - 4*X[-1-w] + X[max(0, n-1-2*w)]
    l = math.hypot(*v)
    return v / l if l > 1e-9 else np.array([1.0, 0.0])


def tracer(paires):
    """Chaque contour en segments : ('L', [fin à chaque position]) ou ('C', [(poignée, poignée, fin) à chaque position])."""
    out = []
    for bs, A in paires:
        K = range(len(bs)); segs = []; m = len(A[REPOS])
        for i in range(m):
            X = []
            for k in K:
                a = A[k][i]; b = A[k][i+1] if i + 1 < m else A[k][0] + bs[k].L
                n_ = max(8, int(max((A[z][i+1] if i+1 < m else A[z][0] + bs[z].L) - A[z][i] for z in K) / 2.5)) + 1
                X.append(bs[k].lieu(np.linspace(a, b, n_)))
            def droite(i, j):
                for Y in X:
                    p, d = Y[i], Y[j] - Y[i]; l = math.hypot(*d)
                    if l < 0.5: continue
                    if np.abs((Y[i:j+1, 0]-p[0])*d[1] - (Y[i:j+1, 1]-p[1])*d[0]).max() / l > 0.35: return False
                return True
            def fit(i, j):
                if droite(i, j): segs.append(('L', [Y[j] for Y in X])); return
                r = [_cubique(Y[i:j+1], _tan(Y, i), _tan(Y, j)) for Y in X] if j - i > 1 else None
                if r is None: segs.append(('L', [Y[j] for Y in X])); return
                if max(x[2] for x in r) < TOL or j - i < 5: segs.append(('C', [(x[0], x[1], Y[j]) for x, Y in zip(r, X)])); return
                c = (i + j) // 2; fit(i, c); fit(c, j)
            fit(0, len(X[0]) - 1)
        out.append(segs)
    return out


def glyphe(par_dose, nom='?'):
    """Un glyphe complet : le contour en segments, aux trois positions."""
    return tracer(apparier(denses(par_dose), nom))


def aplat(segs, k, n=12):
    """Le contour d'un glyphe à la position k (ou entre deux : k réel), en polygones : pour contrôler."""
    out = []
    a = int(math.floor(k)); f = k - a; M = lambda v: v[a] if f == 0 else (np.asarray(v[a])*(1-f) + np.asarray(v[a+1])*f)
    for c in segs:
        fin = lambda s: M(s[1]) if s[0] == 'L' else M([x[2] for x in s[1]])
        p = fin(c[-1]); pts = []
        for s in c:
            e = fin(s)
            if s[0] == 'L': pts.append(e)
            else:
                p1, p2 = M([x[0] for x in s[1]]), M([x[1] for x in s[1]]); t = np.linspace(0, 1, n + 1)[1:, None]
                pts += list((1-t)**3*p + 3*t*(1-t)**2*p1 + 3*t*t*(1-t)*p2 + t**3*e)
            p = e
        out.append(np.array(pts))
    return out
