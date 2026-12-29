"""Les capitales. Chaque lettre est un morceau de la cathédrale, et chacune a sa propre composition."""
from atelier import *
L = {}
def _l(g):
    o = []
    for P in g: o += [P] if P and isinstance(P[0], tuple) else _l(P)
    return o
def plus(*g): return [('+', p) for p in _l(g)]
def fin(*g): return [('f', p) for p in _l(g)]
def moins(*g): return [('-', p) for p in _l(g)]
def lettre(n):
    def f(fn): L[n] = fn; return fn
    return f
def trefle(x, ys, h, r, sens=1, b=14, ks=.5, ku=.5, bas=-95, e=T, jeu=.965):
    """tête trilobée sous une ogive : le lobe du haut touche les deux arcs, les lobes de côté se glissent dessous"""
    d, q, wi = r-h, r-e/2, h-e/2; s, u = ks*wi, ku*wi; yt = ys+sqrt((q-u-t/2+8)**2-d*d)
    bord = lambda y: (sqrt(q*q-(y-ys)**2)-d if y > ys else wi)-s-t/2+8
    lo, hi = ys-2*wi, yt
    for _ in range(50):
        y2 = (lo+hi)/2
        if hypot(bord(y2), yt-y2) > jeu*(s+u): lo = y2
        else: hi = y2
    xs = bord(y2); C = [(x+xs, y2, s), (x, yt, u), (x-xs, y2, s)]
    P = lobes(C, (x, y2+.3*(yt-y2)), t, debut=bas, fin=180-bas, bourgeon=b)
    for k in (1, -1): a = radians(bas); P.append(rond((x+k*(xs+s*cos(a)), y2+s*sin(a)), t/2+3))
    return P if sens > 0 else [bascule(p, ys) for p in P]
def corbeau(xi, y, cote, l=k_(44), hh=74):
    """petit cul-de-lampe sous le départ d'un arc"""
    return poly((xi-cote*12, y+2), (xi+cote*l, y+2), (xi+cote*l, y-14), (xi-cote*2, y-hh), (xi-cote*12, y-hh))

class Pierre:
    """accumule le verre, la grosse pierre, sa moulure creusée, et le remplage fin"""
    def __init__(s, T=T, G=G): s.c, s.p, s.g, s.f, s.v, s.e, s.T, s.G = [], [], [], [], [], [], T, G
    def fige(s): """ce qui vient après passera devant"""; s.c += plus(s.p)+moins(s.g); s.p, s.g = [], []; return s
    def pilier(s, x, y1, y0=0, socle=True, haut=None, d=40, joint=False):
        s.p.append(barre((x, y0), (x, y1), s.T))
        if socle: s.p.append(pied(x, s.T, y0, d))
        b = y0+HP if socle else y0-2; s.g.append(barre((x, b), (x, y1+2), s.G) if joint else lancette(x, b, haut or y1+2, s.G)); return s      # joint : la moulure continue dans l'arc du dessus
    def arche(s, x, ys, h, r, sens=1, m=None):
        s.p += ogive(x, ys, h, r, s.T, sens, m); s.g += ogive(x, ys, h, r, s.G, sens, m); return s
    def barre(s, p, q, e=None, g=True, bout=0):
        s.p.append(barre(p, q, e or s.T, bout))
        if g: s.g.append(barre(p, q, s.G, bout+1))
        return s
    def anneau(s, c, r, a, b, e=None, g=True):
        s.p.append(anneau(c, r, a, b, e or s.T))
        if g: s.g.append(anneau(c, r, a-.2, b+.2, s.G))
        return s
    def coupe(s, x, y, r, dy, cote=1, g=1):
        """dans les grasses, le trait s'arrête sous la bague : on enlève le bout qui dépasserait de la fleur"""
        a = g*asin(dy/r); d = -g*(r-sqrt(r*r-dy*dy)); b = s.T/2+64; c = lambda u: (x+d+u*cos(a)+10*sin(a), y+u*sin(a)-10*cos(a)); q = poly(c(-b), c(b), (x+b, y-dy-24), (x-b, y-dy-24)); s.fige(); s.g.append(q if cote > 0 else bascule(q, y)); return s.fige()
    def fin(s, *g): s.f += _l(g); return s
    def plus(s, *g): s.p += _l(g); return s
    def moins(s, *g): s.g += _l(g); return s
    def entaille(s, *g): """un creux par-dessus le remplage"""; s.e += _l(g); return s
    def verre(s, *g): s.v += _l(g); return s
    def out(s, w, dernier=()): return w, [('v', p) for p in s.v]+s.c+plus(s.p)+moins(s.g)+fin(s.f)+[('e', p) for p in _l(s.e)]+plus(*dernier)
