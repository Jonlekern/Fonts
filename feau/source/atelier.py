"""L'atelier : les pièces de la grille. En fer : la crosse et son noyau, la lyre, l'anneau ovale, l'attache en arche. En or : la bague, la pousse, la coquille, la fleur de lys."""
import math
from formes import *

H, M = 1000, 500                                    # la hauteur des lettres, leur milieu
GRAISSES = {'Light': (300, 34), 'Regular': (400, 46), 'Bold': (700, 63)}


class Atelier:
    """T : l'épaisseur du fer. Tout le reste en dépend. Une lettre se dessine avec fer = un tracé rendu, or = les pièces passées à dore()."""
    def __init__(s, T):
        s.T, s.t = T, min(.46*T, 24); s.W = s.q(128, .95); s.RC = s.q(118, .7); s.OR = []
    def q(s, v, c=1.0): """une cote qui suit la graisse"""; return v+c*(s.T-46)
    def dore(s, *g): s.OR.extend(g)
    def fait(s, f, *a):
        """(fer, or) ; or = None s'il n'y en a pas"""
        s.OR.clear(); g = f(s, *a); return g, U(*s.OR) if s.OR else None

    # ------------------------------------------------------------ le fer
    def V(s, x, y0=0, y1=H, e=None): e = e or s.T; return boite(x-e/2, y0, x+e/2, y1)
    def B(s, x0, x1, y, e=None): e = e or s.T; return boite(x0, y-e/2, x1, y+e/2)
    def crosse(s, f, sens, r0=None, r1=None, a=375):
        """la barre s'enroule : le rayon passe de r0 à r1 ; sens = 1 vers la gauche, -1 vers la droite"""
        f.vol(r0 or 2.15*s.T, r1 or .56*s.T, sens*a); f.sens_ = sens; return f
    def fer(s, f, e=None):
        """forge une barre finie par une crosse : elle s'amincit, puis porte un noyau rond et plein, posé vers l'intérieur"""
        e = e or s.T; r = .60*e; a = f.p[-1][2]+f.sens_*math.pi/2; q = r-.30*e; return U(f.forge(e, fin='boule', l1=min(5.2*e, .8*f.L)), disque(f.x+q*math.cos(a), f.y+q*math.sin(a), r))
    def stade(s, cx, cy, w, h, e=None): """un anneau ovale"""; r = w/2; e = e or s.T; f = lambda d: U(disque(cx, cy+h/2-r, r+d), disque(cx, cy-h/2+r, r+d), boite(cx-r-d, cy-h/2+r, cx+r+d, cy+h/2-r)); return moins(f(e/2), f(-e/2))
    def attache(s, x0, x1, y, sens=1):
        """la petite arche à oreilles entre deux barres ; sens = -1 : à l'envers"""
        e = .60*s.T; w = x1-x0; o = .21*w; r = w/2-o; B = s.B; g = U(B(x0, x0+o+e/2, y, e), B(x1-o-e/2, x1, y, e), Fer(x0+o, y-e/2, 90).av(e*.75).arc(r, -180).av(e*.75).forge(e)); return g if sens > 0 else reflet(g, y)
    def lyre(s, x, h, r0, r1, a, c=None, ac=330):
        """la branche d'une lyre : serrée contre la barre, elle s'ouvre toujours du même côté et finit en crosse à la hauteur h"""
        T = s.T; c = c or 1.95*T; q = lambda k: s.crosse(Fer(x, 0, 90).av(20).vol(r0*k, c, -a), -1, c, .56*T, ac); return q(regle(lambda k: q(k).haut(), h-T/2, .1, 40))
    def perle(s, x, y, r=None): return disque(x, y, r or .84*s.T)
    def bille(s, f, r=None):
        """le bout d'une barre droite, fermé par une bille"""
        return U(f.forge(s.T), disque(f.x, f.y, r or .86*s.T))

    # ------------------------------------------------------------ l'or
    def bague(s, x, y, w=2.5, h=.98, a=0):
        """trois filets : le milieu est un peu en retrait ; w et h en épaisseurs de fer"""
        w, h = w*s.T, h*s.T
        def rb(x0, y0, x1, y1): r = (y1-y0)/2; return U(boite(x0+r, y0, x1-r, y1), disque(x0+r, y0+r, r), disque(x1-r, y0+r, r))
        k = h/3; j = .07*h; g = U(rb(x-w/2, y+h/2-k, x+w/2, y+h/2), rb(x-w*.43, y-k/2+j, x+w*.43, y+k/2-j), rb(x-w/2, y-h/2, x+w/2, y-h/2+k)); return tourne(g, a, x, y) if a else g
    def feuille(s, x, y, d, l, e, c=0, c2=0, l0=.36):
        """part de (x, y) dans la direction d, longueur l ; se courbe de c degrés, puis de c2 en s'enroulant"""
        f = Fer(x, y, d); a = l*.5; f.arc(a/abs(rad(c)), c) if abs(c) > 1 else f.av(a)
        if abs(c2) > 1: q = a/abs(rad(c2)); f.vol(q*1.45, q*.62, c2)
        else: f.av(a)
        return f.forge(e, debut='feuille', fin='pointe', l0=f.L*l0, l1=f.L*(1-l0))
    def pousse(s, x, y, l, a=0, n=2, g=1.0):
        """la pousse dorée : une pointe, des feuilles qui s'ouvrent ; g : plus ou moins grasse"""
        g *= s.q(1, .006); F = s.feuille; r = [F(x, y, 90, l, .19*l*g, l0=.3)]
        for q in (1, -1):
            r.append(F(x+q*.035*l, y, 90-q*30, .62*l, .15*l*g, q*14, -q*120))
            if n > 1: r.append(F(x+q*.03*l, y+.27*l, 90-q*22, .44*l, .11*l*g, q*12, -q*95))
        r = U(*r, disque(x, y+.055*l, .088*l*g)); return tourne(r, a, x, y) if a else r
    def coquille(s, x, y, l, n=7, a0=80):
        """des côtes en éventail, fendues entre elles"""
        g = []; q = rad(a0/(n-1))
        for i in range(n):
            a = -a0+i*2*a0/(n-1); m = l*(1-.24*(abs(a)/a0)**1.4); u = m*math.sin(q)/(1+math.sin(q))*.92; k = m-u; w = u*.42; p = .17*l
            g.append(tourne(U(poly((x-w, y+p), (x-u*.985, y+k-u*.17), (x+u*.985, y+k-u*.17), (x+w, y+p)), disque(x, y+k, u)), -a, x, y))
        return U(*g, disque(x, y+.075*l, .18*l))

    # ------------------------------------------------------------ les deux ensemble
    def uni(s, g, d, ech=1):
        """en une seule couleur : le fer s'écarte un peu autour de l'or, pour qu'on lise encore les deux ; les miettes de fer s'en vont"""
        if not d: return g
        c = U(d); c.stroke(2*s.q(11, .12)*ech, 0, 1, 4); c.convertConicsToQuads(.1); return U(sans_miettes(moins(moins(g, U(c)), d), .3*(s.T*ech)**2), d)
def sans_miettes(g, aire):
    """le dessin sans ses morceaux plus petits que aire"""
    g = U(g); g.simplify(fix_winding=True, keep_starting_points=False, clockwise=True); r = Path(); p = r.getPen()
    for c in g.contours:
        if c.clockwise and abs(c.area) < aire: continue
        c.draw(p)
    return U(r)
def mir(g): return U(g, miroir(g, 0))
