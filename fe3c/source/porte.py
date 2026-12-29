"""Le dessin de la porte : python3 source/porte.py  (sortie : porte.svg, recopié dans index.html entre les deux repères)
La grille est pliée avec la même barre que les lettres (formes.py). Cotes relevées puis rendues symétriques : x part de l'axe de la porte, y descend.
Trois tons : le bois (le fond de la planche), le verre, le fer. Les couleurs viennent de la page, donc le dessin suit le mode sombre."""
import math, os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from pathops import LineCap, LineJoin, Path
from formes import Fer, U, anneau, boite, chemin, miroir, moins, poly, rad, trait
T = 17                                             # l'épaisseur du fer
JOINT = 5                                          # le jour entre deux fers posés l'un contre l'autre
RIVET = 5.6
VUE = (-850, 90, 1700, 2380)


# ---------------------------------------------------------------- le fer
def paire(g): return U(g, miroir(g, 0))
def gros(g, e): b = Path(g); b.stroke(2*e, LineCap.BUTT_CAP, LineJoin.ROUND_JOIN, 4); b.convertConicsToQuads(); return U(g, b)
def contre(g, *devant, jour=JOINT): return moins(g, *[gros(d, jour) for d in devant])     # g s'arrête juste avant ce qui passe devant
def barre(x0, y0, x1, y1, e=T): return trait(x0, -y0, x1, -y1, e)

def cadre():
    """deux arcs, et deux montants dont les bouts pliés recouvrent les arcs"""
    a = 20.2; X, Y = 583, 610; s, c = math.sin(rad(a)), math.cos(rad(a)); R = X/s; d = T+3.5; k = 62; p = math.degrees(math.atan2(24, 1310))
    q = Fer(0, 0, -a+math.degrees(k/(R+d))).arc(R+d, -math.degrees(k/(R+d))); q.pousse((R+d)*s-q.x, -Y+d*c-q.y)            # le pli du haut, posé sur l'arc
    q.arc(24, -(90-a-p)).ay(-1978).arc(24, -(90-a+p)); r = q.x/s-d; y = q.y+(r+d)*c; q.arc(r+d, -math.degrees(k/(r+d)))      # le montant, le pli du bas
    haut = Fer(0, -Y+R*(1-c), 0).arc(R, -a).forge(T); bas = Fer(0, y-r, 0).arc(r, a).forge(T); return paire(U(haut, bas, q.forge(T)))
def patte(x, y):
    """la patte vissée dans le bois : un carré, un boulon à six pans"""
    h = lambda r: poly(*[(x+r*math.cos(rad(60*i+30)), -y+r*math.sin(rad(60*i+30))) for i in range(6)]); return moins(boite(x-25, -y-25, x+36, -y+25), moins(h(17), h(12.5)))
def cornes(y, s=1):
    """les deux cornes au bout de la barre du milieu ; s = -1 : vers le bas"""
    r, e = 18.5, 14; f = Fer(3, -(y+r+e*.53), 90).arc(r, -196); g = paire(f.forge(e, fin='corne', l1=f.L)); return g if s > 0 else g.transform(1, 0, 0, -1, 0, -2*y)
def sabre(x, y0, y1, r):
    """un montant qui finit en pointe, vers le dehors, aux deux bouts"""
    a = 50; h = r*math.sin(rad(a)); m = (y0+y1)/2; k = lambda d, y, s: Fer(x, -m, d).ay(-y).arc(r, s*a).forge(T, fin='pointe', l1=r*1.5); return U(k(90, y0+h, -1), k(-90, y1-h, 1))
def agrafe(x, y0, y1):
    """un montant à deux crochets, qui tient deux barres"""
    r = 14.5; e = T-2; m = (y0+y1)/2; k = lambda d, y, s: Fer(x, -m, d).ay(-y).arc(r, s*205).forge(e, fin='boule', l1=46); return U(k(90, y0+r+e/2, -1), k(-90, y1-r-e/2, 1))