def baie(x, y0, y1, h, r, sens2=False, m=None):
    """la forme pleine d'une fenêtre : ogive en haut, et en bas si sens2 ; m='d' : la moitié droite"""
    al = degrees(acos((r-h)/r)); P = arc((x-(r-h), y1), r, 0, al)
    P += [('L', (x, y0-(haut_ogive(h, r) if sens2 else 0)))] if m else arc((x+(r-h), y1), r, 180-al, 180, 'L')+([('L', (x-h, y0))])
    if sens2: P += arc((x+(r-h), y0), r, 180, 180+al, 'L') if not m else []; P += arc((x-(r-h), y0), r, -al, 0, 'L')
    else: P += [('L', (x+h, y0))]
    return P+[('Z',)]
def perce(c, R, n, a0=90, k=.42, q=.25):
    """n trous ronds dans un disque : le trèfle percé dans la pierre"""
    return [rond((c[0]+R*k*cos(radians(a0+360*i/n)), c[1]+R*k*sin(radians(a0+360*i/n))), R*q) for i in range(n)]
def sommet(ys, h, r, e): """où s'arrête un pilier sous sa demi-ogive : dans la pierre, avant la moulure"""; return ys+sqrt((r-.22*e)**2-(r-h+e/2)**2)
def goutte(x, y, l, h):
    """une goutte pendue : ronde en bas, pointue en haut"""
    q = l/2; d = h-q; a = degrees(acos(q/d)); return arc((x, y-d), q, 90-a, -270+a)+[('L', (x, y)), ('Z',)]
def toit_bas(y, e=T, d=18): """le bas d'un chaperon dont la pointe est à y"""; return y-(e/2+d_(d))*tan(radians(60))-52
def serre(h, k, ma, m, r0):
    """le rayon des ogives d'un s : assez court pour laisser à la courbe du milieu k fois sa largeur, ma = la ligne d'axe, m = le milieu"""
    a = m-ma-k*h; return min(r0, (a*a+h*h)/(2*h))
def corps(h, r): a = haut_ogive(h, r); return a, MH+a, H-MH-a

@lettre('A')
def _(nu=False):
    P = Pierre(); g = radians(65); h = l_(318); x = h+T/2+30; w = h+T/2; top = H; ye = top-w*tan(g); wi = h-T/2
    it = top-T/cos(g); ie = it-wi*tan(g)
    P.plus(poly((x-w, 0), (x-w, ye), (x, top), (x+w, ye), (x+w, 0), (x+wi, 0), (x+wi, ie), (x, it), (x-wi, ie), (x-wi, 0)), pied(x-h), pied(x+h))
    m = T/2/cos(g); e2 = G/2/cos(g); mt = top-m; me = lambda dx: mt-dx*tan(g)
    P.moins(poly((x-h-G/2, HP), (x-h-G/2, me(h+G/2)+e2), (x, mt+e2), (x+h+G/2, me(h+G/2)+e2), (x+h+G/2, HP), (x+h-G/2, HP), (x+h-G/2, me(h-G/2)-e2), (x, mt-e2), (x-h+G/2, me(h-G/2)-e2), (x-h+G/2, HP)))
    lg = hypot(w, top-ye); cr = []
    for f in (.1, .36, .62):
        o = (x-w+f*w, ye+f*(top-ye)); c = crochet(o, 65, .98); cr += c+[miroir(p, x) for p in c]
    P.plus(cr, [] if nu else fleuron((x, top-34), 1.02))
    r = 1.2*h; e = e_(62); ys = 330; hh = h-T/2+10; r = 1.15*hh; P.plus(ogive(x, ys, hh, r, e)); ya = ys+sqrt((r+e/2)**2-(r-hh)**2)
    c = cos(g); R = c*(it-ya)/(1+c); yc = ya+R; R = R-t/2+9
    P.fin(anneau((x, yc), R, 0, 360, t), foil_dans((x, yc), R-t/2, .9, 3, 90, t*13/18, m=15.59)); P.fin(trefle(x, ys, hh, r, e=e, b=16)); P.plus(corbeau(x-wi, ys, 1), corbeau(x+wi, ys, -1)); P.verre(poly((x-wi-16, 0), (x-wi-16, ie), (x, it+20), (x+wi+16, ie), (x+wi+16, 0)))
    return P.out(2*x)

