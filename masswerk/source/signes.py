"""La ponctuation, les signes, les accents, les lettres en plus et les quatre ornements : la même pierre."""
from chiffres import *
DESSOUS = (0x326, 0x327, 0x328)
S = {}
def signe(*n):
    def f(fn):
        for c in n: S[c] = (lambda c=c: fn(c)) if len(n) > 1 else fn
        return fn
    return f
def tour(g, cx, cy): return [(s, bouge(c, lambda p: (2*cx-p[0], 2*cy-p[1]))) for s, c in g]
def vers(g, dx=0, dy=0, k=1): return [(s, bouge(c, lambda p: (dx+k*p[0], dy+k*p[1]))) for s, c in g]
def large(g): X = [p[0] for _, c in g for q in c for p in q[1:]]; return min(X), max(X)
def pique(p, q, e):
    """une barre aux deux bouts taillés en pointe, comme un petit toit"""
    d = hypot(q[0]-p[0], q[1]-p[1]); a = e/2; b = a*.9; return pose(poly((0, 0), (b, a), (d-b, a), (d, 0), (d-b, -a), (b, -a)), p, degrees(atan2(q[1]-p[1], q[0]-p[0])))
R_ = 44                                                       # le point : un quatre-feuilles
def pt(P, x, y): return point(P, x, y, R_, 4, 19)
def virgule(P, x, y): P.plus(petale((x+44, y+36), (x-52, y-214), k_(66))); return pt(P, x, y)
Y0 = 2*k_(R_)-2
@signe('.')
def _(): P = bas(); pt(P, 90, Y0); return P.out(180)
@signe('…')
def _():
    P = bas()
    for i in range(3): pt(P, 90+250*i, Y0)
    return P.out(680)
@signe(',')
def _(): P = bas(); virgule(P, 90, Y0); return P.out(180)
@signe(':')
def _(): P = bas(); pt(P, 90, Y0); pt(P, 90, 640); return P.out(180)
@signe(';')
def _(): P = bas(); virgule(P, 90, Y0); pt(P, 90, 640); return P.out(180)
@signe('·', '•')
def _(c): P = bas(); point(P, 110, 600, R_ if c == '·' else 74, 4, 19 if c == '·' else 32); return P.out(220)
def excl(): P = Pierre(); P.plus(poly((90-k_(20), 330), (90+k_(20), 330), (T/2+90, HT), (90-T/2, HT)), chaperon(90, H+16)).moins(poly((90-max(3.4, k_(4)), 470), (90+max(3.4, k_(4)), 470), (90+G/2, H-110), (90-G/2, H-110))); pt(P, 90, Y0); return P.out(180)
@signe('!')
def _(): return excl()
@signe('¡')
def _(): w, g = excl(); return w, tour(g, 90, H/2)
def quest():
    P = Pierre(); h = l_(212); r = 1.7*h; x = h+T/2+24; y1 = H-MH-haut_ogive(h, r); P.arche(x, y1, h, r); courbe(P, (x+h, y1), (x+10, 452)); terminal(P, x-h, y1); P.fige().plus(rond((x, 450), d_(100))).moins(rond((x, 450), d_(78))).fige().plus(rond((x, 450), d_(62))).moins(perce((x, 450), d_(62), 4, 45, .46, .26))
    pt(P, x, Y0); return P.out(x+h+T/2)
@signe('?')
def _(): return quest()
@signe('¿')
def _(): w, g = quest(); return w, tour(g, w/2, H/2)
def apos(P, x): P.plus(petale((x+36, H-40), (x-46, H-292), k_(66))); return point(P, x, H-68, 38, 4, 16)
def cote(c, n, haut=True, inv=False):
    P = bas(); [apos(P, 80+190*i) for i in range(n)]; w, g = P.out(160+190*(n-1))
    if inv: g = tour(g, w/2, H-144)
    return w, g if haut else vers(g, 0, -H+190)
for c, a in {'’': (1,), '”': (2,), '‘': (1, True, True), '“': (2, True, True), '‚': (1, False), '„': (2, False)}.items(): S[c] = lambda c=c, a=a: cote(c, *a)
@signe("'", '"')
def _(c):
    P = bas()
    for i in range(1+(c == '"')): x = 70+170*i; P.plus(petale((x, H+4), (x, H-300), k_(98))).moins(petale((x, H-76), (x, H-214), k_(22)))
    return P.out(140+170*(c == '"'))
def angle(P, x, y, l, h, e, s=1):
    q = [(x+s*l, y+h), (x, y), (x+s*l, y-h)]; a = atan2(h, l); u = e/sin(a); P.plus(poly((x, y), (x+s*l, y+h), (x+s*l+s*u, y+h), (x+s*u, y), (x+s*l+s*u, y-h), (x+s*l, y-h)))
