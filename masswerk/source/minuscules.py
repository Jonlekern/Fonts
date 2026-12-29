"""Les minuscules : l'arcature. Des lancettes en rang sur la même ligne, et un remplage à soi dans chaque lettre."""
from lettres import *
D_ = -400                            # le pied des descendantes ; TB : la pierre, GB : sa moulure, f_ : le remplage fin
GRASB = max(0, TB-104)
def bas(): return Pierre(TB, GB)
def fermoir(P, x, y, cote=1, k=.82, r=None, dy=0, g=1):
    """la bague et la fleur au bout d'un trait ; sur un arc (rayon r, à dy de la naissance, centre du côté -g) la bague suit la pente"""
    e = P.T; Q = [poly((x-e/2-11, y+5), (x+e/2+11, y+5), (x+e/2+11, y-18), (x+e/2-5, y-32), (x-e/2+5, y-32), (x-e/2-11, y-18))]; F = fleur_pendante((x, y-28), k); a = 0
    if r and GRASB: P.coupe(x, y, r, dy, cote, g)
    if r: a = g*asin(dy/r); d = -g*(r-sqrt(r*r-dy*dy)); Q = [pose(bouge(q, lambda p: (p[0]-x, p[1]-y+14)), (x+d, y-14), degrees(a)) for q in Q]; F = [pose(bouge(q, lambda p: (p[0]-x, p[1]-y+14)), (x+d*.6, y-14), degrees(a)*.5) for q in F]
    Q += F; P.plus(Q if cote > 0 else [bascule(q, y) for q in Q])
def toit(P, x, y): P.plus(chaperon(x, y+12, TB, 15))
hb = lb(168); rb = 1.9*hb; ab = haut_ogive(hb, rb)
def jambe(P, x, y1, y0=0, joint=False): P.pilier(x, y1, y0, d=32, joint=joint)
def tb(P, x, ys, h, r, sens=1, **k): P.fin(trefle(x, ys, h, r, sens, b=11, e=TB, **k))
def quatre(x, y, r=34, n=4, trou=15, a0=0): r, trou = k_(r), k_(trou); return [rond((x+r*cos(radians(a0+360*k/n)), y+r*sin(radians(a0+360*k/n))), r) for k in range(n)]+[rond((x, y), r*.7)], ([rond((x, y), trou)] if trou else [])
def point(P, x, y, r=34, n=4, trou=15, a0=0): a, b = quatre(x, y, r, n, trou, a0); P.plus(a).moins(b); return P

@lettre('ı')
def _(): P = bas(); x = 76; jambe(P, x, XT); toit(P, x, X); return P.out(2*x)
@lettre('i')
def _(): P = bas(); x = 76; jambe(P, x, XT); toit(P, x, X); point(P, x, 1120); return P.out(2*x)
@lettre('l')
def _():
    P = bas(); x = 96; jambe(P, x, AT); toit(P, x, H)
    for y in (1110-GRASB, 1190-GRASB): P.plus(bourgeon((x+TB/2-6, y), 1, .8), bourgeon((x-TB/2+6, y), -1, .8))
    return P.out(2*x)
@lettre('n')
def _():
    P = bas(); x = 76+hb; y = X-MX-ab
    for s in (1, -1): jambe(P, x+s*hb, y, joint=True)
    P.arche(x, y, hb, rb).verre(baie(x, 0, y, hb, rb)); tb(P, x, y, hb, rb); return P.out(2*x)
@lettre('m')
def _():
    P = bas(); x = 76+hb; y = X-MX-ab
    for i in range(3): jambe(P, x-hb+2*hb*i, y, joint=True)
    for i in (0, 1): P.arche(x+2*hb*i, y, hb, rb).verre(baie(x+2*hb*i, 0, y, hb, rb)); tb(P, x+2*hb*i, y, hb, rb)
    return P.out(2*x+2*hb)
@lettre('h')
def _():
    P = bas(); x = 76+hb; y = X-MX-ab; jambe(P, x+hb, y, joint=True); P.arche(x, y, hb, rb).verre(baie(x, 0, y, hb, rb)); R = 88; yc = y+sqrt((rb-TB/2-R)**2-(rb-hb)**2)
    P.fin(anneau((x, yc), R-f_/2+8, 0, 360, f_), foil_dans((x, yc), R-f_+8, .86, 4, 0, f_*2/3, m=3.5)); P.fige(); jambe(P, x-hb, AT); toit(P, x-hb, H); return P.out(2*x)
