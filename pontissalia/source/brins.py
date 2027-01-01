"""Les outils de l'herbier : feuilles, tiges, fleurs. Une plante est une pile de formes : ce qu'on pose dessus coupe ce qui est dessous, avec un filet de papier."""
import math
from pathops import FillType, PathOp, op, union as _union
from formes import Path, Suite, bouge, boite, creux, disque, et, moins, plat, poly, rad

FILET = 9                                                                 # le papier entre deux formes qui se croisent


def union(G):
    o = Path()
    if G: _union(G, o.getPen())
    return o
def sans_miettes(g, seuil):
    """jette les éclats d'encre, et bouche les trous de papier minuscules, qui tournent dans l'autre sens"""
    C = list(g.contours); A = [c.area if c.clockwise else -c.area for c in C]; sens = 1 if max(A, key=abs, default=1) > 0 else -1; o = Path(); pen = o.getPen()
    for c, a in zip(C, A):
        if abs(a) >= (seuil if a*sens > 0 else seuil/4): c.draw(pen)
    return o
def _recule(M, ecart):
    """parmi des morceaux trop proches, ce que le plus petit doit rendre pour laisser l'écart voulu"""
    from shapely.strtree import STRtree
    M = sorted(M, key=lambda m: m.area); T = STRtree(M); R = []
    for i, a in enumerate(M):
        for j in T.query(a.buffer(ecart)):
            if j <= i or (d := a.distance(M[j])) > ecart-.4: continue
            b = M[j].intersection(a.buffer(ecart+2)); R.append(b.buffer(ecart).difference(b.buffer(min(.2, max(.02, d/2)))).intersection(a.buffer(.8)))
    return R
def _chemin(R, Z):
    from shapely.ops import unary_union
    o = Path(); pen = o.getPen(); u = unary_union(R).simplify(.06); o.fillType = FillType.EVEN_ODD
    for m in getattr(u, 'geoms', [u]):
        if m.geom_type == 'Polygon':
            for c in (m.exterior, *m.interiors): k = [(x*Z, y*Z) for x, y in c.coords[:-1]]; pen.moveTo(k[0]); [pen.lineTo(e) for e in k[1:]]; pen.closePath()
    return o
def _cols(P, r=.25):
    """les points où une forme se pince presque à rien"""
    L = lambda q: [m for m in getattr(q, 'geoms', [q]) if m.geom_type == 'Polygon' and not m.is_empty]; o = P.buffer(-r, quad_segs=4).buffer(r+.02, quad_segs=4); K = L(o); R = []
    for s in L(P.difference(o)):
        z = s.buffer(.15)
        if sum(len(L(k.intersection(z))) for k in K if k.intersects(z)) > 1: R.append(s.representative_point())
    return R
def _cheveux(P, r=.12):
    """ce qui est plus fin qu'un cheveu"""
    d = P.buffer(-r, join_style=2).buffer(r, join_style=2); d = P.difference(d); return [k.buffer(.07, join_style=2) for k in getattr(d, 'geoms', [d]) if k.geom_type == 'Polygon' and k.area > .003 and k.length > 1.9]
def aere(g, ecart=4.2, Z=16., miette=110.):
    """deux brins trop près l'un de l'autre : le plus petit recule, jusqu'à laisser un vrai filet de papier. Pareil pour deux fentes, qui laissent un vrai trait d'encre."""
    from shapely.geometry import box
    L = lambda q: [m for m in getattr(q, 'geoms', [q]) if m.geom_type == 'Polygon']; grand = lambda g: bouge(g, 0, 0, Z, Z); petit = lambda g: bouge(sans_miettes(g, miette*Z*Z), 0, 0, 1/Z, 1/Z)
    hors = lambda q: box(q.bounds[0]-50, q.bounds[1]-50, q.bounds[2]+50, q.bounds[3]+50).difference(q)
    for _ in range(3):
        R = _recule(L(plat(g)), ecart)
        if R: g = petit(moins(grand(g), _chemin(R, Z)))
        S = _recule(L(hors(plat(g))), ecart)
        if S: g = petit(op(grand(g), _chemin(S, Z), PathOp.UNION, fix_winding=True))
        if not R and not S: break
    q = plat(g)
    C = [c.buffer(1.5, quad_segs=5) for c in _cols(q)+_cols(hors(q)) if c.y > 2]+_cheveux(hors(q))             # une forme qui se touche elle-même : un vrai petit pont ; une fissure : bouchée
    if C: g = petit(op(grand(g), _chemin(C, Z), PathOp.UNION, fix_winding=True))
    C = [k for k in _cheveux(plat(g)) if k.bounds[1] > 1]; return petit(moins(grand(g), _chemin(C, Z))) if C else g    # un poil d'encre : coupé
