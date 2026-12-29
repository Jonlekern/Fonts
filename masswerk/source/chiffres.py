"""Les chiffres, à la hauteur des capitales. nu=True : la même silhouette, plus grasse et sans décor, pour les petits (indices, exposants, fractions)."""
from minuscules import *
CH = {}
def chiffre(n):
    def f(fn): CH[n] = fn; return fn
    return f
TN = e_(176)               # la pierre des petits chiffres, avant réduction de moitié
def taille(nu): return Pierre(TN, 0) if nu else Pierre()
def fleur(P, x, y, cote, nu, r=None, dy=0, g=1):
    if nu: P.plus(rond((x, y), P.T/2+3))
    else: terminal(P, x, y, cote, r, dy, g)
def socle_(P, x, d=40): P.plus(pied(x, P.T, 0, d))
def bande(P, a, b, haut=True, e=c_(92)):
    """une corniche en haut, une plinthe en bas"""
    q = poly((a, H), (b, H), (b, H-c_(40)), (b-18, H-c_(62)), (b-18, H-e), (a+18, H-e), (a+18, H-c_(62)), (a, H-c_(40))); P.plus(q if haut else bascule(q, H/2))
def courbe(P, a, b, sens=1):
    """un arc de cercle qui part de a, vertical, et arrive en b ; sens : de quel côté est le centre"""
    dx, dy = abs(b[0]-a[0]), abs(b[1]-a[1]); R = (dx*dx+dy*dy)/(2*dx); al = degrees(asin(min(1, dy/R))); al = al if dx <= R else 180-al; g = 1 if b[0] > a[0] else -1; c = (a[0]+g*R, a[1]); h = 1 if b[1] > a[1] else -1
    a0 = 180 if g > 0 else 0; a1 = a0-g*h*al; lo, hi = min(a0, a1), max(a0, a1); P.anneau(c, R, lo-(.3 if lo == a0 else 0), hi+(.3 if hi == a0 else 0), g=P.G > 0); return c, R, al

@chiffre(0)
def _(nu=False):
    P = taille(nu); h = l_(226); r = 2.2*h; x = h+T/2; a, y0, y1 = corps(h, r); P.arche(x, y1, h, r).arche(x, y0, h, r, -1).verre(baie(x, y0, y1, h, r, True))
    for s in (1, -1): P.barre((x+s*h, y0), (x+s*h, y1), bout=1, g=not nu)
    if not nu:
        w = 78; rr = 2.6*w; b = haut_ogive(w, rr); ya, yb = 1010-b, 390+b; P.fin(ogive(x, ya, w, rr, t*.9), ogive(x, yb, w, rr, t*.9, -1), [barre((x+s*w, yb-1), (x+s*w, ya+1), t*.9) for s in (1, -1)])       # le même losange, une taille en dessous, tenu par quatre petits ponts
        P.fin([barre((x+s*w, y), (x+s*(h-T/2+12*min(1, q_)), y), t*.8) for s in (1, -1) for y in (ya, yb)])
    return P.out(2*x)
@chiffre(1)
def _(nu=False):
    P = taille(nu); x = T/2+176
    if nu: P.barre((x, 0), (x, H), g=False).plus(poly((x, H), (x-TN/2+1, H), (x-290, H-290-(88-TN/2)*.7), (x-200, H-410), (x, H-240-(88-TN/2)*.7))); return P.out(x+T/2+30)
    P.pilier(x, HT, haut=HT).plus(chaperon(x, H+16)); P.plus(petale((x-20, H-176), (x-206, H-420), k_(112)), petale((x-40, H-190), (x-214, H-250), k_(60)), rond((x-196+70*max(0, 1-k_(1)), H-330), k_(19)), rond((x-206+40*max(0, 1-k_(1)), H-250), k_(15))).moins(petale((x-78, H-238), (x-172, H-370), k_(24))); return P.out(x+T/2+44)