@signe('‹', '›', '«', '»')
def _(c):
    P = bas(); n = 2 if c in '«»' else 1; s = 1 if c in '‹«' else -1; w = 262+210*(n-1)
    for i in range(n): angle(P, (20 if s > 0 else w-20)+s*210*i, 460, 136, 292, e_(70), s)
    return P.out(w)
@signe('-', '–', '—', '_', '−')
def _(c):
    P = bas(); w = {'-': 330, '–': 700, '—': 1100, '_': 700, '−': 600}[c]; y = {'_': -200, '−': 600}.get(c, 460); P.plus(pique((20 if c != '_' else 0, y), (w-20 if c != '_' else w, y), e_(88)) if c != '_' else barre((0, y), (w, y), e_(88)))
    if c in '–—': P.moins(pique((86, y), (w-86, y), GB))
    return P.out(w)
@signe('/', '\\', '|', '¦', '⁄')
def _(c):
    P = bas(); w = {'|': 160, '¦': 160, '⁄': 560}.get(c, 620); a, b = ((80, -160), (80, H+100)) if c in '|¦' else ((60, -60), (w-60, H+60))
    if c == '\\': a, b = (w-60, -60), (60, H+60)
    if c == '¦': P.plus(pique(a, (80, 560), e_(88)), pique((80, 700), b, e_(88)))
    else: P.plus(pique(a, b, e_(88)))
    if c in '/\\|': d = hypot(b[0]-a[0], b[1]-a[1]); f = lambda k: (a[0]+k*(b[0]-a[0]), a[1]+k*(b[1]-a[1])); P.moins(pique(f(.08), f(.92), GB))
    return P.out(w)
BAS, HAUT = -190, H+90
def paren(P, x, s):
    h = 190; q = (HAUT-BAS)/2; r = rayon(h, q); y = BAS+q; m = 'd' if s > 0 else 'g'; P.arche(x, y, h, r, 1, m).arche(x, y, h, r, -1, m); return y
@signe('(', ')')
def _(c): P = bas(); w = 290; s = 1 if c == ')' else -1; paren(P, 30 if s > 0 else w-30, s); return P.out(w)
@signe('[', ']')
def _(c):
    P = bas(); f = (lambda z: z) if c == '[' else (lambda z: miroir(z, 140)); P.plus(f(barre((70, BAS), (70, HAUT), TB)), [f(poly((70-TB/2, y), (262, y), (262, y+s*c_(36)), (240, y+s*c_(58)), (240, y+s*c_(82)), (70-TB/2, y+s*c_(82)))) for y, s in ((HAUT, -1), (BAS, 1))]).moins(f(barre((70, BAS+110), (70, HAUT-110), GB))); return P.out(280)
@signe('{', '}')
def _(c):
    P = bas(); f = (lambda z: z) if c == '{' else (lambda z: miroir(z, 170)); m = (BAS+HAUT)/2; h = 118; x = 178; q = Pierre(TB, GB)
    for s in (1, -1):
        y = m+s*250; r = rayon(h, 250); y2 = HAUT if s > 0 else BAS; r2 = rayon(h, 190); a = Pierre(TB, GB); a.arche(x-h, m+250, h, r, -1, 'd').barre((x, m+249), (x, HAUT-189)).arche(x+h, HAUT-190, h, r2, 1, 'g')
        P.plus([f(z if s > 0 else bascule(z, m)) for z in a.p]); P.moins([f(z if s > 0 else bascule(z, m)) for z in a.g])
    P.fige().plus([f(z) for z in bouton((x-h+14, m), (-999, m), 48)]); return P.out(340)
# --- les calculs
MIL = 600
def plein(w, *b): P = bas(); P.plus(*b); return P.out(w)
@signe('+')
def _(): return plein(600, pique((20, MIL), (580, MIL), e_(88)), pique((300, MIL-280), (300, MIL+280), e_(88)))
@signe('×')
def _(): return plein(600, pique((102, MIL-198), (498, MIL+198), e_(88)), pique((102, MIL+198), (498, MIL-198), e_(88)))
@signe('÷')
def _(): P = bas(); P.plus(pique((20, MIL), (580, MIL), e_(88))); pt(P, 300, MIL+220); pt(P, 300, MIL-220); return P.out(600)
@signe('=')
def _(): return plein(600, *[pique((20, MIL+s*100), (580, MIL+s*100), e_(88)) for s in (1, -1)])
@signe('<', '>')
def _(c): P = bas(); s = 1 if c == '<' else -1; angle(P, 40 if s > 0 else 560, MIL, 420, 270, e_(84), s); return P.out(600)
@signe('±')
def _(): return plein(600, pique((20, MIL+70), (580, MIL+70), e_(88)), pique((300, MIL-170), (300, MIL+310), e_(88)), pique((20, MIL-250), (580, MIL-250), e_(88)))
def vague(P, x, y, k=1, e=e_(84)):
    r = 122*k; o = 34; c = (r*cos(radians(o)), r*sin(radians(o)))
    for s in (1, -1): b = (x-s*c[0], y-s*c[1]); u = o+(0 if s > 0 else 180); P.plus(anneau(b, r, u-1, u+118, e), rond((b[0]+r*cos(radians(u+118)), b[1]+r*sin(radians(u+118))), e*.62))