def coin(P, x, ys, h, r, cote=1, sens=1):
    """la moulure du pilier rejoint celle de la demi-ogive, en onglet"""
    q = [barre((x, ys), (x, ys+sens*(haut_ogive(h, r)-P.G*.3)), P.G), pointe(x, ys, h, r, P.G, sens)]; P.g += q if cote > 0 else [miroir(z, x) for z in q]; return P
def fut(P, x, h, r, ys, sens=1):
    """le pilier d'une lettre à demi-ogive, pointe comprise"""
    P.plus(pointe(x, ys, h, r, T, sens)); return coin(P, x, ys, h, r, 1, sens)
def cale(C, o, R, e):
    """pousse des lobes vers la gauche juste assez pour qu'aucun ne traverse la moulure de l'arc (centre o, rayon R)"""
    for dx in range(0, 60):
        if all(hypot(x-dx-o[0], y-o[1])+r+e/2 <= R for x, y, r in C): break
    return [(x-dx, y, r) for x, y, r in C]
@lettre('B')
def _():
    P = Pierre(); x = T/2; m = 742; h1, h2 = l_(246), l_(284); j1, j2 = jour(h1, 246), min(jour(h2, 284), max(1, (h2-T/2-t/2-G/2)/194) if T < 124 else 1); q1, q2 = (H-MH-m)/2, (m-MH)/2; P.plus(barre((x, H-sommet(H-MH-q2, h2, rayon(h2, q2), T)), (x, sommet(m+q1, h1, rayon(h1, q1), T)), T))
    for h, a, b in ((h1, m, H-MH), (h2, MH, m)):
        q = (b-a)/2; r = rayon(h, q); P.arche(x, a+q, h, r, 1, 'd').arche(x, a+q, h, r, -1, 'd').verre(baie(x, a+q, a+q, h, r, True, 'd')); fut(P, x, h, r, a+q, 1 if b > 1000 else -1)
    P.g.append(barre((x, 70), (x, H-70), G))
    y = (m+H-MH)/2; xi = x+h1-T/2+6; j1 = min(j1, 1.06); s = 78*j1; bord = lambda h, q: rayon(h, q)-T/2+.75*(T-G)/2; P.fin(lobes(cale([(xi-s, y-75*j1, s), (xi-s, y+75*j1, s)], (x+h1-rayon(h1, q1), y), bord(h1, q1), t), (x, y), t, debut=-140, fin=140, bourgeon=15, bouts=t/2+3))
    y = (MH+m)/2; xi = x+h2-T/2+6; s = 80*j2; P.fin(lobes(cale([(xi-s-50*j2, y-140*j2, 74*j2), (xi-s, y, s), (xi-s-50*j2, y+140*j2, 74*j2)], (x+h2-rayon(h2, q2), y), bord(h2, q2), t), (x, y), t, debut=-150, fin=150, bourgeon=15, bouts=t/2+3))
    return P.out(x+h2+T/2)

@lettre('O')
def _():
    P = Pierre(); h = l_(262); r = 2*h; x = h+T/2; a, y0, y1 = corps(h, r)
    P.arche(x, y1, h, r).arche(x, y0, h, r, -1)
    for s in (1, -1): P.barre((x+s*h, y0), (x+s*h, y1), bout=1)
    R = h-T/2-t/2+8; P.fin(rosace((x, H/2), R, 6, t*.92))
    P.fin(trefle(x, y1+46, h, r, 1, bas=-60), trefle(x, y0-46, h, r, -1, bas=-60)); P.verre(baie(x, y0, y1, h, r, True)); return P.out(2*x)

@lettre('D')
def _():
    P = Pierre(); x = T/2; h = l_(416); r = 1.6*h; a, y0, y1 = corps(h, r); s_ = sommet(y1, h, r, T); P.plus(barre((x, H-s_), (x, s_), T))
    P.arche(x, y1, h, r, 1, 'd').arche(x, y0, h, r, -1, 'd').barre((x+h, y0), (x+h, y1), bout=1); fut(P, x, h, r, y1); fut(P, x, h, r, y0, -1); P.verre(baie(x, y0, y1, h, r, True, 'd')); P.g.append(barre((x, 70), (x, H-70), G))
    xi = x+h-T/2+6; j = jour(h, 416); s = 92*j; C = [(xi-s-84*j, H/2-3*84*j, s-6*j), (xi-s-6*j, H/2-88*j, s), (xi-s-6*j, H/2+88*j, s), (xi-s-84*j, H/2+3*84*j, s-6*j)]
    P.fin(lobes(C, (x+T/2, H/2), t, debut=-150, fin=150, bourgeon=17, bouts=t/2+4)); return P.out(x+h+T/2)