@lettre('u')
def _():
    P = bas(); x = 66+hb; y = MX+ab; P.arche(x, y, hb, rb, -1)
    for s in (1, -1): P.barre((x+s*hb, y), (x+s*hb, XT), bout=1); toit(P, x+s*hb, X)
    R = d_(74); yc = y-sqrt((rb-TB/2-R)**2-(rb-hb)**2); P.fin(rond((x, yc), R+8)).entaille(perce((x, yc), R, 4, 45)); return P.out(2*x)
DY = 24+GRASB*1.2        # où l'arc s'arrête, avant sa naissance : plus tôt dans les grasses, pour que les deux fleurs ne se touchent pas
def mandorle(P, x, h=lb(184)): r = 1.75*h; a = haut_ogive(h, r); return h, r, MX+a, X-MX-a
@lettre('o')
def _():
    P = bas(); x = 236; h, r, y0, y1 = mandorle(P, x); P.arche(x, y1, h, r).arche(x, y0, h, r, -1).verre(baie(x, y0, y1, h, r, True))
    for s in (1, -1): P.barre((x+s*h, y0), (x+s*h, y1), bout=1)
    P.fin(rosace((x, X/2), h-TB/2-f_/2+7, 4, f_, .27, -1)); return P.out(2*x)
@lettre('c')
def _():
    P = bas(); x = 236; h, r, y0, y1 = mandorle(P, x); P.arche(x, y1, h, r).arche(x, y0, h, r, -1).barre((x-h, y0), (x-h, y1), bout=1); fermoir(P, x+h, y1+DY, r=r, dy=DY); fermoir(P, x+h, y0-DY, -1, r=r, dy=DY); return P.out(2*x+10)
def un_e(P, x):
    """le e, seul ou collé dans æ et œ : la barre est haute, à la naissance de l'ogive, pour qu'en petit on ne le prenne pas pour un o ; dans l'œil, trois boules"""
    h, r, y0, y1 = mandorle(P, x); e = e_(58); yb = y1+e/2; oeil = y1+sqrt((r-TB/2)**2-(r-h)**2)-yb-e/2; a, b = degrees(asin((yb-y1)/r)), degrees(acos((r-h)/r)); m = GB/2+3
    P.arche(x, y1, h, r).arche(x, y0, h, r, -1).barre((x-h, y0), (x-h, y1), bout=1).plus(barre((x-h, yb), (x+h+TB/2-7, yb), e)); fermoir(P, x+h, y0-DY-GRASB*.4, -1, r=r, dy=DY+GRASB*.4)
    P.fige().plus(poly((x+h-m, y1), (x+h+m, y1), (x+h+m, yb), (x+h-m, yb))).verre(arc((x-r+h, y1), r, a, b)+arc((x+r-h, y1), r, 180-b, 180-a, 'L')+[('Z',)])      # la moulure s'arrête dans la barre
    point(P, x, yb+e/2+.4*oeil, .16*oeil, 3, .075*oeil, 90); return h
@lettre('e')
def _(): P = bas(); un_e(P, 236); return P.out(482)
@lettre('r')
def _():
    P = bas(); x = 76; h = lb(236); r = 1.5*h; y = X-MX-haut_ogive(h, r); P.arche(x, y, h, r, 1, 'd').plus(pointe(x, y, h, r, TB)); fermoir(P, x+h, y+50, r=r, dy=50); P.fige().pilier(x, sommet(y, h, r, TB), d=32, joint=True); coin(P, x, y, h, r); return P.out(x+h+66)
@lettre('f')
def _():
    P = bas(); x = 170; h = lb(206); r = 1.6*h; y = H-MX-haut_ogive(h, r); P.arche(x, y, h, r, 1, 'd').plus(pointe(x, y, h, r, TB)); fermoir(P, x+h, y+50, r=r, dy=50); P.fige().pilier(x, sommet(y, h, r, TB), d=32, joint=True); coin(P, x, y, h, r); bandeau(P, 0, x+190, X); return P.out(x+h+60)
def bandeau(P, a, b, y): P.plus(poly((a, y), (b, y), (b, y-c_(34)), (b-16, y-c_(52)), (b-16, y-c_(78)), (a+16, y-c_(78)), (a+16, y-c_(52)), (a, y-c_(34))))
@lettre('t')
def _():
    P = bas(); x = 150; h = lb(150); r = 1.7*h; y = MX+haut_ogive(h, r); P.arche(x+h, y, h, r, -1).barre((x, y), (x, 1180-X+XT), bout=1); toit(P, x, 1180); fermoir(P, x+2*h, y-20, -1, .8, r, 20); bandeau(P, 0, x+200, X); return P.out(x+2*h+52)
