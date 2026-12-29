"""Règle et compas : tout est fait de droites et d'arcs de cercle, en unités de fonte (y vers le haut).
Une lettre est une liste de couches (signe, contour) : '+' ajoute de la pierre, '-' creuse."""
from math import cos, sin, radians, degrees, sqrt, acos, asin, atan2, pi, tan, hypot
from graisses import T, t, G, TB, GB, f_, q_, e_, c_, k_, d_, l_, lb, jour, GRAS, MH, MX          # T : la pierre du premier ordre (la lettre) ; t : la pierre fine (le remplage) ; G : la moulure

H, X = 1400, 900

# --- contours : listes de commandes M L C Z
def arc(c, r, a0, a1, debut='M', n=1):
    """arc de cercle en cubiques, de a0 à a1 (degrés)"""
    n = max(n, int(abs(a1-a0)/60+.999)); d = radians((a1-a0)/n); k = 4/3*tan(d/4)*r
    P = lambda a: (c[0]+r*cos(a), c[1]+r*sin(a)); a = radians(a0); p = P(a); o = [(debut, p)]
    for _ in range(n):
        b = a+d; q = P(b)
        o.append(('C', (p[0]-k*sin(a), p[1]+k*cos(a)), (q[0]+k*sin(b), q[1]-k*cos(b)), q)); a, p = b, q
    return o
def poly(*pts): return [('M', pts[0])]+[('L', p) for p in pts[1:]]+[('Z',)]
def rond(c, r): return arc(c, r, 0, 360)+[('Z',)]
def anneau(c, r, a0, a1, e):
    return arc(c, r+e/2, a0, a1)+arc(c, r-e/2, a1, a0, 'L')+[('Z',)]
def barre(p, q, e, bout=0):
    d = hypot(q[0]-p[0], q[1]-p[1]); u = ((q[0]-p[0])/d, (q[1]-p[1])/d); n = (-u[1]*e/2, u[0]*e/2)
    p = (p[0]-u[0]*bout, p[1]-u[1]*bout); q = (q[0]+u[0]*bout, q[1]+u[1]*bout)
    return poly((p[0]+n[0], p[1]+n[1]), (q[0]+n[0], q[1]+n[1]), (q[0]-n[0], q[1]-n[1]), (p[0]-n[0], p[1]-n[1]))
def petale(p, q, l, n_=1):
    """feuille pointue : deux arcs de cercle de p à q, large de l ; n_ : en combien de morceaux au moins"""
    d = hypot(q[0]-p[0], q[1]-p[1]); f = l/2; r = (d*d/4+f*f)/(2*f); m = ((p[0]+q[0])/2, (p[1]+q[1])/2)
    u = ((q[0]-p[0])/d, (q[1]-p[1])/d); n = (-u[1], u[0]); o = []
    for s in (1, -1):
        c = (m[0]-s*n[0]*(r-f), m[1]-s*n[1]*(r-f)); A, B = (p, q) if s == 1 else (q, p)
        a0 = degrees(atan2(A[1]-c[1], A[0]-c[0])); a1 = degrees(atan2(B[1]-c[1], B[0]-c[0]))
        while a1-a0 > 180: a1 -= 360
        while a1-a0 < -180: a1 += 360
        o += arc(c, r, a0, a1, 'M' if s == 1 else 'L', n_)
    return o+[('Z',)]
def bouge(P, f): return [(c[0],)+tuple(f(p) for p in c[1:]) for c in P]
def miroir(P, x=0): return bouge(P, lambda p: (2*x-p[0], p[1]))
def bascule(P, y): return bouge(P, lambda p: (p[0], 2*y-p[1]))
def pose(P, o, a=0, k=1):
    c, s = cos(radians(a)), sin(radians(a)); return bouge(P, lambda p: (o[0]+k*(c*p[0]-s*p[1]), o[1]+k*(s*p[0]+c*p[1])))