@signe('~')
def _(): P = bas(); vague(P, 300, MIL, 1.25); return P.out(600)
def gable(P, x, y, l, h, e, s=1):
    """un petit gâble : l'accent circonflexe (s=1) ou le caron (s=-1)"""
    a = atan2(h, l); u = e/cos(a); P.plus(poly((x-l, y), (x, y+s*h), (x+l, y), (x+l-u*.62, y-s*u*.38), (x, y+s*(h-u)), (x-l+u*.62, y-s*u*.38))); return P
@signe('^')
def _(): P = bas(); gable(P, 260, 1060, 220, 330, e_(80)); return P.out(520)
@signe('¬')
def _(): return plein(600, barre((40, MIL+90), (560, MIL+90), e_(88)), barre((560-e_(44), MIL-190), (560-e_(44), MIL+90+e_(44)), e_(88)))
@signe('°')
def _(): P = bas(); P.plus(anneau((170, 1210), 124, 0, 360, e_(62))); return P.out(340)
@signe('*')
def _(): P = bas(); P.plus([petale((250, 1150), (250+250*cos(radians(90+60*i)), 1150+250*sin(radians(90+60*i))), k_(92)) for i in range(6)], rond((250, 1150), k_(58))).moins(rond((250, 1150), k_(24))); return P.out(500)
@signe('#')
def _(): return plein(760, *[pique((180+x, 60), (340+x, H-60), e_(88)) for x in (0, 240)], *[pique((20, y), (740, y), e_(88)) for y in (480, 920)])
@signe('%', '‰')
def _(c):
    P = bas(); w = 1000+(420 if c == '‰' else 0); P.plus(pique((230, 0), (770, H), e_(84)))
    for x, y in [(190, 1040), (810, 360)]+([(1230, 360)] if c == '‰' else []): h = 132; r = 2.1*h; a = haut_ogive(h, r); d = 330-a; P.plus(ogive(x, y+d, h, r, e_(92)), ogive(x, y-d, h, r, e_(92), -1), [barre((x+s*h, y-d-1), (x+s*h, y+d+1), e_(92)) for s in (1, -1)])
    return P.out(w)
# --- les signes à lettres
@signe('&')
def _():
    P = Pierre(); h1, h2 = l_(172), l_(246); x = h2+T/2; m = 812; q = (H-MH-m)/2; r1 = rayon(h1, q); y1 = m+q; r2 = 1.7*h2; y0 = MH+haut_ogive(h2, r2); a = (x-34, m+30); b = (x+h2+150, 112); u = degrees(atan2(b[1]-a[1], b[0]-a[0])); P.barre(a, b, T*.94).plus(pose(chaperon(0, 0, T*.94), (b[0]+118*cos(radians(u)), b[1]+118*sin(radians(u))), u-90)).fige()
    P.arche(x, y1, h1, r1).arche(x, y1, h1, r1, -1); courbe(P, (x-h2, y0), (x, m)); P.arche(x, y0, h2, r2, -1); P.barre((x+h2, y0), (x+h2, y0+190), bout=1); terminal(P, x+h2, y0+190, -1); P.verre(baie(x, y1, y1, h1, r1, True)).fin(foil_dans((x, y1), h1-T/2, .8, 3, 90, f_, 11))
    P.plus(rond((x, m), d_(70))).fige().moins(rond((x, m), d_(50))).fige().plus(rond((x, m), d_(38))); return P.out(b[0]+110)
@signe('@')
def _():
    P = bas(); h = 470; r = 1.25*h; x = h+TB/2; a = haut_ogive(h, r); y0, y1 = -130+a, 1230-a; P.arche(x, y0, h, r, -1); P.fige().moins(poly((x+h-r, y0), (x+h-r+900*cos(radians(52)), y0-900*sin(radians(52))), (x+h+200, y0-300), (x+h+200, y0+5))); P.fige().arche(x, y1, h, r).barre((x-h, y0), (x-h, y1), bout=1)
    xa = x+h-96-104; q = 246; g = 230; rr = rayon(g, q); c = 550; P.arche(xa, c, g, rr, 1, 'g').arche(xa, c, g, rr, -1, 'g'); e = P.T; P.fige(); P.barre((xa, c-q-30), (xa, c+q+20)).plus(chaperon(xa, c+q+118, TB, 15))
    yb = c-q-30; k = (x+h-xa)/2; rk = 1.4*k; P.arche(xa+k, yb+1, k, rk, -1).barre((x+h, yb), (x+h, y1+1)); u = radians(-52); p = (x+h-r+r*cos(u), y0+r*sin(u)); P.plus(bouton((p[0]+8*sin(u), p[1]-8*cos(u)), (p[0]-99*sin(u), p[1]+99*cos(u)), 41)); return P.out(2*x)