@lettre('s')
def _(P=None):
    P = P or bas(); h = 176+.12*GRASB+.1*min(0, TB-104); r = serre(h, .87, MX, X/2, 1.75*h); x = h+TB/2; a = haut_ogive(h, r); yb, ya = MX+a, X-MX-a; esse(P, x, h, r, ya, yb, X/2); fermoir(P, x+h, ya+20+DY, 1, .74, r, 20+DY); fermoir(P, x-h, yb-20-DY, -1, .74, r, 20+DY, -1); return P.out(2*x)
def esse(P, x, h, r, ya, yb, m):
    """le corps d'un s : une ogive en haut, une en bas, et la courbe qui les relie"""
    R = ((ya-m)**2+h*h)/(2*h); al = degrees(atan2(ya-m, R-h)); P.arche(x, ya, h, r).arche(x, yb, h, r, -1).anneau((x-h+R, ya), R, 179.7, 180.3+al).anneau((x+h-R, yb), R, -.3, al+.3)

# --- les panses : chacune a son remplage. Dessiné pour une panse à droite du pilier, centré en (0, 0)
def deux_lobes(h, r): i = h-TB/2; j = jour(h, 288, TB, 104); return lobes([(i-74*j, -73*j, 76*j), (i-74*j, 73*j, 76*j)], (0, 0), f_, debut=-140, fin=140, bourgeon=12, bouts=f_/2+3)
def trois_lobes(h, r): return festons((h-r, 0), r-TB/2, 3, -44, 44, f_, 11, bouts=f_/2+3)
def oculus(h, r): R = (h-TB)/2; c = (TB/2+R, 0); return [anneau(c, R-f_/2+8, 0, 360, f_)]+foil_dans(c, R-f_+8, .8, 5, 90, f_*.6, m=6.3)
def amande(h, r): w = (h-TB)/2; c = TB/2+w; return [z for s in (1, -1) for z in ogive(c, 0, w-f_/2+8, 2.2*w, f_, s)]+bouton((c-w+f_-8, 0), (c, 0), 15)+bouton((c+w-f_+8, 0), (c, 0), 15)
def libre(h, r): R = (h-TB)/2; c = (TB/2+R+4*min(1, 92/R), 0); return foil_dans(c, h-TB/2-c[0], .8, 3, 0, f_, 12, 17.7)
def deux_oculi(h, r): R = 70*min(1, jour(h, 288, TB, 104)); return [z for s in (1, -1) for z in [anneau((h-TB/2-R-6, s*(R-f_/2+2)), R-f_/2, 0, 360, f_), barre((h-TB/2-R-6, s*(R-f_/2+2)-R+20), (h-TB/2-R-6, s*(R-f_/2+2)+R-20), f_*.6), barre((h-TB/2-2*R+14, s*(R-f_/2+2)), (h-TB/2-20, s*(R-f_/2+2)), f_*.6)]]
def demi_lettre(cote, haut, orne, pied_=0, h=lb(288)):
    """une panse en demi-amande contre un pilier ; cote 1 : la panse est à droite"""
    P = bas(); w = h+128; x = 76 if cote > 0 else w-76; b, a = (64+.6*(TB-104) if pied_ == 0 else MX), X-MX; q = (a-b)/2; y = b+q; r = rayon(h, q); m = 'd' if cote > 0 else 'g'
    P.arche(x, y, h, r, 1, m).arche(x, y, h, r, -1, m); f = lambda p: (lambda z: z if cote > 0 else miroir(z, x))(pose(p, (x, y))); P.verre(f(bouge(baie(x, y, y, h, r, True, 'd'), lambda p: (p[0]-x, p[1]-y)))).fin([f(p) for p in orne(h, r)])
    if haut == X: P.plus(f(bouge(pointe(x, y, h, r, TB), lambda p: (p[0]-x, p[1]-y))))
    P.fige()
    if haut > X: jambe(P, x, haut-X+XT, pied_); toit(P, x, haut)
    elif pied_ is not None: P.pilier(x, sommet(y, h, r, TB), pied_, d=32, joint=True); coin(P, x, y, h, r, cote)
    else: P.barre((x, y), (x, sommet(y, h, r, TB)), g=False); coin(P, x, y, h, r, cote)
    return P, w, x, y
