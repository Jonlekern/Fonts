"""La lumière : une ampoule dans une boîte, un mur en forme de lettre, et ce qui reste éclairé.
L'ombre est exacte : chaque bord du mur est prolongé à l'opposé de l'ampoule. Le reste reçoit des rayons, où le noir gagne avec la distance."""
from math import cos, sin, pi, hypot
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from formes import H
M, BORD, TOUR = 104, 14, 11          # l'air entre la lettre et la boîte, le bord noir de la boîte, le trait noir qui détache la lettre de sa lumière
ANNEAU, COEUR = 36, 25               # l'ampoule
N, R0, PLEIN, FIN = 60, 66, .62, 3.6 # nombre de rayons, rayon où ils commencent, part de noir au loin, demi-largeur du plus fin rayon gardé


def boite(w, g=M, d=M): return box(-g, -M, w+d, H+M)
def morceaux(g): return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 0]


def ombre(f, a, K):
    X, Y = a; o = []
    for p in morceaux(f):
        for r in (p.exterior, *p.interiors):
            c = list(r.coords)
            for (x, y), (u, v) in zip(c, c[1:]):
                q = []
                for s, t in ((x, y), (u, v)): e = hypot(s-X, t-Y); q.append((s+(s-X)/e*4000, t+(t-Y)/e*4000))
                z = Polygon([(x, y), (u, v), q[1], q[0]])
                if z.area > 1: o.append(z.buffer(0))
    return unary_union(o).intersection(K) if o else Polygon()


def eclaire(f, K, a): I = K.buffer(-BORD, join_style=2); return I.difference(ombre(f, a, I)).difference(f)
def rayons(a, plein=PLEIN, r0=R0):
    X, Y = a; R = 1400; o = []
    for i in range(N): t = 2*pi*(i+.5)/N; d = pi/N*plein; o.append(Polygon([(X+r0*cos(t), Y+r0*sin(t)), (X+R*cos(t-d), Y+R*sin(t-d)), (X+R*cos(t+d), Y+R*sin(t+d))]))
    return unary_union(o)
def net(g, e=FIN): return g.buffer(-e, join_style=2).buffer(e, join_style=2)


def lueur(f, K, a, plein=PLEIN, tour=TOUR):
    """les taches de lumière, découpées en rayons ; un cheveu de lumière tout seul est effacé"""
    z = eclaire(f, K, a).difference(f.buffer(tour, join_style=2)); n = rayons(a, plein); g = unary_union([net(z.difference(n)), net(z.intersection(Point(a).buffer(R0+18))).difference(n)]).intersection(z)
    p = [q for q in morceaux(g) if q.area > 900]; return unary_union([Polygon(q.exterior, [i for i in q.interiors if Polygon(i).area > 60]) for q in p])


def note(f, K, a, L=None):
    """ce que vaut une place d'ampoule : la part du contour de la lettre qu'elle dessine, et la part de la boîte qu'elle allume"""
    e = eclaire(f, K, a); I = K.buffer(-BORD, join_style=2); b = f.boundary; return .9*b.intersection(e.buffer(1)).length/max(1, b.length)+.7*e.area/(I.area-f.area)


def places(f, K, pas=26, air=46):
    x0, y0, x1, y1 = K.bounds; m = f.boundary; r = []
    from shapely.prepared import prep
    P = prep(f.buffer(air)) if not f.is_empty else None; x = x0+BORD+air
    nx = max(1, int((x1-x0-2*BORD-2*air)//pas)); ny = int((y1-y0-2*BORD-2*air)//pas)
    for i in range(nx+1):
        for j in range(ny+1):
            a = (x0+BORD+air+i*(x1-x0-2*BORD-2*air)/nx, y0+BORD+air+j*(y1-y0-2*BORD-2*air)/ny)
            if P is None or not P.intersects(Point(a)): r.append((round(a[0]), round(a[1])))
    return r