@chiffre(2)
def _(nu=False):
    P = taille(nu); h = l_(214); r = 1.7*h; x = h+T/2+24; y1 = H-MH-haut_ogive(h, r); P.arche(x, y1, h, r); courbe(P, (x+h, y1), (x-h-2, c_(62))); fleur(P, x-h, y1, 1, nu); xr = x+h+66
    P.fige().plus(poly((x-h-T/2-20, 0), (xr, 0), (xr, c_(44)), (xr-20, c_(80)), (xr-20, c_(98)), (xr-34, c_(122)), (x-h-T/2+14, c_(122)), (x-h-T/2, c_(98)), (x-h-T/2, c_(80)), (x-h-T/2-20, c_(44))) if not nu else barre((x-h-90, TN/2), (xr, TN/2), TN))
    if not nu: P.moins(barre((x-h-T/2+34, c_(60)), (xr-54, c_(60)), G))
    return P.out(xr)
@chiffre(3)
def _(nu=False):
    P = taille(nu); h1, h2 = l_(206), l_(232); x = h2+T/2+16; m = 752; r1, r2 = 1.6*h1, 1.7*h2; y1, y0 = H-MH-haut_ogive(h1, r1), MH+haut_ogive(h2, r2)
    P.arche(x, y1, h1, r1).arche(x, y0, h2, r2, -1); courbe(P, (x+h1, y1), (x, m)); courbe(P, (x+h2, y0), (x, m)); fleur(P, x-h1, y1, 1, nu); fleur(P, x-h2, y0, -1, nu)
    P.fige().plus(bouton((x+4, m), (-999, m), 38) if not nu else rond((x, m), TN/2)); return P.out(x+h2+T/2)
@chiffre(4)
def _(nu=False):
    P = taille(nu); x = 470; y = 392; a = (74, y+20); b = (x-10, H-170); P.barre(a, b, P.T*.94, g=not nu); u = degrees(atan2(b[1]-a[1], b[0]-a[0])); lg = hypot(b[0]-a[0], b[1]-a[1])
    if not nu:
        for f in (.34, .54, .74): P.plus(crochet((a[0]+f*(b[0]-a[0])-T*.44*sin(radians(u)), a[1]+f*(b[1]-a[1])+T*.44*cos(radians(u))), u, .84))
    P.fige()
    if nu: P.barre((x, 0), (x, H), g=False).plus(barre((0, y), (x+190, y), TN-16)); return P.out(x+190)
    P.pilier(x, HT, haut=HT).plus(chaperon(x, H+16)); q = lambda z: poly((0, z), (x+172, z), (x+172, z-c_(36)), (x+154, z-c_(56)), (x+154, z-c_(92)), (18, z-c_(92)), (18, z-c_(56)), (0, z-c_(36))); P.plus(q(y+c_(46))); R = 76; P.fin(foil((x-T/2-R+4, y+c_(46)+R-14), R*.52, .8, 3, 90, t*7/9, 9)); return P.out(x+172)
@chiffre(5)
def _(nu=False):
    P = taille(nu); h = l_(236); r = 1.7*h; x = h+T/2+16; y0 = MH-8+haut_ogive(h, r); y1 = 846-haut_ogive(h, r); yb = 660; P.arche(x, y1, h, r).fige().moins(poly((x-h-120, y1-20), (x-h-120, yb-20), (x-h+140, yb-20), (x-h+140, y1-20)) if nu else poly((x-h-120, y1-20), (x-h-120, yb), (x-h+T/2-12, yb-34), (x-h+T/2+69+GRAS*1.4, yb+23+GRAS*.985), (x-h+T/2+69+GRAS*1.4, y1-20))).fige().arche(x, y0, h, r, -1).barre((x+h, y0), (x+h, y1), bout=1, g=not nu).barre((x-h+8, yb-20*nu), (x-h+8, H-c_(60)), g=not nu); dy = GRAS*1.5; fleur(P, x-h, y0-26-dy, -1, nu, r, dy and dy+26, -1)
    if not nu: P.fige().plus(poly((x-h-T/2+8, yb+30), (x-h+T/2+8, yb+30), (x-h+T/2+8, yb-20), (x-h+T/2-12, yb-34), (x-h-T/2+28, yb-34), (x-h-T/2+8, yb-2)), bouton((x-h+8, yb-22), (x-h+8, 0), 21))
    xr = x+h+34; P.fige()
    if nu: P.plus(barre((x-h-80, H-TN/2), (xr, H-TN/2), TN)); return P.out(x+h+T/2)
    bande(P, x-h-T/2-14, xr); P.plus(pendentif(xr-51)); return P.out(x+h+T/2)