def esse_(P, x, h, m0, m1): a = haut_ogive(h, 1.7*h); esse(P, x, h, 1.7*h, m1-a, m0+a, (m0+m1)/2); return m1-a, m0+a
@signe('$')
def _():
    P = Pierre(); h = l_(226); x = h+T/2; P.plus(barre((x, -90), (x, H+90), e_(62))).fige(); ya, yb = esse_(P, x, h, 100, H-100); terminal(P, x+h, ya); terminal(P, x-h, yb, -1); return P.out(2*x)
@signe('§')
def _():
    P = bas(); h = lb(158); x = h+66; r = 1.42*h; a = haut_ogive(h, r); e = 948
    for m in (-90, H-MX-e): esse(P, x, h, r, m+e-a, m+a, m+e/2)
    fermoir(P, x+h, H-MX-a+40, 1, .8, r, 40); fermoir(P, x-h, -90+a-40, -1, .8, r, 40, -1); return P.out(2*x)
@signe('¶')
def _():
    P = bas(); x = 330; h = 270; q = 300; r = rayon(h, q); y = H-sqrt((r+TB/2)**2-(r-h)**2); v = baie(x, y, y, h, r, True, 'd'); P.plus(miroir(v, x), miroir(ogive(x, y, h, r, TB, 1, 'd')[0], x), miroir(ogive(x, y, h, r, TB, -1, 'd')[0], x)).entaille(perce((x-122, y), 96, 4, 45, .46, .3))
    for u in (x, x+190): P.plus(barre((u, -120), (u, H-c_(40)), e_(84)), poly((u-e_(42)-18, -120), (u+e_(42)+18, -120), (u+e_(42)+18, -84), (u+e_(42), -60), (u-e_(42), -60), (u-e_(42)-18, -84)))
    bandeau(P, x, x+260, H); return P.out(x+260)
def dague(P, x, ys):
    P.plus(barre((x, 60), (x, H-150), e_(84)), poly((x-e_(42), 70), (x, -90), (x+e_(42), 70)), [pose(q, (x, H-190), 0, .86) for q in fleuron((0, 0))])
    for y in ys: P.plus(barre((x-150, y), (x+150, y), e_(78))); [P.plus(rond((x+s*158, y+k*k_(34)), k_(32)), rond((x+s*(158+k_(38)), y), k_(32))) for s in (1, -1) for k in (1, -1)]
@signe('†', '‡')
def _(c): P = bas(); dague(P, 250, (930,) if c == '†' else (930, 400)); return P.out(500)
@signe('€')
def _():
    P = Pierre(); h = l_(262); r = 2*h; x = h+T/2+70; a, y0, y1 = corps(h, r); P.arche(x, y1, h, r).arche(x, y0, h, r, -1).barre((x-h, y0), (x-h, y1), bout=1); terminal(P, x+h, y1+GRAS*1.5, r=r, dy=GRAS*1.5); terminal(P, x+h, y0-GRAS*1.5, -1, r, GRAS*1.5); P.fige(); P.plus(*[pique((0, H/2+s*88), (x+130, H/2+s*88), e_(80)) for s in (1, -1)]); return P.out(x+h+T/2)
@signe('¢')
def _():
    w, g = L['c'](); P = bas(); P.plus(barre((236, -130), (236, X+130), e_(62))); return w, P.out(0)[1]+g
@signe('£')
def _():
    P = Pierre(); h = l_(206); r = 1.7*h; x = h+190; y1 = H-MH-haut_ogive(h, r); P.arche(x, y1, h, r).barre((x-h, c_(90)), (x-h, y1), bout=1); terminal(P, x+h, y1); P.fige(); q = poly((60, 0), (x+h+90, 0), (x+h+90, c_(44)), (x+h+70, c_(80)), (x+h+70, c_(98)), (x+h+56, c_(122)), (74, c_(122)), (60, c_(98))); P.plus(q, pique((40, 640), (x+80, 640), e_(84))).moins(barre((x-h+110, c_(61)), (x+h+30, c_(61)), G)); return P.out(x+h+90)
@signe('¥')
def _():
    P = Pierre(); h = l_(282); m = 640; x = h+T/2+16; ys = HT; P.arche(x, ys, h, rayon(h, ys-m), -1).plus(barre((x, 0), (x, m), T), pied(x)); P.g.append(lancette(x, HP, m+10, G))
    for s in (1, -1): P.plus(chaperon(x+s*h, H+16))
    P.fige().plus(*[pique((x-250, y), (x+250, y), e_(80)) for y in (560, 370)]); return P.out(2*x)