def pied():
    """la jambe : une patte rivée sur le grand anneau, un pli, une longue droite qui s'écarte, un pied aplati"""
    p = math.degrees(math.atan2(49, 550)); R = RA+T+JOINT-1; t = 45
    def f(l): return Fer(R*math.cos(rad(t)), -YA-R*math.sin(rad(t)), -90-t).arc(R, -13).av(l).arc(20, t+13+p)
    ec = lambda l: f(l).x-(88.5+(-f(l).y-1050)*49/550)
    a, b = 0, 60
    for _ in range(40): m = (a+b)/2; a, b = (m, b) if ec(m) > 0 else (a, m)
    g = f(a); r = 20; return g.ay(-(1620-r*(1-math.sin(rad(p))))).arc(r, 90-p).ax(201).forge(T, fin='patin', l1=46)
def grille():
    """[(pièce)] et les rivets"""
    riv = []; R = lambda *p: riv.extend(p); jambe = pied(); xj = lambda y: 88.5+(y-1050)*49/550
    grand, moyen, petit = anneau(0, -YA, RA, T), anneau(0, -YB, RB, T), anneau(0, -YC, RC, T-2)
    axe = U(barre(0, 752, 0, 1998), cornes(738), cornes(2012, -1))
    P = [cadre(), paire(patte(568, 676)), paire(patte(592, 1937)), barre(0, 512, 0, YA-RA), grand, contre(moyen, grand), petit, axe]
    for y in (760, 876): x = math.sqrt(RA**2-(y-YA)**2); P.append(paire(barre(x, y, 612, y))); R((x, y), (500, y))
    for y in (805, 843): x, z = math.sqrt(RA**2-(y-YA)**2), math.sqrt(RB**2-(y-YB)**2); P.append(paire(barre(z, y, x, y))); R((x, y), (z, y))
    P.append(paire(U(agrafe(500, 713, 931), agrafe(498, 1790, 1948))))
    for y, x in ((1252, 445), (1311, 620), (1370, 445)): P.append(barre(-x, y, x, y)); R((xj(y), y), (335, y), (445, y), (0, y))
    P.append(paire(U(sabre(335, 1087, 1535, 60), sabre(445, 1199, 1431, 52))))
    v0 = Fer(118, -1240, 90).ay(-1133).vol(42, 10.5, -300).forge(T, debut='pointe', fin='boule', l0=90, l1=70)
    v1 = Fer(137, -1398, -83).ay(-1478).vol(55, 10.5, 295).forge(T, debut='pointe', fin='boule', l0=90, l1=80)
    long = U(barre(-396, 1643, 396, 1643), paire(Fer(395, -1643, 0).vol(47, 12, -290).forge(T, fin='boule', l1=80)))
    P += [paire(U(contre(jambe, grand, long), contre(v0, jambe, jour=4), contre(v1, jambe, jour=4))), long]; R((0, 1643))
    for y in (1840, 1897): P.append(barre(-628, y, 628, y)); R((498, y), (0, y))
    return U(*P), sorted({(s*round(x, 1), y) for x, y in riv for s in (1, -1)})
YA, RA, YB, RB, YC, RC = 826, 205, 853, 158, 859, 74     # les trois anneaux : le grand touche le moyen en bas

def fer():
    """le fer, et les rivets par-dessus (peints comme le verre, sinon les lignes du bois se verraient au travers)"""
    g, riv = grille(); return g, ''.join(f'M{n(x-RIVET)} {y}a{RIVET} {RIVET} 0 1 0 {2*RIVET} 0a{RIVET} {RIVET} 0 1 0 {-2*RIVET} 0Z' for x, y in riv)


# ---------------------------------------------------------------- le bois et le verre
def n(v): return f'{v:.1f}'.rstrip('0').rstrip('.')
def arche(x0, y0, h0, x1, y1, h1):
    """une ouverture cintrée en haut et en bas"""
    R = lambda x, h: (x*x+h*h)/(2*h); return f'M{n(-x0)} {n(y0)}A{n(R(x0, h0))} {n(R(x0, h0))} 0 0 1 {n(x0)} {n(y0)}L{n(x1)} {n(y1)}A{n(R(x1, h1))} {n(R(x1, h1))} 0 0 1 {n(-x1)} {n(y1)}Z'
def carreau(a, b, bas, e=0, r=1825, s=2116):
    """un petit carreau du bas : le haut suit l'arc de la traverse"""
    y = lambda x: s-e-r+math.sqrt(r*r-x*x); a, b = a-e, b+e; return f'M{n(a)} {n(y(a))}A{r} {r} 0 0 0 {n(b)} {n(y(b))}V{n(bas+e)}H{n(a)}Z'