def v(a, b): return (b[0]-a[0], b[1]-a[1])
def unite(u): l = math.hypot(*u) or 1; return (u[0]/l, u[1]/l)
def p(a, u, k): return (a[0]+u[0]*k, a[1]+u[1]*k)
def tourne(u, a): c, s = math.cos(rad(a)), math.sin(rad(a)); return (u[0]*c-u[1]*s, u[0]*s+u[1]*c)
def vers(a): return (math.cos(rad(a)), math.sin(rad(a)))
def mi(a, b, k): return (a[0]+(b[0]-a[0])*k, a[1]+(b[1]-a[1])*k)


# ——— les contours ———
def _bez(s, t): a, b, c, d = s; u = 1-t; return tuple(u**3*a[i]+3*u*u*t*b[i]+3*u*t*t*c[i]+t**3*d[i] for i in (0, 1))
def _tan(s, t): a, b, c, d = s; u = 1-t; return unite(tuple(u*u*(b[i]-a[i])+2*u*t*(c[i]-b[i])+t*t*(d[i]-c[i]) for i in (0, 1)))
def _bout(s, t0, t1):
    """le morceau de la courbe s entre t0 et t1"""
    d = lambda t: tuple(3*((1-t)**2*(s[1][i]-s[0][i])+2*(1-t)*t*(s[2][i]-s[1][i])+t*t*(s[3][i]-s[2][i])) for i in (0, 1)); k = (t1-t0)/3; a, b = _bez(s, t0), _bez(s, t1); return (a, p(a, d(t0), k), p(b, d(t1), -k), b)
def _retour(S): return [s[::-1] for s in S[::-1]]
def contour(S):
    """des morceaux bout à bout : (a, b) pour une droite, (a, b, c, d) pour une courbe"""
    o = [S[0][0]]
    for s in S: o.append(Suite([s[0], (s[1], s[2], s[3])]) if len(s) == 4 else s[1])
    return poly(*o)


class Axe:
    """la ligne du milieu d'une feuille, de r à t, courbée de c ; et ses deux bords quand la feuille est large de W"""
    def __init__(s, r, t, c=0., W=0., pied=10, haut=0.):
        L = math.dist(r, t); u = unite(v(r, t)); q = p(p(r, u, L/2), (-u[1], u[0]), c*L); s.r, s.q, s.t, s.L, s.u = r, q, t, L, u
        m = p((.25*r[0]+.5*q[0]+.25*t[0], .25*r[1]+.5*q[1]+.25*t[1]), u, haut*L); N = (-u[1], u[0]); d0, d1 = unite(v(r, q)), unite(v(q, t)); n0 = (-d0[1], d0[0]); s.bords = []
        for g in (1, -1): A, M = p(r, n0, g*pied/2), p(m, N, g*W/2); s.bords.append([(A, p(p(A, d0, .16*L), n0, g*.24*W), p(M, u, -.25*L), M), (M, p(M, u, .24*L), p(p(t, d1, -.16*L), n0, g*.17*W), t)])
    def pt(s, k): a, b, c = (1-k)**2, 2*(1-k)*k, k*k; return (a*s.r[0]+b*s.q[0]+c*s.t[0], a*s.r[1]+b*s.q[1]+c*s.t[1])
    def dir(s, k): return unite(tuple((1-k)*(s.q[i]-s.r[i])+k*(s.t[i]-s.q[i]) for i in (0, 1)))
    def bord(s, g, k): S = s.bords[0 if g > 0 else 1]; i = 0 if k < .5 else 1; return _bez(S[i], 2*k-i), _tan(S[i], 2*k-i)