def six(P, nu, orne):
    h = l_(238); r = 1.8*h; x = h+T/2; a = haut_ogive(h, r); y0, y1, y2 = MH+a, 846-a, H-MH-a; P.arche(x, y2, h, r).barre((x-h, y0), (x-h, y2), bout=1, g=not nu).arche(x, y0, h, r, -1).barre((x+h, y0), (x+h, y1), bout=1, g=not nu).arche(x, y1, h, r); P.verre(baie(x, y0, y1, h, r, True)); dy = GRAS*1.7; fleur(P, x+h, y2+(0 if nu else 14+dy), 1, nu, r, dy and dy+14)
    if not nu: P.fin(orne(x, (y0+y1)/2, h-T/2))
    return 2*x
@chiffre(6)
def _(nu=False): P = taille(nu); return P.out(six(P, nu, lambda x, y, w: [anneau((x, y), w-t/2+8, 0, 360, t), foil_dans((x, y), w-t+8, .6, 5, 90, t*13/18, 9)]))
@chiffre(9)
def _(nu=False):
    P = taille(nu); w = six(P, nu, lambda x, y, w: foil((x, y), (w+6*max(.7, t/36)-t/2)/1.726, .86, 3, 270, t, 14)); w, g = P.out(w); return w, [(s, bouge(c, lambda p: (w-p[0], H-p[1]))) for s, c in g]
@chiffre(7)
def _(nu=False):
    P = taille(nu); w = 560; x = 214; c, R, al = courbe(P, (x, 150), (w-86, H-50)); P.plus(barre((x, 0), (x, 151), P.T))
    if not nu:
        for k in (.3, .46, .62): a = 180-k*al; q = R+T/2-4; P.plus(crochet((c[0]+q*cos(radians(a)), c[1]+q*sin(radians(a))), a-90, .84))
    P.fige()
    if nu: P.plus(barre((0, H-TN/2), (w+20, H-TN/2), TN)); return P.out(w)
    socle_(P, x); bande(P, 0, w); P.plus(pendentif(51)); return P.out(w)
@chiffre(8)
def _(nu=False):
    P = taille(nu); h1, h2 = l_(208), l_(242); x = h2+T/2; m = 742; q1, q2 = (H-MH-m)/2, (m-MH)/2; r1, r2 = rayon(h1, q1), rayon(h2, q2)
    for y, h, r in ((m+q1, h1, r1), (MH+q2, h2, r2)): P.arche(x, y, h, r).arche(x, y, h, r, -1).verre(baie(x, y, y, h, r, True))
    if not nu:
        w = h1-T/2; P.fin(foil_dans((x, m+q1), w, .72, 4, 0, t, 13)); w = h2-T/2; P.fin(anneau((x, MH+q2), w-t/2+8, 0, 360, t), foil_dans((x, MH+q2), w-t+8, .5, 6, 90, t*2/3, 7))
        P.fige().plus(rond((x, m), d_(82))).moins(rond((x, m), d_(60))).fige().plus(rond((x, m), d_(46))).moins(perce((x, m), d_(46), 4, 45, .46, .26))
    return P.out(2*x)
for n in range(10): L[str(n)] = CH[n]; L['₀₁₂₃₄₅₆₇₈₉'[n]] = lambda n=n: (lambda w, g: (w*.5, [(s, bouge(c, lambda p: (p[0]*.5, p[1]*.5))) for s, c in g]))(*CH[n](True))