@lettre('H')
def _(nu=False):
    P = Pierre(); x0, x1 = T/2+30, T/2+30+486+2*l_(0); yt = 1000; dev = []
    for x in (x0, x1):
        if nu: P.pilier(x, HT, haut=HT).plus(chaperon(x, H+16)); continue
        P.pilier(x, yt, haut=yt-30); a, b, c = clocheton(x, yt); P.plus(a); P.moins(b); dev += c
    a, b, ya, yb = x0+T/2-4, x1-T/2+4, 520, 812; m, y = (a+b)/2, (ya+yb)/2
    P.plus(barre((a, ya), (b, ya), e_(44)), barre((a, yb), (b, yb), e_(44))); P.verre(barre((a, y), (b, y), yb-ya))
    q = (yb-ya-e_(44))/2; z = (b-a)/2-q-9.05*t/36-.4*t+14.45*t/36; P.fin(foil_dans((m, y), q, .77, 4, 0, t, 13, 9.05), anneau((a, y), z, -90, 90, t*.8), anneau((b, y), z, 90, 270, t*.8)); return P.out(x1+T/2+30, dev)

@lettre('I')
def _(nu=False):
    P = Pierre(); x = T/2+42; yt = 1000;
    if nu: P.pilier(x, HT, haut=HT).plus(chaperon(x, H+16)); return P.out(2*x)
    P.pilier(x, yt, haut=yt-30); a, b, c = clocheton(x, yt); P.plus(a); P.moins(b); return P.out(2*x, c)

def pendentif(x):
    """la petite clef qui pend au bout d'une corniche"""
    a = e_(33); return [poly((x-a, H-c_(60)), (x+a, H-c_(60)), (x+a, H-206), (x, H-240), (x-a, H-206))]+bouton((x, H-224), (x, 0), 18)
@lettre('T')
def _():
    P = Pierre(); x = l_(312); P.pilier(x, H-c_(40), haut=H-110); e = e_(48); r = x-T/2-51+e/2
    P.plus(poly((0, H), (2*x, H), (2*x, H-c_(40)), (2*x-18, H-c_(62)), (2*x-18, H-c_(92)), (18, H-c_(92)), (18, H-c_(62)), (0, H-c_(40))))
    for s in (1, -1):
        f = (lambda p: p) if s > 0 else (lambda p: miroir(p, x)); cx = x+T/2-e/2+r; cy = H-c_(70)-r
        P.plus(f(anneau((cx, cy), r, 90, 180, e)), [f(q) for q in pendentif(2*x-51)])
        k = r/223; u = r-e/2-t/2+8; g = lambda s: ((s-u, 26*k), (-84*k, u-s)); a, b = 30, 120
        for _ in range(40): s_ = (a+b)/2; a, b = (s_, b) if hypot(g(s_)[0][0]-g(s_)[1][0], g(s_)[0][1]-g(s_)[1][1]) > 2.2285*s_ else (a, s_)
        P.fin([f(q) for q in lobes([(cx+z[0], cy+z[1], s_) for z in g(s_)], (cx+30, cy-30), t, debut=-90, fin=20, bourgeon=13, bouts=t/2+3)])
    return P.out(2*x)

@lettre('N')
def _():
    P = Pierre(); x0, x1 = T/2+30, T/2+30+452+2*l_(0); ya, yb = H-150, 96; s = degrees(atan2(yb-ya, x1-x0)); e = T*.94
    P.barre((x0, ya), (x1, yb), e); u = (cos(radians(s)), sin(radians(s))); n = (-u[1], u[0]); lg = hypot(x1-x0, yb-ya)
    for f in (.17, .295, .42): P.plus(crochet((x0+f*lg*u[0]+n[0]*(e/2-4), ya+f*lg*u[1]+n[1]*(e/2-4)), s, .92))
    P.fige().pilier(x0, HT, haut=HT).pilier(x1, HT, haut=HT).plus(chaperon(x0, H+16), chaperon(x1, H+16)); return P.out(x1+T/2+30)

@lettre('M')
def _():
    P = Pierre(); h = l_(184); r = 2.2*h; a = haut_ogive(h, r); y = H-MH-a; x = [T/2+30+2*h*i for i in range(3)]
    for u in x: P.pilier(u, y, joint=True)
    P.arche(x[0]+h, y, h, r).arche(x[1]+h, y, h, r).verre(baie(x[0]+h, 0, y, h, r), baie(x[1]+h, 0, y, h, r)).fin(trefle(x[0]+h, y, h, r), trefle(x[1]+h, y, h, r)); return P.out(x[2]+T/2+30)