# --- l'ogive : deux arcs dont les centres sont sur la ligne de naissance
def haut_ogive(h, r): return sqrt(2*r*h-h*h)
def rayon(h, haut): return (haut*haut+h*h)/(2*h)
def ogive(x, ys, h, r, e, sens=1, moitie=None):
    """arc brisé d'épaisseur e, axe x, demi-largeur h (à l'axe du trait), naissance ys ; moitie : 'd' ou 'g'"""
    R, q = r+e/2, r-e/2; d = r-h; aR = degrees(acos(d/R)); aq = degrees(acos(d/q)); D, G_ = (x-d, ys), (x+d, ys); z = .3      # z : un cheveu de plus sous la naissance, pour que les morceaux se soudent
    if moitie: P = arc(D, R, -z, aR)+arc(D, q, aq, -z, 'L')+[('Z',)]; P = P if moitie == 'd' else miroir(P, x)
    else: P = arc(D, R, -z, aR)+arc(G_, R, 180-aR, 180+z, 'L')[1:]+arc(G_, q, 180+z, 180-aq, 'L')+arc(D, q, aq, -z, 'L')[1:]+[('Z',)]
    return [bascule(P, ys) if sens < 0 else P]

# --- les lobes : une chaîne de cercles, coupés là où ils se croisent (les redents)
def croise(a, b, vers):
    (x0, y0, r0), (x1, y1, r1) = a, b; d = hypot(x1-x0, y1-y0); A = (r0*r0-r1*r1+d*d)/(2*d); h = sqrt(max(0, r0*r0-A*A))
    m = (x0+A*(x1-x0)/d, y0+A*(y1-y0)/d); I = [(m[0]+s*h*(y1-y0)/d, m[1]-s*h*(x1-x0)/d) for s in (1, -1)]
    return max(I, key=lambda p: hypot(p[0]-vers[0], p[1]-vers[1]))   # la pointe du redent : le croisement du dehors
def festons(c, q, n, a0, a1, e, b=13, jeu=.96, bouts=0, garde=8):
    """n lobes égaux sous un arc de centre c et de bord intérieur q, entre les angles a0 et a1"""
    d = radians((a1-a0)/n); k = 2*sin(d/2); s = (q-e/2+garde)*k/(2*jeu+k); R = q-e/2+garde-s
    C = [(c[0]+R*cos(radians(a0+(i+.5)*(a1-a0)/n)), c[1]+R*sin(radians(a0+(i+.5)*(a1-a0)/n)), s) for i in range(n)]
    m = (a0+a1)/2; vers = (c[0]+R*.2*cos(radians(m)), c[1]+R*.2*sin(radians(m)))
    return lobes(C, vers, e, debut=a0-62, fin=a1+62, bourgeon=b, bouts=bouts or e/2+3)
def foil(c, D, k, n, rot, e, b=0):
    """trèfle, quatre-feuilles, quinte-feuille : n lobes à la distance D, rayon k*D"""
    return lobes([(c[0]+D*cos(radians(rot+360*i/n)), c[1]+D*sin(radians(rot+360*i/n)), k*D) for i in range(n)], c, e, ferme=True, bourgeon=b)
def foil_dans(c, q, k, n, rot, e, b=0, m=5):
    """le même, réglé pour toucher juste la pierre qui l'entoure : q = la place libre, m = de combien il y entre"""
    return foil(c, (q+m*t/36-e/2)/(1+k), k, n, rot, e, b)
def lobes(C, vers, e, ferme=False, debut=None, fin=None, bourgeon=0, bouts=0):
    """arcs fins qui tournent le dos au centre `vers` ; bourgeon : rayon du bouton au bout des redents"""
    n = len(C); P = []; X = [croise(C[i], C[(i+1) % n], vers) for i in range(n if ferme else n-1)]
    for i, (x, y, r) in enumerate(C):
        p = X[i-1] if (ferme or i) else debut; q = X[i] if (ferme or i < n-1) else fin
        a0 = p if isinstance(p, (int, float)) else degrees(atan2(p[1]-y, p[0]-x)); a1 = q if isinstance(q, (int, float)) else degrees(atan2(q[1]-y, q[0]-x))
        loin = degrees(atan2(y-vers[1], x-vers[0])) if hypot(x-vers[0], y-vers[1]) > 1 else None
        while a1 < a0: a1 += 360
        while a1-a0 >= 360: a1 -= 360
        if loin is not None and not ((loin-a0) % 360 <= a1-a0): a1 -= 360
        P.append(anneau((x, y), r, a0, a1, e))
    if bouts:
        for (x, y, r), a in ((C[0], debut), (C[-1], fin)): P.append(rond((x+r*cos(radians(a)), y+r*sin(radians(a))), bouts))
    for p in X:
        if bourgeon: P += bouton(p, vers, bourgeon)
        else: P.append(rond(p, e/2))
    return P