def cercle(lettre_, R=330, y=1010):
    P = bas(); P.plus(anneau((R+30, y), R, 0, 360, e_(56))); P.plus(lettre_(R+30, y)); return P.out(2*R+60)
@signe('©')
def _(): return cercle(lambda x, y: [anneau((x, y), 142, 48, 312, e_(66))], 330, H/2)
def petit_r(x, y, e=e_(60)): return [barre((x-86, y-170), (x-86, y+164+e/2), e), anneau((x-20, y+78), 86, -90, 90, e), barre((x-100, y+164), (x-19, y+164), e), barre((x-100, y-8), (x-19, y-8), e), barre((x-10, y-10), (x+88, y-170), e)]
@signe('®')
def _(): return cercle(petit_r, 330, H/2)
@signe('™')
def _():
    P = bas(); e = e_(74); y0, y1 = 860, H; P.plus(barre((20, y1-e/2), (400, y1-e/2), e), barre((210, y0), (210, y1), e), barre((500, y0), (500, y1), e), barre((880, y0), (880, y1), e), poly((500-e/2, y1), (560-(74-e)*.8, y1), (690, y0+210-(74-e)*.8), (820+(74-e)*.8, y1), (880+e/2, y1), (690+e*.47, y0+60), (690-e*.47, y0+60))); return P.out(937)
@signe('№')
def _():
    w, g = L['N'](); P = bas(); x = w+230; y = 930; h = 150; r = 1.8*h; a = haut_ogive(h, r); d = 340-a; P.plus(ogive(x, y+d, h, r, e_(96)), ogive(x, y-d, h, r, e_(96), -1), [barre((x+s*h, y-d-1), (x+s*h, y+d+1), e_(96)) for s in (1, -1)], pique((x-220, 440), (x+220, 440), e_(80))); return x+220, g+P.out(0)[1]
@signe('ª', 'º')
def _(c):
    e = e_(92); P = Pierre(e, 0); y = 1080; h = 146; a = 290; r = 1.7*h; k = haut_ogive(h, r); d = a-k; x = 210
    if c == 'º': P.plus(ogive(x, y+d, h, r, e_(92)), ogive(x, y-d, h, r, e_(92), -1), [barre((x+s*h, y-d-1), (x+s*h, y+d+1), e_(92)) for s in (1, -1)])
    else: h = 230; x = 320; r = rayon(h, a); P.plus(ogive(x, y, h, r, e, 1, 'g'), ogive(x, y, h, r, e, -1, 'g'), miroir(pointe(x, y, h, r, e), x), barre((x, y-a+44), (x, y+a-20), e), poly((x-1, y-a-e/2), (x+e/2, y-a-e/2), (x+e/2, y-a+50), (x-1, y-a+50)))
    P.plus(pique((x-250 if c == 'ª' else x-190, 640), (x+(70 if c == 'ª' else 190), 640), e_(76))); return P.out(420)
@signe('µ')
def _():
    w, g = L['u'](); P = bas(); P.barre((66, D_+HP-51), (66, 500)).plus(pied(66, TB, D_, 32)); return w, P.out(0)[1]+g
# --- petits chiffres et fractions
def petit(d, y, k=.5): w, g = CH[d](True); a, b = large(g); return (b-a)*k, vers(g, -a*k, y, k)
for i, (u, d) in enumerate(zip('⁰¹²³⁴⁵⁶⁷⁸⁹', '₀₁₂₃₄₅₆₇₈₉')): S[u] = lambda i=i: petit(i, 706); S[d] = lambda i=i: petit(i, -120)
def fraction(a, b): w1, g1 = petit(a, 700); w2, g2 = petit(b, 0); P = bas(); x = w1+24; P.plus(pique((x-70, -30), (x+330, H+30), e_(80))); return x+236+w2, g1+P.out(0)[1]+vers(g2, x+236)
for c, (a, b) in {'½': (1, 2), '¼': (1, 4), '¾': (3, 4)}.items(): S[c] = lambda a=a, b=b: fraction(a, b)
# --- les ornements : le fleuron, la rose, la croix, le quatre-feuilles
@signe('⚜')
def _(): P = Pierre(); P.plus([pose(q, (380, 60), 0, 3.6/k_(1)) for q in fleuron((0, 0))]).moins([pose(q, (380, 60), 0, 3.6) for q in (petale((0, 128), (0, 206), 14), petale((26, 92), (88, 119), 10), petale((-26, 92), (-88, 119), 10), petale((20, 114), (64, 162), 10), petale((-20, 114), (-64, 162), 10), poly((-40, 20), (40, 20), (40, 26), (-40, 26)))]); return P.out(760)
@signe('✿')
def _():
    P = Pierre(); c = (620, 640); R = 560; P.verre(rond(c, R)); P.plus(anneau(c, R, 0, 360, e_(100))).moins(anneau(c, R, 0, 360, GB)); g_ = t/36; A = 560-e_(100)/2+2*g_; D, q = (A+288)/2, (A-288)/2; f = lambda D, a: (c[0]+D*cos(radians(a)), c[1]+D*sin(radians(a)))
    for i in range(10): a = 90+36*i; P.fin(anneau(f(D, a), q, 0, 360, 34*g_), foil_dans(f(D, a), q-17*g_, .84, 4, a, 20*g_), barre(f(150, a), f(296, a), 34*g_))
    P.fin(anneau(c, 292, 0, 360, 34*g_), anneau(c, 150, 0, 360, 40*g_), foil_dans(c, 150-20*g_, .8, 5, 90, 26*g_, 8)); return P.out(1240)