def feuille(P, o, a, k=1.5):
    P.plus(crochet(o, a, k))
def console(P, x, xr, haut=True, f=None, e=e_(62), pend=True):
    """un bras : bandeau, écoinçon porté par un arc, pendentif au bout ; f : le remplage sous l'arc"""
    r = xr-51-x-T/2+e/2; cx = x+T/2-e/2+r; cy = H-c_(70)-r; Q = [poly((x, H), (xr, H), (xr, H-c_(40)), (xr-18, H-c_(62)), (xr-18, H-c_(92)), (x, H-c_(92))), anneau((cx, cy), r, 90, 180, e)]
    if pend: Q += pendentif(xr-51)
    F = f(cx, cy, r, e) if f else []
    if not haut: Q, F = [bascule(q, H/2) for q in Q], [bascule(q, H/2) for q in F]
    P.plus(Q).fin(F)
def festonne(n, b=14): return lambda cx, cy, r, e: festons((cx, cy), r-e/2, n, 92, 180, t, b)
def bouche(P, x, h, ys, bas):
    """rayon d'une ogive renversée dont la pointe du dehors tombe à y = bas"""
    a = P.T/2; Y = ys-bas; return (Y*Y+h*h-a*a)/(2*(a+h))
def terminal(P, x, y, cote=1, r=None, dy=0, g=1):
    """collier et fleur au bout d'un arc qui descend (cote 1) ou qui monte (-1) ; dans les grasses l'arc s'arrête dy plus tôt, et le collier suit sa pente (g = -1 : l'arc tourne de l'autre côté)"""
    Q = [poly((x-T/2-14, y+6), (x+T/2+14, y+6), (x+T/2+14, y-22), (x+T/2-6, y-40), (x-T/2+6, y-40), (x-T/2-14, y-22))]; F = fleur_pendante((x, y-34))
    if dy: P.coupe(x, y, r, dy, cote, g); a = g*asin(dy/r); d = g*(sqrt(r*r-dy*dy)-r); Q = [pose(bouge(q, lambda p: (p[0]-x, p[1]-y+16)), (x+d, y-16), degrees(a)) for q in Q]; F = [pose(bouge(q, lambda p: (p[0]-x, p[1]-y+16)), (x+d*.6, y-16), degrees(a)*.5) for q in F]
    Q += F; P.plus(Q if cote > 0 else [bascule(q, y) for q in Q])
@lettre('C')
def _():
    P = Pierre(); h = l_(262); r = 2*h; x = h+T/2; a, y0, y1 = corps(h, r); P.arche(x, y1, h, r).arche(x, y0, h, r, -1).barre((x-h, y0), (x-h, y1), bout=1)
    terminal(P, x+h, y1+GRAS*1.3, r=r, dy=GRAS*1.3); terminal(P, x+h, y0-GRAS*1.3, -1, r, GRAS*1.3); R = 112; yc = y1+sqrt((r-T/2-R)**2-(r-h)**2)
    for y in (yc, H-yc): P.fin(anneau((x, y), R-t/2+8, 0, 360, t*.9), foil_dans((x, y), R-.95*t+8, .76, 4, 0, t*2/3, 9, 5.05)).verre(rond((x, y), R))
    return P.out(2*x)

def fleur_pendante(o, k=1):
    P = [petale((0, 14), (0, -132), 60)]
    for s in (1, -1): P += [petale((0, 6), (s*76, -78), 46), petale((0, 0), (s*92, -22), 38), rond((s*70, -66), 14)]
    return [pose(p, o, 0, k_(k)) for p in P]
@lettre('E')
def _():
    P = Pierre(); x = T/2+6; xr = x+T/2+330; P.plus(barre((x, 0), (x, H), T))
    for k in (True, False): console(P, x, xr, k, lambda cx, cy, r, e: bouton((cx+(r-e/2-5)*cos(radians(135)), cy+(r-e/2-5)*sin(radians(135))), (cx, cy), 24), e_(48))
    P.g.append(barre((x, 60), (x, H-60), G)); y = H/2; P.barre((x, y), (x+T/2+190, y), e_(88)).plus(fleur_couchee((x+T/2+186, y), 1.1)); return P.out(xr)