@lettre('a')
def _(): P, w, *_ = demi_lettre(-1, X, deux_lobes); return P.out(w)
@lettre('b')
def _(): P, w, *_ = demi_lettre(1, H, trois_lobes); return P.out(w)
@lettre('d')
def _(): P, w, *_ = demi_lettre(-1, H, oculus); return P.out(w)
@lettre('p')
def _(): P, w, *_ = demi_lettre(1, X, amande, D_); return P.out(w)
@lettre('q')
def _(): P, w, *_ = demi_lettre(-1, X, libre, D_); return P.out(w)
def crochet_bas(P, x, haut, h=lb(136)):
    """la descendante qui se replie à gauche et finit en fleur"""
    r = 1.9*h; y = D_+MX+haut_ogive(h, r); P.barre((x, y), (x, haut), bout=1).arche(x-h, y, h, r, -1); fermoir(P, x-2*h, y-60-GRASB*.7, -1, .8, r, 60+GRASB*.7, -1)
@lettre('g')
def _(): P, w, x, y = demi_lettre(-1, X, deux_oculi, None); crochet_bas(P, x, y); return P.out(w)
def jotte(p):
    P = bas(); x = 76; crochet_bas(P, x, XT, lb(118)); toit(P, x, X)
    if p: point(P, x, 1120, 36, 3, 14, 90)
    return P.out(2*x)
@lettre('ȷ')
def _(): return jotte(False)
@lettre('j')
def _(): return jotte(True)
@lettre('y')
def _():
    P = bas(); h = lb(336); x = 66+h; yb = 60; r = 1.12*h; y = yb+haut_ogive(h, r); P.arche(x, y, h, r, -1, 'g').barre((x-h, y), (x-h, XT), bout=1); toit(P, x-h, X); P.fige(); crochet_bas(P, x, XT, lb(128)); toit(P, x, X)
    P.fin(festons((x-h+r, y), r-TB/2, 3, 184, 238, f_*.9, 10)); return P.out(x+66)
@lettre('v')
def _():
    P = bas(); h = lb(196); ys = XT; x = h+66; r = bouche(P, x, h, ys, -24); P.arche(x, ys, h, r, -1)
    for s in (1, -1): toit(P, x+s*h, X)
    yc = ys-96; s = (sqrt((r-TB/2)**2-96**2)-(r-h)+5-f_/2)/1.95; P.fin(lobes([(x+s*.95, yc, s), (x-s*.95, yc, s)], (x, yc-300), f_, debut=-20, fin=200, bourgeon=17, bouts=f_/2+4)); return P.out(2*x)
@lettre('w')
def _():
    P = bas(); h = lb(156); ys = XT; x = h+66; r = bouche(P, x, h, ys, -30)
    for i in (0, 1): P.arche(x+2*h*i, ys, h, r, -1)
    for i in range(3): toit(P, x-h+2*h*i, X)
    return P.out(4*h+132)
@lettre('x')
def _():
    P = bas(); h = lb(190); x = h+84; m = X/2; r = rayon(h, m-130)
    for s in 'dg': P.arche(x, 130, h, r, 1, s).arche(x, X-130, h, r, -1, s)
    for s in (1, -1): P.plus(barre((x+s*h, 0), (x+s*h, 131), TB), pied(x+s*h, TB, 0, 32), barre((x+s*h, X-131), (x+s*h, XT+4), TB)); toit(P, x+s*h, X)
    P.fige().plus(rond((x, m), d_(92))).moins(rond((x, m), d_(70))).fige().plus(rond((x, m), d_(54))).moins(perce((x, m), d_(54), 3, 90, .5, .3)); return P.out(2*x)
@lettre('k')
def _():
    P = bas(); x = 76; h = lb(296); m = 470; yb = 160; r1 = rayon(h, X-110-m); r2 = rayon(h, m-yb); P.arche(x, X-110, h, r1, -1, 'd').arche(x, yb, h, r2, 1, 'd').plus(barre((x+h, 0), (x+h, yb+1), TB), pied(x+h, TB, 0, 32)); fermoir(P, x+h, X-160, -1, .76, r1, 50)
    P.fige(); jambe(P, x, AT); toit(P, x, H); return P.out(x+h+84)
@lettre('z')
def _():
    P = bas(); w = 420+lb(0); v = 16+51*TB/104; P.barre((v, c_(50)), (w-v, X-c_(50)), TB*.94).fige(); bandeau(P, 0, w, X); P.plus(bascule(poly((0, X), (w, X), (w, X-c_(34)), (w-16, X-c_(52)), (w-16, X-c_(78)), (16, X-c_(78)), (16, X-c_(52)), (0, X-c_(34))), X/2))
    P.c = plus([crochet((v+f*(w-2*v)-TB*.4, 50+f*(X-100)+16), 64, .74) for f in (.4, .62)])+P.c; return P.out(w)