@signe('✠')
def _():
    P = Pierre(); c = (450, 640)
    for i in range(4): P.plus(pose(poly((-k_(40), 0), (-k_(40), 170), (-150, 400), (150, 400), (k_(40), 170), (k_(40), 0)), c, 90*i)).moins(pose(petale((0, 130), (0, 350), 40), c, 90*i))
    P.plus(rond(c, 104)).fige().moins(rond(c, 80)).fige().plus(rond(c, 62)).moins(perce(c, 62, 4, 45, .46, .27)); return P.out(900)
@signe('❖')
def _(): P = Pierre(); c = (470, 640); P.verre(rond(c, 230), [rond((c[0]+230*cos(radians(90*i)), c[1]+230*sin(radians(90*i))), 180) for i in range(4)]).plus(foil(c, 230, .78, 4, 0, e_(96))).moins(foil(c, 230, .78, 4, 0, GB)).fin(foil(c, 118+.3*max(0, 36-t), .72, 4, 45, 34*t/36, 16)); return P.out(940)

# --- les accents : 0 = le bas de l'accent, posés plus tard au-dessus des lettres
def feuille(P, x, s=1, k=1): q = [petale((x-s*66*k, 6), (x+s*74*k, 246*k), k_(88*k))], [petale((x-s*34*k, 60*k), (x+s*46*k, 200*k), k_(16), 2)]; P.plus(q[0]).moins(q[1])
def accent(m):
    P = bas()
    if m == 0x300: feuille(P, 0, -1)
    elif m == 0x301: feuille(P, 0)
    elif m == 0x302: gable(P, 0, 34, 158, 196, e_(66))
    elif m == 0x30C: gable(P, 0, 206, 158, 196, e_(66), -1)
    elif m == 0x303: vague(P, 0, 104, .86, e_(60))
    elif m == 0x304: P.plus(pique((-180, 96), (180, 96), e_(74)))
    elif m == 0x306: P.plus(anneau((0, 212), 142, 188, 352, e_(62)), rond((-141, 200), e_(39)), rond((141, 200), e_(39)))
    elif m == 0x307: point(P, 0, 100, 42, 4, 18)
    elif m == 0x308: point(P, -122, 100, 42, 4, 18); point(P, 122, 100, 42, 4, 18)
    elif m == 0x30A: P.plus(anneau((0, 126), 96, 0, 360, e_(52)))
    elif m == 0x30B: feuille(P, -92); feuille(P, 92)
    elif m == 0x326: P.plus(petale((36, -56), (-44, -300), k_(84)))
    elif m == 0x327: P.plus(poly((-e_(26), 20), (e_(26), 20), (e_(26), -100), (-e_(26), -117)), anneau((-8, -170), 82, -150, 92, e_(54)), rond((-8+82*cos(radians(210)), -170+82*sin(radians(210))), e_(34)))
    elif m == 0x328: P.plus(anneau((26, -122), 124, 99, 262, e_(54)), rond((26+124*cos(radians(262)), -122+124*sin(radians(262))), e_(34)))
    return P.out(0)[1]
ACCENTS = (0x300, 0x301, 0x302, 0x303, 0x304, 0x306, 0x307, 0x308, 0x30A, 0x30B, 0x30C, 0x326, 0x327, 0x328)