def fleur_couchee(o, k=1): return [pose(p, o, 90, k) for p in fleur_pendante((0, 0))]
@lettre('F')
def _():
    P = Pierre(); x = T/2+30; xr = x+T/2+346; P.pilier(x, H-20, haut=H-130).plus(poly((x-T/2-18, H), (x+T, H), (x+T, H-c_(92)), (x-T/2, H-c_(92)), (x-T/2, H-c_(62)), (x-T/2-18, H-c_(40)))); console(P, x, xr, True, festonne(2), e_(48))
    y = 700; P.barre((x, y), (x+T/2+184, y), e_(76)); q = 104
    for s in (1, -1): P.fin(anneau((x+T/2+q-t/2, y-s*(e_(38)+q-t/2)), q, 90 if s > 0 else 180, 180 if s > 0 else 270, t))
    P.plus(bouton((x+T/2+178, y), (9999, y), 40)).entaille(barre((x, y), (x+T/2+150, y), G)); return P.out(xr)

@lettre('G')
def _():
    P = Pierre(); h = l_(262); r = 2*h; x = h+T/2; a, y0, y1 = corps(h, r); P.arche(x, y1, h, r).arche(x, y0, h, r, -1).barre((x-h, y0), (x-h, y1), bout=1).barre((x+h, y0), (x+h, max(560, toit_bas(712)+4)), bout=1)
    terminal(P, x+h, y1+GRAS*1.7, r=r, dy=GRAS*1.7); P.plus(chaperon(x+h, 712)).barre((x+70, 500), (x+h-T/2+2, 500), e_(76)).plus(bouton((x+78, 500), (-999, 500), 36))
    R = 128; yc = y0-sqrt((r-T/2-R)**2-(r-h)**2); q = R-t/2+8
    P.fin(anneau((x, yc), q, -222, 42, t), *[bouton((x+s*q*cos(radians(42)), yc+q*sin(radians(42))), (x, yc+60), 17) for s in (1, -1)]); return P.out(2*x)

@lettre('J')
def _():
    P = Pierre(); h = l_(196); r = 1.9*h; a = haut_ogive(h, r); y0 = MH+a; x = h+T/2+20; P.arche(x, y0, h, r, -1).barre((x+h, y0), (x+h, HT), bout=1).plus(chaperon(x+h, H+16)); terminal(P, x-h, y0, -1); return P.out(x+h+T/2+20)

@lettre('K')
def _():
    P = Pierre(); x = T/2+30; h = l_(402); m = 730; r1 = rayon(h, HT-m); yb = 190; r2 = rayon(h, m-yb)
    P.arche(x, HT, h, r1, -1, 'd').arche(x, yb, h, r2, 1, 'd').barre((x+h, 0), (x+h, yb), g=False).plus(pied(x+h), chaperon(x+h, H+16))
    for k in (12, 27, 42): c = (x+h-r2, yb); R = r2+T/2-4; P.plus(crochet((c[0]+R*cos(radians(k)), c[1]+R*sin(radians(k))), k+90, .88, -1))
    P.fige().pilier(x, HT, haut=HT).plus(chaperon(x, H+16)); return P.out(x+h+T/2+40)

@lettre('L')
def _():
    P = Pierre(); x = T/2+30; xr = x+T/2+350; P.pilier(x, HT, haut=HT).plus(chaperon(x, H+16)); P.plus(poly((x, 0), (xr, 0), (xr, c_(44)), (xr-20, c_(80)), (xr-20, c_(98)), (xr-34, c_(122)), (x, c_(122))))
    P.moins(barre((x+T/2+26, c_(62)), (xr-46, c_(62)), G))
    for i in range(3): P.plus(fleuron((x+T/2+68+i*108, c_(122)-10), .58))
    return P.out(xr)

def fleur_crete(o, k=1): return [pose(p, o, 180, k) for p in fleur_pendante((0, 0))]
def panse(P, x, h, b):
    q = (H-MH-b)/2; r = rayon(h, q); P.arche(x, b+q, h, r, 1, 'd').arche(x, b+q, h, r, -1, 'd').plus(pointe(x, b+q, h, r, T)); P.verre(baie(x, b+q, b+q, h, r, True, 'd')); return b+q, r
@lettre('P')
def _():
    P = Pierre(); x = T/2+30; h = l_(344); y, r = panse(P, x, h, 520); P.pilier(x, sommet(y, h, r, T), joint=True); coin(P, x, y, h, r); w = h-T; R = w/2+t/2; c = (x+T/2+w/2, y)
    P.fin(anneau(c, w/2-t/2+10, 0, 360, t), foil_dans(c, w/2-t+10, .64, 5, 90, t*2/3, m=12.79)); return P.out(x+h+T/2)