class Coeur(Axe):
    """une feuille en cœur : le bord part du creux, remonte en lobe et file vers la pointe"""
    def __init__(s, r, t, c=0., W=0., lobe=.20):
        Axe.__init__(s, r, t, c, W, 2, 0.); N = (-s.u[1], s.u[0]); q = lambda x, y: p(p(r, s.u, y*s.L), N, x*W/2); d1 = s.dir(1); m = s.pt(.34); M = lambda g: p(m, N, g*W/2)
        s.bords = [[(q(0, .05), q(g*.18, -lobe*1.25), p(M(g), s.u, -.42*s.L), M(g)), (M(g), p(M(g), s.u, .26*s.L), p(p(t, d1, -.24*s.L), N, g*.10*W), t)] for g in (1, -1)]
def feuille(r, t, W, c=0., pied=10, haut=0.):
    a = Axe(r, t, c, W, pied, haut); return contour(a.bords[0]+_retour(a.bords[1]))
def dentee(r, t, W, c=0., n=7, prof=10, haut=-.06, pied=10, rond=False, de=.10, a=.90, x=None):
    """une feuille à dents ; rond : des festons"""
    x = x or Axe(r, t, c, W, pied, haut); C = []
    for g in (1, -1):
        K = [de+(a-de)*i/n for i in range(n+1)]; S = [_bout(x.bords[0 if g > 0 else 1][0], 0, 2*K[0])]; creux_ = []
        for k in K: E, T = x.bord(g, k); N = (-g*T[1], g*T[0]); creux_.append((p(E, N, -min(prof*(.35+.65*math.sin(math.pi*min(1, k*1.1))), .45*math.dist(E, x.pt(k)))), T, N))
        S.append((S[0][3], creux_[0][0]))
        for i in range(n):
            (A, T0, N0), (B, T1, N1) = creux_[i], creux_[i+1]; l = math.dist(A, B); f = prof*(.5+.5*math.sin(math.pi*min(1, K[i]*1.1)))
            if rond: S.append((A, p(p(A, N0, 1.15*f), T0, .12*l), p(p(B, N1, 1.15*f), T1, -.02*l), B))
            else: P = p(p(B, N1, 1.0*f), T1, .34*l); S += [(A, p(p(A, N0, .95*f), T0, .25*l), p(P, T1, -.45*l), P), (P, B)]
        S.append((creux_[-1][0], p(creux_[-1][0], creux_[-1][1], .3*math.dist(creux_[-1][0], t)), p(t, unite(v(t, creux_[-1][0])), .3*math.dist(creux_[-1][0], t)), t)); C.append(S)
    return contour(C[0]+_retour(C[1]))
def tige(P, w, rond=False):
    """un trait qui passe par les points P, avec l'épaisseur w en chaque point"""
    n = len(P); T = [unite(v(P[max(0, i-1)], P[min(n-1, i+1)])) for i in range(n)]; B = []
    for g in (1, -1):
        Q = [p(P[i], (-T[i][1], T[i][0]), g*w[i]/2) for i in range(n)]; B.append([(Q[i], p(Q[i], T[i], math.dist(Q[i], Q[i+1])/3), p(Q[i+1], T[i+1], -math.dist(Q[i], Q[i+1])/3), Q[i+1]) for i in range(n-1)])
    b = contour(B[0]+[(B[0][-1][3], B[1][-1][3])]+_retour(B[1])); return union([b, disque(*P[0], w[0]/2), disque(*P[-1], w[-1]/2)]) if rond else b
def nervure(x, e=12, de=.14, a=.80): return tige([x.pt(de), x.pt((de+a)/2), x.pt(a)], [e*1.15, e, e*.35], rond=True)
def cotes(x, n=4, e=8, de=.20, a=.64, fin=.80, file=.17, ecart=8):
    """les nervures des deux côtés : des fentes qui partent du milieu et filent vers la pointe"""
    o = []
    for i in range(n):
        k = de+(a-de)*i/max(1, n-1)
        for g in (1, -1):
            m = x.pt(k); E = x.bord(g, min(.93, k+file))[0]; u = unite(v(m, E)); m = p(m, u, ecart+e/2); B = mi(x.pt(k), E, fin)
            if math.dist(m, B) < 2.2*e: continue
            M = p(mi(m, B, .5), x.dir(k), -.06*math.dist(m, B)); o.append(tige([m, M, B], [e*.8, e, e*.45], rond=True))
    return o