# --- les lettres en plus
def barree(w, g, a, b, e=70, y=None): P = bas(); P.plus(pique(a, b, e_(e))); return w, g+P.out(0)[1]
@lettre('Ø')
def _(): w, g = L['O'](); P = Pierre(); P.plus(pique((40, -110), (w-40, H+110), e_(72))); return w, P.out(0)[1]+g
@lettre('ø')
def _(): w, g = L['o'](); P = Pierre(); P.plus(pique((20, -100), (w-20, X+100), e_(62))); return w, P.out(0)[1]+g
@lettre('Ð')
def _(): w, g = L['D'](); P = Pierre(); P.plus(pique((-100, H/2), (250, H/2), e_(80))); return w, g+P.out(0)[1]
L['Đ'] = L['Ð']
@lettre('đ')
def _(): w, g = L['d'](); x = w-76; P = bas(); P.plus(pique((x-200, 1130), (x+150, 1130), e_(72))); return w, g+P.out(0)[1]
@lettre('ħ')
def _(): w, g = L['h'](); P = bas(); P.plus(pique((-84, 1120), (276, 1120), e_(72))); return w, g+P.out(0)[1]
@lettre('Ħ')
def _(): w, g = L['H'](True); P = Pierre(); P.plus(pique((-40, 1090), (w+40, 1090), e_(78))); return w, g+P.out(0)[1]
@lettre('Ł')
def _(): w, g = L['L'](); P = Pierre(); P.plus(pique((-60, 560), (330, 800), e_(82))); return w, g+P.out(0)[1]
@lettre('ł')
def _(): w, g = L['l'](); P = bas(); P.plus(pique((-60, 560), (w+60, 760), e_(74))); return w, g+P.out(0)[1]
@lettre('Þ')
def _():
    P = Pierre(); x = T/2+30; h = l_(330); a, b = 330, 1110; q = (b-a)/2; r = rayon(h, q); y = a+q; P.arche(x, y, h, r, 1, 'd').arche(x, y, h, r, -1, 'd').verre(baie(x, y, y, h, r, True, 'd')); w = h-T; P.fin(anneau((x+T/2+w/2, y), w/2-t/2+10, 0, 360, t), foil_dans((x+T/2+w/2, y), w/2-t+10, .7, 3, 90, t*7/9, m=26.6))
    P.fige().pilier(x, HT, haut=HT).plus(chaperon(x, H+16)); return P.out(x+h+T/2)
@lettre('þ')
def _(): P, w, *_ = demi_lettre(1, H, amande, D_); return P.out(w)
@lettre('ð')
def _():
    P = bas(); x = 236; h = lb(184); r = 1.6*h; a = haut_ogive(h, r); y0, y1 = MX+a, 800-a; P.arche(x, y1, h, r).arche(x, y0, h, r, -1).verre(baie(x, y0, y1, h, r, True))
    for s in (1, -1): P.barre((x+s*h, y0), (x+s*h, y1), bout=1)
    courbe(P, (x+h, y1+100), (x-90, H-130)); P.barre((x+h, y1), (x+h, y1+101)); P.plus(rond((x-90, H-130), TB/2+8)).fige().plus(pique((x-90, 1010), (x+230, 1180), e_(70))); return P.out(2*x)
@lettre('Æ')
def _():
    w, g = L['A'](True); ge, he = L['E'](); P = Pierre(); x = 612; xr = x+T/2+330; h = 520
    P.barre((x-h, 0), (x-h, 150), g=False); r = rayon(h, H-130-150); P.arche(x, 150, h, r, 1, 'g').plus(pied(x-h)); yb = 520; q = r-T/2; xi = x-(sqrt(q*q-(yb-150)**2)-(r-h)); P.plus(barre((xi-20, yb), (x, yb), e_(76))); ok = 74
    P.fin(foil((x-T/2-ok-10, yb+e_(38)+ok-4), ok*.52, .8, 3, 90, t*7/9, 9))
    P.fige().plus(barre((x, 0), (x, H), T))
    for z in (True, False): console(P, x, xr, z, lambda cx, cy, r, e: bouton((cx+(r-e/2-5)*cos(radians(135)), cy+(r-e/2-5)*sin(radians(135))), (cx, cy), 24), e_(48))
    P.g.append(barre((x, 60), (x, H-60), G)); y = H/2; P.barre((x, y), (x+T/2+190, y), e_(88)).plus(fleur_couchee((x+T/2+186, y), 1.1)); return P.out(xr)
@lettre('Œ')
def _():
    P = Pierre(); h = l_(430); x = h+T/2; r = 1.6*h; r = rayon(h, H/2-86); y0 = y1 = H/2; xr = x+T/2+330; P.arche(x, y1, h, r, 1, 'g').arche(x, y0, h, r, -1, 'g').verre(miroir(baie(x, y0, y1, h, r, True, 'd'), x)); s = 92
    P.fin([miroir(q, x) for q in lobes([(x+h-T/2+6-s-6, H/2-88, s), (x+h-T/2+6-s-6, H/2+88, s)], (x+T/2, H/2), t, debut=-150, fin=150, bourgeon=17, bouts=t/2+4)])
    P.fige().plus(barre((x, 0), (x, H), T))
    for z in (True, False): console(P, x, xr, z, lambda cx, cy, r, e: bouton((cx+(r-e/2-5)*cos(radians(135)), cy+(r-e/2-5)*sin(radians(135))), (cx, cy), 24), e_(48))
    P.g.append(barre((x, 60), (x, H-60), G)); y = H/2; P.barre((x, y), (x+T/2+190, y), e_(88)).plus(fleur_couchee((x+T/2+186, y), 1.1)); return P.out(xr)