@lettre('R')
def _():
    P = Pierre(); x = T/2+30; h = l_(338); m = 640; y, r = panse(P, x, h, m); hl = l_(384); yb = 170; r2 = rayon(hl, m+30*min(1, q_)-yb)
    P.arche(x, yb, hl, r2, 1, 'd').barre((x+hl, 0), (x+hl, yb), g=False).plus(pied(x+hl)); P.fin(festons((x+hl-r2, yb), r2-T/2, 3, 6, 60, t*.85, 12))
    w = h-T; P.fin(triskele((x+T/2+w/2, y), w/2-t/2+10, t*.86)); P.fige().pilier(x, sommet(y, h, r, T), joint=True); coin(P, x, y, h, r); return P.out(x+hl+T/2+40)

@lettre('Q')
def _():
    P = Pierre(); h = l_(262); r = 2*h; x = h+T/2; a, y0, y1 = corps(h, r); P.arche(x, y1, h, r).arche(x, y0, h, r, -1)
    for s in (1, -1): P.barre((x+s*h, y0), (x+s*h, y1), bout=1)
    wi = h-T/2; hh = wi/2+t/4+2; ys = 640; rr = 2*hh; bas_ = lambda e: y0-sqrt((r-e/2)**2-(r-h)**2); P.fin(barre((x, (bas_(T)+bas_(G))/2), (x, ys), t), [z for s in (1, -1) for z in ogive(x+s*hh, ys, hh, rr, t)]); ya = ys+haut_ogive(hh, rr)
    a, b = 60, wi
    for _ in range(40):                          # la rose touche les deux lancettes en bas et la pierre sur les côtés
        R = (a+b)/2; yc = ya+R-14*min(1, t/36); a, b = (R, b) if hypot(r-h, max(0, yc-y1))+R+t/2 < r-T/2+4*t/36 else (a, R)
    P.fin(anneau((x, yc), R, 0, 360, t), foil_dans((x, yc), R-t/2, .55, 6, 90, t*13/18, m=9.62))
    P.plus(petale((x+96, 104), (x+h+158, -196), T)); P.moins(petale((x+146, 58), (x+h+122, -160), k_(24))); P.verre(baie(x, y0, y1, h, r, True)); return P.out(2*x+40)
@lettre('U')
def _():
    P = Pierre(); h = l_(246); r = 1.9*h; a = haut_ogive(h, r); y0 = MH+a; x = h+T/2+16; P.arche(x, y0, h, r, -1)
    for s in (1, -1): P.barre((x+s*h, y0), (x+s*h, HT), bout=1).plus(chaperon(x+s*h, H+16))
    P.fin(trefle(x, y0, h, r, -1, bas=-128, ks=.44, ku=.56)); return P.out(2*x)

@lettre('V')
def _():
    P = Pierre(); h = l_(290); ys = HT; x = h+T/2+16; r = bouche(P, x, h, ys, -30); P.arche(x, ys, h, r, -1)
    for s in (1, -1): P.plus(chaperon(x+s*h, H+16))
    yc = 960; w = sqrt((r-T/2)**2-(ys-yc)**2)-(r-h)+8; rr = 1.25*w; P.fin(ogive(x, yc, w-t/2, rr, t*1.1), [rond((x+s*(w-t/2-2), yc-4), k_(27)) for s in (1, -1)]); yh = yc+haut_ogive(w-t/2, rr)-t*.4       # la clef pendante : un petit arc entre les deux bras, une goutte de pierre au milieu
    P.fin(poly((x-k_(15), yh), (x+k_(15), yh), (x+k_(15), yh-90), (x-k_(15), yh-90)), poly((x-k_(34), yh-62), (x+k_(34), yh-62), (x+k_(46), yh-80), (x+k_(46), yh-96), (x+k_(26), yh-112), (x-k_(26), yh-112), (x-k_(46), yh-96), (x-k_(46), yh-80)))
    P.fin(goutte(x, yh-100, 116, 300)).entaille(goutte(x, yh-206, 42, 134)); return P.out(2*x)

@lettre('W')
def _():
    P = Pierre(); h = l_(206); ys = HT; x = h+T/2+16; r = bouche(P, x, h, ys, -40)
    for i in (0, 1): P.arche(x+2*h*i, ys, h, r, -1)
    for i in range(3): P.plus(chaperon(x-h+2*h*i, H+16))
    return P.out(4*h+T+32)