def rect(x0, y0, x1, y1): return f'M{n(x0)} {n(y0)}H{n(x1)}V{n(y1)}H{n(x0)}Z'

def porte():
    y0, y1 = VUE[1]-10, VUE[1]+VUE[3]+10
    haut = [(x-105, x+105) for x in (-496, -248, 0, 248, 496)]; bas = [(-546, -361), (-242, -58), (58, 242), (361, 546)]
    verre = ''.join(rect(a, y0, b, 196) for a, b in haut)+arche(507, 712, 77, 548, 1860, 98)+''.join(carreau(a, b, 2396) for a, b in bas)
    bois = ''.join(rect(a-9, y0, b+9, 205) for a, b in haut)+rect(-640, y0, 640, 222)+rect(-742, y0, 742, 268)+rect(-770, y0, 770, 300)
    bois += rect(-832, 318, 832, 356)+rect(-820, 356, 820, 398)+rect(-838, 398, 838, 420)+rect(-832, 420, 832, 452)                          # la corniche
    bois += f'M-819 452V{y1}M819 452V{y1}M-745 452V{y1}M745 452V{y1}'+f'M-731 {y1}V466H731V{y1}'                                          # le chambranle, le battant
    bois += arche(521, 706, 79, 563, 1870, 100)+''.join(carreau(a, b, 2396, 10) for a, b in bas)
    bois += ''.join(f'M{n(a-10)} 2406L{n(a-22)} 2436H{n(b+22)}L{n(b+10)} 2406' for a, b in bas)
    x = -676; plaque = f'M{x-20} 2030C{x-20} 2010 {x-12} 2004 {x} 2004S{x+20} 2010 {x+20} 2030C{x+20} 2042 {x+33} 2040 {x+33} 2058V2338C{x+33} 2356 {x+20} 2354 {x+20} 2366C{x+20} 2386 {x+12} 2392 {x} 2392S{x-20} 2386 {x-20} 2366C{x-20} 2354 {x-33} 2356 {x-33} 2338V2058C{x-33} 2040 {x-20} 2042 {x-20} 2030Z'
    bec = Fer(x-14, -2192, 4).av(52).arc(210, -14).arc(150, 22).forge(30, debut='boule', fin='boule', l0=30, l1=84)
    rond = lambda y, r: f'M{x-r} {y}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0Z'
    poignee = f'<path class="b" d="{plaque}{rond(2040, 5)}{rond(2356, 5)}{rond(2296, 15)}M{x} 2290V2304"/><path class="b" d="{chemin(bec)}"/>'
    return verre, bois, poignee

def court(d): return re.sub(r'-?\d+\.\d+', lambda m: n(float(m[0])), d).replace(' -', '-')
def svg(seul=False):
    verre, bois, poignee = porte(); f, rivets = fer(); style = '<style>.v{fill:#f4f1ec}.b{fill:none;stroke:#141414;stroke-width:3;stroke-linejoin:round}.f{fill:#141414}</style><rect x="-850" y="90" width="1700" height="2380" fill="#ebe6de"/>' if seul else ''
    t = "La porte de Prague : un battant en bois, une grande vitre cintrée, et devant, la grille en fer forgé avec ses anneaux, ses cornes, ses pointes et ses volutes"
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str, VUE))}" role="img" aria-label="{t}">{style}<path class="v" d="{verre}"/><path class="b" d="{bois}"/>{court(poignee)}<path class="f" d="{court(chemin(f))}"/><path class="v" d="{rivets}"/></svg>'

if __name__ == '__main__':
    d = os.path.join(ICI, '..'); s = svg(True); open(os.path.join(d, 'porte.svg'), 'w').write(s+'\n'); print('porte.svg', len(s))
    p = os.path.join(d, 'index.html'); l = open(p).read(); m, k = re.subn(r'(<!-- porte -->).*?(<!-- /porte -->)', lambda x: x[1]+svg()+x[2], l, flags=re.S)
    if k: open(p, 'w').write(m)
    print('index.html :', k, 'dessin')