def e_droit(P, x):
    h, r, y0, y1 = mandorle(P, x); yb = 470+GRASB*.4; P.arche(x, y1, h, r).arche(x, y0, h, r, -1).barre((x-h, y0), (x-h, y1), bout=1).barre((x+h, yb), (x+h, y1), bout=1); P.plus(barre((x-h, yb), (x+h+TB/2, yb), e_(58))); fermoir(P, x+h, y0-DY-GRASB*.4, -1, r=r, dy=DY+GRASB*.4); P.verre(baie(x, yb, y1, h, r)); tb(P, x, y1, h, r, bas=-70); return x+h+62
def loin(P, x, d, xb, b):
    """de combien pousser la panse pour que son bouton du bas garde un peu d'air avec le socle, même en gras"""
    return max(0, x+P.T/2+d_(d)+26-(xb+8-2.35*k_(b)))
@lettre('æ')
def _():
    P = bas(); h = lb(288); x = h+TB/2; b = 64+GRASB*.5; q = (X-84-b)/2; y = b+q; r = rayon(h, q); P.arche(x, y, h, r, 1, 'g').arche(x, y, h, r, -1, 'g').verre(miroir(baie(x, y, y, h, r, True, 'd'), x)).fin([miroir(pose(p, (x, y)), x) for p in deux_lobes(h, r)])
    w = e_droit(P, x+lb(184)); a, d = TB/2, d_(32); P.fige().plus(barre((x, 0), (x, XT), TB), poly((x-a-d, 0), (x+a+d, 0), (x+a+d, d_(44)), (x+a, d_(44)), (x+a, d_(130)), (x-a, d_(130)), (x-a-d_(15), d_(108)), (x-a-d_(15), d_(88)), (x-a-d, d_(44)))).moins(lancette(x, HP, XT+2, GB)); P.plus(chaperon(x, X+12, TB, 2)); return P.out(w)          # le pilier du milieu sert aux deux ; à droite, son socle se fond dans le e
@lettre('œ')
def _():
    P = bas(); x = 236; h, r, y0, y1 = mandorle(P, x); P.arche(x, y1, h, r).arche(x, y0, h, r, -1).verre(baie(x, y0, y1, h, r, True)).barre((x-h, y0), (x-h, y1), bout=1).fin(rosace((x, X/2), h-TB/2-f_/2+7, 4, f_, .27, -1)); return P.out(e_droit(P, x+2*h))
@lettre('ß')
def _():
    P = bas(); x = 70; h = lb(150); xm = x+h; r = 1.8*h; y1 = H-MX-haut_ogive(h, r); P.arche(xm, y1, h, r).barre((x+2*h, y1), (x+2*h, y1-90), bout=1); m = 800; g = max(1, TB/104/k_(1)); xb = xm+34; xb += loin(P, x, 18, xb, 41*g); k = lb(262); courbe(P, (x+2*h, y1-89), (xb, m)); q = (m-MX)/2; r2 = rayon(k, q); P.arche(xb, MX+q, k, r2, 1, 'd').arche(xb, MX+q, k, r2, -1, 'd')
    P.fige().plus(bouton((xb+5, m+2), (-999, m+2), 36*g), bouton((xb+8, MX), (-999, MX), 41*g)).fin(oculus_libre(xb+k-TB/2-76, MX+q, 76)); P.fige().pilier(x, y1+1, d=18, joint=True); return P.out(xb+k+TB/2)
def oculus_libre(x, y, R): return [anneau((x, y), R-f_/2+8, 0, 360, f_)]+foil_dans((x, y), R-f_+8, .8, 4, 45, f_*.6, m=11.6)
@lettre('ẞ')
def _():
    P = Pierre(); x = T/2+30; h = l_(196); xm = x+h; r = 1.8*h; y1 = H-MH-haut_ogive(h, r); P.arche(xm, y1, h, r); m = 780; g = max(1, T/124/k_(1)); xb = xm+16; xb += loin(P, x, 20, xb, 49*g); courbe(P, (x+2*h, y1), (xb, m)); k = l_(296); q = (m-MH)/2; r2 = rayon(k, q); P.arche(xb, MH+q, k, r2, 1, 'd').arche(xb, MH+q, k, r2, -1, 'd'); P.fige().plus(bouton((xb+6, m), (-999, m), 38*g), bouton((xb+8, MH), (-999, MH), 49*g)); P.fin(festons((xb+k-r2, MH+q), r2-T/2, 3, -34, 34, t, 13, bouts=t/2+3)); P.fige().pilier(x, y1+1, d=20, joint=True); return P.out(xb+k+T/2)
L.update(S)