def bouton(p, vers, b):
    """le petit bouton à trois boules au bout des redents"""
    b = k_(b); a = atan2(vers[1]-p[1], vers[0]-p[0]); u = (cos(a), sin(a)); n = (-u[1], u[0]); f = lambda i, j: (p[0]+b*(i*u[0]+j*n[0]), p[1]+b*(i*u[1]+j*n[1]))
    return [rond(f(.35, .95), b*.8), rond(f(.35, -.95), b*.8), rond(f(1.5, 0), b*.85), rond(f(.6, 0), b*.75)]

# --- la sculpture
def crochet(o, a, k=1, cote=1):
    """feuille de gâble : o sur le rampant, a = direction de la pente ; cote 1 = à gauche du sens de marche"""
    P = [petale((-34, -14), (30, 92), 46), petale((-30, -10), (-34, 104), 44), petale((-26, 0), (-84, 74), 40), petale((-6, -10), (74, 58), 40), rond((-92, 52), 17), rond((-58, 34), 15)]
    if cote < 0: P = [bascule(p, 0) for p in P]
    return [pose(p, o, a, k_(k)) for p in P]
def bourgeon(o, cote, k=1):
    """petit crochet des flèches de clocheton : une tige et deux boules"""
    P = [petale((-14, -22), (46, 24), 26), rond((44, 26), 18), rond((58, 2), 15), rond((24, 34), 12)]
    return [pose(p if cote > 0 else miroir(p), o, 0, k_(k)) for p in P]
def fleuron(o, k=1):
    """la fleur au sommet : collier, tige, feuilles en croix, bouton"""
    P = [poly((-44, 0), (44, 0), (60, 22), (60, 40), (34, 58), (-34, 58), (-60, 40), (-60, 22)), poly((-17, 50), (17, 50), (15, 150), (-15, 150))]
    for s in (1, -1):
        f = (lambda p: p) if s > 0 else miroir
        P += [f(petale((0, 84), (104, 128), 46)), f(petale((4, 96), (78, 178), 44)), f(rond((104, 112), 17)), f(rond((86, 160), 13))]
    P += [petale((0, 110), (0, 235), 54), rond((0, 222), 16)]
    return [pose(p, o, 0, k_(k)) for p in P]
def pointe(x, ys, h, r, e, sens=1):
    """l'autre côté de la pointe d'une demi-ogive : le haut du pilier suit l'arc retourné"""
    R = r+e/2; d = r-h; a1 = degrees(acos(d/R)); a0 = degrees(acos((d+e/2)/R)); q = arc((x-d, ys), R, a0, a1); y1 = q[-1][-1][1]; q += [('L', (x-2, y1-4)), ('L', (x-2, ys)), ('L', (x+e/2, ys)), ('Z',)]      # deux unités de plus que l'axe : les deux moitiés se soudent
    q = miroir(q, x); return bascule(q, ys) if sens < 0 else q
def pied(x, e=T, y=0, d=40):
    """le socle : plinthe, glacis, petit retrait"""
    a = e/2; d = d_(d); b = d_(15); h = lambda z: y+d_(z); return poly((x-a-d, y), (x+a+d, y), (x+a+d, h(44)), (x+a+b, h(88)), (x+a+b, h(108)), (x+a, h(130)), (x-a, h(130)), (x-a-b, h(108)), (x-a-b, h(88)), (x-a-d, h(44)))
HP = d_(130)+46           # au-dessus du socle, là où commence la moulure
def chaperon(x, y, e=T, d=18):
    """petit toit à 65° posé sur un pilier ; y = la pointe"""
    a = e/2+d_(d); h = a*tan(radians(60)); b = y-max(h+52, 138); return poly((x-a, y-h-24), (x-a, y-h), (x, y), (x+a, y-h), (x+a, y-h-24), (x+e/2, y-h-52), *([] if h > 86 else [(x+e/2, b), (x-e/2, b)]), (x-e/2, y-h-52))