def boule(x, y, r, a):
    """un bouton plein, avec une fente en croissant du côté de la lumière ; a : où il regarde"""
    c, d = vers(a); return moins(disque(x, y, r), moins(disque(x+.06*r*c, y+.06*r*d, .68*r), disque(x-.24*r*c, y-.24*r*d, .62*r)))
def oeuf(c, rx, ry, a=90, k=0.):
    """un ovale debout sur l'angle a ; k > 0 : plus ventru vers le bas"""
    u = vers(a); n = (u[1], -u[0]); f = lambda x, y: (c[0]+n[0]*x*rx+u[0]*y*ry, c[1]+n[1]*x*rx+u[1]*y*ry)
    return contour([(f(-1, -k), f(-1, .55-k*.6), f(-.55, 1), f(0, 1)), (f(0, 1), f(.55, 1), f(1, .55-k*.6), f(1, -k)), (f(1, -k), f(1, -.55-k*.45), f(.55, -1), f(0, -1)), (f(0, -1), f(-.55, -1), f(-1, -.55-k*.45), f(-1, -k))])


class Plante:
    """X : du dessin du livre (y vers le bas) vers la lettre (y vers le haut, le sol à 0, 1000 de haut)"""
    miette = 110                                                          # un éclat d'encre plus petit que ça est jeté
    Z = 16                                                                # les découpes se font en grand, une seule fois par forme : les courbes restent des courbes
    def __init__(s, x0, haut, sol): s.k = 1000/(sol-haut); s.X = lambda x, y: ((x-x0)*s.k, (sol-y)*s.k); s.L = []
    def pose(s, f, halo=None, fentes=()): s.L.append((f, halo, list(fentes))); return s
    def perce(s, f): s.L.append((None, f, [])); return s
    def fini(s):
        z = lambda g: bouge(g, 0, 0, s.Z, s.Z); o = []
        for i, (f, _, t) in enumerate(s.L):
            if f is None: continue
            b = f.bounds; c = [h for _, h, _ in s.L[i+1:] if h is not None and h.bounds[0] < b[2] and h.bounds[2] > b[0] and h.bounds[1] < b[3] and h.bounds[3] > b[1]]; g = z(f)
            if t or c: g = moins(g, union([z(h) for h in t+c]))
            o.append(g)
        return aere(bouge(creux(sans_miettes(et(union(o), boite(-9e4, 0, 9e4, 9e4)), s.miette*s.Z**2), 5*s.Z), 0, 0, 1/s.Z, 1/s.Z), miette=s.miette)
    def tige(s, P, w, h=0, fentes=()): P = [s.X(*q) for q in P]; return s.pose(tige(P, w), tige(P, [i+2*h for i in w]) if h else None, fentes)
    def feuille(s, r, t, W, c=0., e=12, pied=10, haut=0., h=FILET, n=0, ec=8, a=.80, dents=0, prof=10, rond=False, de=.14):
        """r, t dans le dessin du livre ; n : nervures de chaque côté ; dents : dents de chaque côté"""
        r, t = s.X(*r), s.X(*t); u = unite(v(r, t)); f = (lambda r, t, W, pied: dentee(r, t, W, c, dents, prof, haut, pied, rond)) if dents else (lambda r, t, W, pied: feuille(r, t, W, c, pied, haut)); x = Axe(r, t, c, W-(1.2*prof if dents else 0), pied, haut)
        return s.pose(f(r, t, W, pied), feuille(p(r, u, 6), p(t, u, 2*h), W+2*h, c, pied+h, haut) if h else None, ([nervure(x, e, de, a)] if e else [])+(cotes(x, n, ec) if n else []))
    def boule(s, x, y, r, a): x, y = s.X(x, y); return s.pose(boule(x, y, r, a), disque(x, y, r+6))
    def fleurette(s, x, y, r, n=5, a=90, coeur=.24, h=3):
        c = s.X(x, y); return s.pose(union([disque(*p(c, vers(a+360*i/n), .62*r), .46*r if n == 5 else 1.9*r/n) for i in range(n)]+[disque(*c, .5*r)]), disque(*c, 1.08*r+h) if h else None, (disque(*c, coeur*r),) if coeur else ())
    def rayons(s, hub, bouts, e=8, k=.62, m=.42):
        """les rayons d'une ombelle, du centre vers chaque bout"""
        for b in bouts: s.tige([hub, (hub[0]+k*(b[0]-hub[0]), hub[1]+m*(b[1]-hub[1])), b], [e+2, e, e-1])
    def cone(s, a, b, W, n=5, c=0., h=7):
        """un épi d'écailles qui se recouvrent comme des tuiles, du haut a au bout b"""
        x = Axe(s.X(*a), s.X(*b), c); pas = .84*x.L/n
        for i in range(n-1, -1, -1):
            k = .02+.84*i/(n-1); m = x.pt(k); u = x.dir(k); w = W*(.62+.38*math.sin(math.pi*(.25+.62*i/(n-1)))); l = 1.75*pas
            for g in (1, -1): z = tourne(u, 30*g); t = p(m, z, l); s.pose(feuille(m, t, .60*w, .10*g, .2*w, .04), feuille(p(m, z, -3), p(m, z, l+1.5*h), .60*w+2*h, .10*g, .2*w+2*h, .04))
            s.pose(feuille(m, p(m, u, .92*l), .40*w, 0, .16*w, .04), feuille(p(m, u, -3), p(m, u, .92*l+1.5*h), .40*w+2*h, 0, .16*w+2*h, .04))
    def grappe(s, x, y, r, a, n=7, o=170, w=.30):
        """un bouquet de graines en éventail autour de l'angle a"""
        c = s.X(x, y); s.pose(Path(), disque(*p(c, vers(a), .25*r), .9*r))
        for i in range(n): u = vers(a-o/2+o*i/(n-1)); s.pose(feuille(p(c, u, .20*r), p(c, u, r*(1 if i % 2 else .92)), w*r, 0, .12*r, .10))
        s.pose(disque(*c, .20*r))
    def patte(s, a, b, W, n=5, o=100, l=.55, h=5.5, e=10):
        """une feuille en doigts, de la tige a vers b"""
        A, B = s.X(*a), s.X(*b); u = unite(v(A, B)); d = math.dist(A, B); m = p(A, u, (1-l)*d); s.pose(tige([A, mi(A, m, .5), p(m, u, .15*d)], [e, e, e+2]))
        for i in sorted(range(n), key=lambda i: -abs(i-(n-1)/2)): w = tourne(u, -o/2+o*i/(n-1)); z = 1-.28*abs(2*i/(n-1)-1); t = p(m, w, l*d*z); s.pose(feuille(m, t, W, 0, 8, .14), feuille(p(m, w, 10), p(t, w, 1.6*h), W+2*h, 0, 8, .14))
    def capitule(s, x, y, r, a, n=5, o=116):
        """une petite fleur serrée : une coupe d'écailles et ses fleurons"""
        c = s.X(x, y); u = vers(a); b = p(c, u, -.55*r); s.pose(Path(), disque(*p(c, u, .12*r), 1.18*r+5))
        for i in sorted(range(n), key=lambda i: -abs(i-(n-1)/2)): w = tourne(u, -o/2+o*i/(n-1)); s.pose(feuille(p(b, w, .5*r), p(b, w, 1.85*r), .56*r, 0, .24*r, .12), feuille(p(b, w, .5*r), p(b, w, 1.85*r+8), .56*r+9, 0, .24*r+9, .12))
        q = disque(*p(c, u, .55*r), 1.02*r); s.pose(moins(disque(*c, r), q), None, [tige([p(p(b, tourne(u, g), .1*r), u, -.55*r), p(b, tourne(u, g*1.5), .95*r)], [3.5, 5], rond=True) for g in (-60, 0, 60)] if r > 30 else ())
    def globe(s, x, y, R, n=11, h=8):
        """une boule de fleurs : le bord en festons, des points de papier"""
        c = s.X(x, y); s.pose(union([disque(*c, .84*R)]+[disque(*p(c, vers(360*i/n+8), .82*R), .235*R) for i in range(n)]), disque(*c, R+h), [disque(*p(c, vers(60*i+22), .50*R), .105*R) for i in range(6)]+[disque(*c, .105*R)])
    def petale(s, r, t, W, c=0., n=3, e=9, haut=.10, h=FILET, o=.62, de=.30, pied=16, a=.80):
        """un pétale au bout rond, avec ses veines en éventail"""
        r, t = s.X(*r), s.X(*t)
        def forme(r, t, W, pied):
            x = Axe(r, t, c, W, pied, haut); S = []
            for g in (0, 1): (A, a1, b1, M), (_, a2, b2, T) = x.bords[g]; d = x.dir(1); N = (-d[1], d[0]); S.append([(A, a1, b1, M), (M, p(M, x.u, .24*x.L), p(T, N, (1 if g == 0 else -1)*.36*W), T)])
            return contour(S[0]+_retour(S[1]))
        x = Axe(r, t, c, W, pied, haut); u = x.u; f = []
        for i in range(n):
            g = (2*i/(n-1)-1) if n > 1 else 0; N = lambda k: (-x.dir(k)[1], x.dir(k)[0]); K = (de, (de+a)/2, a-.06*abs(g)); f.append(tige([p(x.pt(k), N(k), g*o*W/2*q) for k, q in zip(K, (.30, .80, 1.0))], [.55*e, e, .45*e], rond=True))
        return s.pose(forme(r, t, W, pied), forme(p(r, u, 4), p(t, u, h), W+2*h, pied+h) if h else None, f)
    def baie(s, x, y, r, a=90, h=7):
        """une baie de genièvre, avec son étoile à trois branches"""
        c = s.X(x, y); return s.pose(disque(*c, r), disque(*c, r+h), [tige([c, p(c, vers(a+120*i), .30*r), p(c, vers(a+120*i), .58*r)], [.24*r, .20*r, .10*r], rond=True) for i in range(3)])
    def coeur(s, r, t, W, c=0., dents=9, prof=13, e=13, n=4, ec=8, h=FILET, lobe=.20):
        """une feuille de tilleul : un cœur denté, les veines en éventail"""
        r, t = s.X(*r), s.X(*t); x = Coeur(r, t, c, W, lobe); u = x.u; H = Coeur(p(r, u, -2), p(t, u, 2*h), c, W+2*h, lobe); m = x.pt(.05); V = []
        for g in (1, -1):
            for k, f in ((.10, .74), (.22, .78)): E = x.bord(g, k)[0]; b = mi(m, E, f); V.append(tige([mi(m, E, .16), p(mi(m, b, .55), u, -.02*x.L), b], [ec*.8, ec, ec*.45], rond=True))
        return s.pose(dentee(r, t, W, c, dents, prof, x=x, de=.06), contour(H.bords[0]+_retour(H.bords[1])), [nervure(x, e, .07, .84)]+cotes(x, n, ec, .20, .60, file=.16)+V)
    def composee(s, a, b, F, e=17, dents=5, prof=9, n=0, c=-12, bout=10):
        """une feuille composée : une nervure et ses folioles dentées"""
        s.tige([a, ((a[0]+b[0])/2, (a[1]+b[1])/2+c), b], [e+8, e, bout])
        for r, t, W in F: s.feuille(r, t, W, .04, 9 if W < 90 else 12, 9, dents=dents, prof=prof, de=.10, a=.80, n=n if W > 80 else 0)
    def brin(s, a, b, L, n=4, e=8, c=.05, o=38):
        """une feuille fine comme des cheveux : des brins qui se divisent"""
        x = Axe(s.X(*a), s.X(*b), c); s.pose(tige([x.pt(0), x.pt(.5), x.pt(1)], [e+2, e, 5]))
        for i in range(n):
            k = .25+.62*i/(n-1)
            for g in (1, -1): u = tourne(x.dir(k), o*g); m = x.pt(k); l = L*(1-.5*k); z = p(m, u, .5*l); s.pose(tige([m, p(z, x.dir(k), 2), p(m, u, l)], [e, e-1, 4.5])); s.pose(tige([z, p(z, tourne(u, -34*g), .48*l)], [e-1, 4.5]))
    def plume(s, P, r0, r1, n=12, w=12):
        """une crosse de fleurs en mousse : des boules qui rapetissent le long d'une tige"""
        Q = [s.X(*i) for i in P]; c = lambda k: _bez(Q, k); K = [i/n for i in range(n+1)]; s.pose(tige([c(k) for k in K[::3]], [w-.6*w*k for k in K[::3]]))
        for i, k in enumerate(K[2:]):
            r = r0+(r1-r0)*k; T = _tan(Q, k); N = (-T[1], T[0])
            for g in (1, -1): m = p(c(k), N, g*(r+2.2)); s.pose(disque(*m, r), disque(*m, r+4.5), [disque(*p(m, N, g*.15*r), .30*r)] if r > 12.5 else ())
        m = p(c(1), _tan(Q, 1), 1.5*r1); s.pose(disque(*m, r1))
    def clochette(s, x, y, r, a=-90):
        """un petit capitule qui penche la tête : une coupe rayée et ses fleurons en festons"""
        c = s.X(x, y); u = vers(a); N = (-u[1], u[0]); b = p(c, u, -.95*r); F = [disque(*p(p(c, u, .62*r), N, i*.43*r), .25*r) for i in (-2, -1, 0, 1, 2)]
        s.pose(union([moins(disque(*c, r), poly(*[p(p(c, u, .62*r), N, 2*r), p(p(c, u, 2*r), N, 2*r), p(p(c, u, 2*r), N, -2*r), p(p(c, u, .62*r), N, -2*r)]))]+F), disque(*p(c, u, .08*r), 1.05*r+6), [tige([p(p(b, u, .42*r), N, i*.16*r), p(p(b, u, 1.25*r), N, i*.44*r)], [3.5, 5.5], rond=True) for i in (-1, 0, 1)])
    def pompon(s, x, y, rx, ry, n=16, dir=90):
        """un verticille de menthe : un cœur plein et des étamines en couronne"""
        c = s.X(x, y); u = vers(dir); N = (u[1], -u[0]); f = lambda a, k: p(p(c, N, math.cos(rad(a))*rx*k), u, math.sin(rad(a))*ry*k); s.pose(Path(), oeuf(c, rx*1.06, ry*1.06, dir)); s.pose(oeuf(c, .60*rx, .60*ry, dir), None, [disque(*f(60*i+15, .34), 4.6) for i in range(6)])
        for i in range(n): a = 360*i/n; l = 1 if i % 2 else .84; s.pose(tige([f(a, .5), f(a, .93*l)], [6, 5])); s.pose(disque(*f(a, .93*l), 7))
    def levre(s, x, y, r, a, g=1):
        """la fleur de l'hysope : deux lèvres, et les étamines qui dépassent ; g : de quel côté est le haut"""
        o = s.X(x, y); u = vers(a); w = lambda z: tourne(u, g*z); m = p(o, u, .62*r); s.pose(Path(), disque(*p(o, u, 1.0*r), .72*r)); s.pose(tige([o, p(o, u, .4*r), m], [7, .26*r, .42*r]), tige([o, m], [20, .42*r+10]))
        for z, l, W in ((96, .46, .34), (58, .50, .36), (-34, .50, .34), (-112, .48, .34), (-72, .70, .50)): t = p(m, w(z), l*r); s.pose(union([tige([m, t], [.2*r, W*r*.8]), disque(*t, W*r*.5)]), union([tige([p(m, w(z), .1*r), t], [.2*r, W*r*.8+10]), disque(*t, W*r*.5+5)]))
        for z, l in ((30, 1.02), (8, .98)): t = p(m, w(z), l*r); s.pose(tige([m, p(mi(m, t, .5), w(z+90), -.05*r), t], [6, 5, 5])); s.pose(tige([p(t, w(z+90), .11*r), p(t, w(z+90), -.11*r)], [10, 10], rond=True))