@lettre('X')
def _():
    P = Pierre(); h = l_(270); x = h+T/2+30; m = H/2; r = rayon(h, m-150)
    for s in (1, -1): P.arche(x+0, 150, h, r, 1, 'd' if s > 0 else 'g').arche(x, H-150, h, r, -1, 'd' if s > 0 else 'g')
    for s in (1, -1): P.barre((x+s*h, 0), (x+s*h, 150), g=False).plus(pied(x+s*h)).plus(barre((x+s*h, H-150), (x+s*h, HT+10), T), chaperon(x+s*h, H+16))
    P.fige().plus(rond((x, m), d_(128))).moins(rond((x, m), d_(100))).fige().plus(rond((x, m), d_(84))).moins([rond((x+d_(36)*cos(radians(k)), m+d_(36)*sin(radians(k))), d_(25)) for k in (0, 90, 180, 270)]); return P.out(2*x)
@lettre('Y')
def _(nu=False):
    P = Pierre(); h = l_(282); m = 560; x = h+T/2+16; ys = HT; r = rayon(h, ys-m); P.arche(x, ys, h, r, -1)
    for s in (1, -1): P.plus(chaperon(x+s*h, H+16))
    yc = 1070; w = sqrt((r-T/2)**2-(ys-yc)**2)-(r-h)-t/2+8; P.fin(ogive(x, yc, w, 1.5*w, t), ogive(x, yc, w, r*.52, t, -1) if T > 100 else [], [] if nu else [pose(q, (x, yc+haut_ogive(w, 1.5*w)-34), 0, .8) for q in fleuron((0, 0))])
    P.plus(barre((x, 0), (x, m), T), pied(x)); P.g.append(lancette(x, HP, m+10, G)); return P.out(2*x)

@lettre('Z')
def _():
    P = Pierre(); w = 540+l_(0); e = T*.94; v = 18+59*e/116.56; a, b = (w-v, H-c_(60)), (v, c_(60)); P.barre(b, a, e)
    Q = [poly((0, H), (w, H), (w, H-c_(40)), (w-18, H-c_(62)), (w-18, H-c_(104)), (18, H-c_(104)), (18, H-c_(62)), (0, H-c_(40))), poly((0, 0), (w, 0), (w, c_(40)), (w-18, c_(62)), (w-18, c_(104)), (18, c_(104)), (18, c_(62)), (0, c_(40)))]
    s = 74; y = H-c_(104)-s-t/2+8; F = lobes([(18+3*s*.97+t/2, y, s), (18+s+t/2, y, s)], (18+2*s, 0), t, debut=-24, fin=204, bourgeon=15, bouts=t/2+3)
    P.fin(F, [bouge(z, lambda p: (w-p[0], H-p[1])) for z in F]).fige().plus(Q); return P.out(w)

@lettre('S')
def _():
    P = Pierre(); h = 250+.2*GRAS+.1*min(0, T-124); m = H/2; r = serre(h, .97, MH, m, 2*h); x = h+T/2; a, yb, ya = corps(h, r); dy = GRAS*1.6; R = ((ya-m)**2+h*h)/(2*h); al = degrees(atan2(ya-m, R-h))
    P.arche(x, ya, h, r).arche(x, yb, h, r, -1).anneau((x-h+R, ya), R, 179.7, 180.3+al).anneau((x+h-R, yb), R, -.3, al+.3)
    o = (x+h-(r-sqrt(r*r-dy*dy)), ya+dy+2); P.coupe(x+h, ya+dy+2, r, dy) if GRAS else P.fige(); tetes, creux = gargouille(o, .92); tetes = tetes+[pose(barre((0, 10), (0, -30), T), o, degrees(asin(dy/r)))]; terminal(P, x-h, yb-dy, -1, r, dy, -1); P.plus(tetes).moins(creux); return P.out(2*x+20)
def gargouille(o, k=1):
    """la gargouille : gueule ouverte, oreille couchée, crinière ; o = la nuque"""
    k = k_(k); P = [barre((0, 2), (0, -30), T/k), rond((-10, -40), 76), petale((40, 22), (-200, -30), 116), petale((34, -66), (-138, -158), 66), petale((20, 0), (96, -128), 62), petale((30, -30), (62, -196), 60), petale((10, 4), (124, -52), 50)]
    P += [poly((-150, -52), (-124, -56), (-140, -92)), poly((-104, -62), (-80, -66), (-94, -100))]
    C = [petale((-84, -14), (-30, 14), 26)]
    return [pose(p, o, 0, k) for p in P], [pose(p, o, 0, k) for p in C]