HT = H-max(120, (T/2+d_(18))*tan(radians(60))-18.5)      # où s'arrête un pilier sous son petit toit : à l'égout, sinon ses coins dépassent des pentes
XT = X-max(104, (TB/2+d_(15))*tan(radians(60))-12)
AT = H-max(104, (TB/2+d_(15))*tan(radians(60))-12)       # la même chose pour une hampe de minuscule
def clocheton(x, y, e=T, d=22, fl=390, k=.86, n=4):
    """clocheton : flèche à crochets et fleuron derrière un petit gâble ; rend (pierre, creux, pierre du devant)"""
    a = e/2+d_(d); g = tan(radians(68)); hg = a*g; y1 = y+fl; b0 = e/2-2; b1 = k_(18)
    P = [poly((x-b0, y-10), (x+b0, y-10), (x+b1, y1), (x-b1, y1))]
    f0 = max(1.75/(n+1.1), (a+k_(16)/sin(radians(68))-b0)/(fl/g+b1-b0)-.016)      # le premier crochet pousse juste au-dessus du gâble, jamais derrière
    for i in range(n):
        f = f0+i*((n+.75)/(n+1.1)-f0)/(n-1); yy = y+f*fl; w = b0+(b1-b0)*f
        P += bourgeon((x+w-6, yy), 1, k)+bourgeon((x-w+6, yy), -1, k)
    P += fleuron((x, y1-6), k)
    f = k_(16); F = poly((x-a-2, y+4), (x-a+4, y+4+f/cos(radians(68))), (x, y+hg+f/cos(radians(68))), (x+a-4, y+4+f/cos(radians(68))), (x+a+2, y+4))
    G = [poly((x-a, y-30), (x-a, y), (x, y+hg), (x+a, y), (x+a, y-30), (x+e/2, y-58), (x-e/2, y-58))]
    return P, [F], G
def lancette(x, y0, y1, l):
    """fente ou panneau en lancette"""
    h = l/2; r = 2.4*h; a = haut_ogive(h, r); al = degrees(acos((r-h)/r))
    return arc((x+h-r, y1-a), r, 0, al)+arc((x-h+r, y1-a), r, 180-al, 180, 'L')+[('L', (x-h, y0)), ('L', (x+h, y0)), ('Z',)]

def triskele(c, R, e, a0=90):
    """trois mouchettes qui tournent dans un cercle"""
    P = [anneau(c, R, 0, 360, e)]
    for i in range(3):
        a = a0+120*i; m = (c[0]+R/2*cos(radians(a)), c[1]+R/2*sin(radians(a))); P.append(anneau(m, R/2, a, a+180, e*.86))
        b = a+68; q = (c[0]+R*.52*cos(radians(b)), c[1]+R*.52*sin(radians(b))); P.append(rond(q, R*.1))
    return P

# --- sortie
def svg(P): return ''.join(c[0]+' '.join('%.1f %.1f' % (p[0], -p[1]) for p in c[1:]) for c in P)
def couches(L, encre, fond, dx=0, dy=0, k=1, fin=None, verre=None):
    o = ''; L = [c for c in L if c[0] == 'v']*bool(verre)+[c for c in L if c[0] != 'v']
    for c in L:
        s, P = c[0], c[1]; o += '<path d="%s" fill="%s"/>' % (svg(P), {'+': encre, '-': fond, 'e': verre or fond, 'f': fin or encre, 'v': verre}[s])
    return '<g transform="translate(%.1f %.1f) scale(%.4f)">%s</g>' % (dx, dy, k, o)

def rosace(c, R, n, e, moyeu=.3, sens=1, bout=0):
    """la rose qui tourne : n mouchettes courbes entre un moyeu et un cercle"""
    P = [anneau(c, R, 0, 360, e), anneau(c, R*moyeu, 0, 360, e*.8)]; r = R*.5; k0 = 2*degrees(asin(moyeu*.96))
    for i in range(n):
        a = 90+360*i/n; m = (c[0]+r*cos(radians(a)), c[1]+r*sin(radians(a))); P.append(anneau(m, r, a+180+sens*k0, a+360, e*.8) if sens > 0 else anneau(m, r, a, a+180-k0, e*.8))
        if bout: b = a+sens*(-180/n+14); P += bouton((c[0]+(R-e/2)*cos(radians(b)), c[1]+(R-e/2)*sin(radians(b))), c, bout)
    return P
