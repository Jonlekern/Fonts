"""Les chiffres (dorés et calmes), les lettres en plus, la ponctuation, les signes, les accents et les deux ornements : le même fer, le même or."""
from lettres import *

DESSOUS = (0x326, 0x327, 0x328)


# ---------------------------------------------------------------- les chiffres : k l'atelier, o = True pour l'or
def zero(k, o):
    T = k.T; g = k.stade(0, M, 2*k.W-28, H-T)
    if o: k.dore(k.bague(0, M, 2.0), k.pousse(0, M+.5*T, k.q(196, .4)), k.pousse(0, M-.5*T, k.q(196, .4), 180))
    return g
def un(k, o):
    T = k.T; r = k.q(92); l = k.q(98); o and k.dore(k.bague(0, M+14, 2.4)); return U(k.fer(k.crosse(Fer(0, T/2, 90).ay(H-T/2-r).arc(r, 90), 1, r)), k.B(-l, l, T/2))
def deux(k, o):
    T = k.T; r = k.W-6; b = k.q(74, .8)
    def f(a):
        p = lambda l: Fer(-1, H-T/2, 0).av(1).arc(r, -90).av(k.q(96, -1)).arc(300, -a).av(l).arc(b, 90+a); return p(regle(lambda l: p(l).bas(), T/2, 0, 1200))
    a = regle(lambda a: min(q[0] for q in f(a).p), 4-k.W, 5, 60); g = f(a).ax(k.q(20, .2)); k.crosse(g, 1, 2.0*T, a=350)
    if o: m = min(g.p, key=lambda p: abs(p[1]-M+60)+(p[0] > r-1)*999); k.dore(k.bague(m[0], m[1], 2.4, a=math.degrees(m[2])+90))
    return U(k.fer(k.crosse(Fer(0, H-T/2, 180), 1, r)), k.fer(g))
def bout_milieu(k, o, x, y):
    """la barre du milieu du 3 et du ẞ : elle va vers la gauche et finit par une pousse, ou par une bille"""
    T = k.T
    if o: k.dore(k.bague(x+.2*T, y, 1.1, 1.7), k.pousse(x-.42*T, y, k.q(150, .2), 90)); return k.B(x, x+T, y)
    return k.bille(Fer(x+T, y, 180).ax(x-k.q(48, .2)))
def panse(k, x, y0, y1, r, fin, bille=False):
    """le ventre de droite, de (x, y1) jusqu'en bas ; fin : jusqu'où il revient, ou None pour une crosse (bille : pour une bille)"""
    T = k.T; f = Fer(x, y1, 0).ax(k.W-r).arc(r, -90).ay(y0+r).arc(r, -90)
    if fin is None: return k.bille(f.ax(k.q(-14, .3))) if bille else k.fer(k.crosse(f if f.x < 9 else f.ax(0), -1, k.W-6))
    return f.ax(fin).forge(T)
def trois(k, o):
    T = k.T; y = M+34; x = min(k.q(-6, .3), k.W-k.q(122)-1); r = k.W-6; return U(k.fer(k.crosse(Fer(0, H-T/2, 180), 1, r)), panse(k, -1, y, H-T/2, k.q(108), x), panse(k, x, T/2, y, k.q(122), None), bout_milieu(k, o, x, y))
def quatre(k, o):
    T, W = k.T, k.W; x = k.q(58, .5); y = 292; r = k.q(56, .7); a = regle(lambda a: Fer(x, y, 180).ax(r-W).arc(r, -(180-a)).ay(H).x, x-.35*T, 60, 89.5); g = et(Fer(x+k.q(70), y, 180).ax(r-W).arc(r, -(180-a)).ay(H+60).forge(T), boite(-999, 0, x+k.q(72), H))
    if o: k.dore(k.bague(x, y, 2.3), k.pousse(x+1.22*T, y, k.q(146, .3), -90)); g = et(g, boite(-999, 0, x+1.1*T, H))
    return U(g, k.V(x))
def cinq(k, o):
    T, W = k.T, k.W; x = 6-W; y = M+96; x1 = W-8
    if o: k.dore(k.pousse(x1-.8*T, H-.75*T, k.q(196, -.4), 180), k.bague(x+.45*T, y, 2.7))
    return U(k.V(x, y-T/2, H), k.B(x-T/2, x1, H-T/2), panse(k, x, T/2, y, k.q(126), None))
def six(k, o):
    T = k.T; r = k.W-8; h = 566; f = Fer(-r, T/2+r, 90).ay(H-T/2-r).arc(r, -90); k.crosse(f, -1, r); o and pend(k, f, k.q(172, -1.6)); return U(k.fer(f), k.stade(0, h/2, 2*r, h-T))
def sept(k, o):
    T = k.T; a = 74; r = k.q(70, .8); f = lambda l: Fer(-30*math.cos(rad(a)), -30*math.sin(rad(a)), a).av(l).arc(r, 180-a); g = f(regle(lambda l: f(l).haut(), H-T/2, 0, 1200)).av(k.q(96, .2)); k.crosse(g, 1, 2.0*T, a=350)
    if o: m = min(g.p[:len(g.p)//2], key=lambda p: abs(p[1]-M+40)); k.dore(k.bague(m[0], m[1], 2.4, a=a-90))
    return et(k.fer(g), boite(-900, 0, 900, 1200))
def huit(k, o):
    T = k.T; y = M+36; r = k.W-10; o and k.dore(k.bague(0, y, 2.4)); return U(k.stade(0, (y+H-T/2)/2, 2*r-26, H-T/2-y), k.stade(0, (y+T/2)/2, 2*r, y-T/2))
def neuf(k, o):
    g = six(k, o); k.OR[:] = [demi_tour(q) for q in k.OR]; return demi_tour(g)
CHIFFRES = (zero, un, deux, trois, quatre, cinq, six, sept, huit, neuf)


# ---------------------------------------------------------------- les lettres en plus
def AE(k, o):
    T = k.T; x = -k.W; w = k.q(100, .8); r = k.q(96); f = Fer(x, M, 90).ay(H-T/2-w).arc(w, 180).ay(T/2+r).arc(r, -90); k.crosse(f, -1, r, a=345); return U(E(k, o), k.fer(f), k.attache(x-2*w, x, 372))
def OE(k, o): w = k.q(106, .8); return U(E(k, o), k.stade(-k.W-w, M, 2*w, H-k.T))
def Dbar(k, o):
    T = k.T; x = -k.W; g = D(k, 0)
    if o: k.dore(k.bague(x, M, 2.2), k.pousse(x+1.16*T, M, k.q(160), -90)); return U(g, k.B(x-k.q(84), x+1.05*T, M))
    return U(g, k.B(x-k.q(84), x+k.q(98), M))
def Hbar(k, o): w = k.W+k.q(84); return U(H_(k, o), k.B(-w, w, H-168))
def biais(k, x, y, a, l, e=None): c, s = l*math.cos(rad(a)), l*math.sin(rad(a)); return trait(x-c, y-s, x+c, y+s, e or k.T)
def Lbar(k, o): x = 40-k.W; return U(L(k, o), biais(k, x, 610 if o else 540, 30, k.q(128)))
def Obar(k, o): a = 72; o and k.dore(k.bague(0, M, 2.4, a=a-90)); return U(k.stade(0, M, 2*k.W+16, H-k.T), biais(k, 0, M, a, k.q(532, .4)))
def Thorn(k, o): x = -k.W; g = bouge(P(k, o), 0, -196); k.OR[:] = [bouge(q, 0, -196) for q in k.OR]; return U(et(g, boite(x, 0, 999, H)), k.V(x))
def Eszett(k, o):
    T, W = k.T, k.W; y = M+34; r = W-8; b = k.q(58, .8); x = W-k.q(122)-1; f = Fer(8-W, 0, 90).ay(H-T/2-r).arc(r, -180).ay(y+b).arc(b, -90).ax(x).forge(T)
    if o: k.dore(k.bague(8-W, M-20, 2.4))
    return U(f, panse(k, x, T/2, y, k.q(122), None, True), k.B(x-.4*T, x+T, y))
PLUS = {'Æ': AE, 'Œ': OE, 'Ð': Dbar, 'Đ': Dbar, 'Ħ': Hbar, 'Ł': Lbar, 'Ø': Obar, 'Þ': Thorn, 'ẞ': Eszett}
BASSE = {'Æ': 'æ', 'Œ': 'œ', 'Ð': 'ð', 'Đ': 'đ', 'Ħ': 'ħ', 'Ł': 'ł', 'Ø': 'ø', 'Þ': 'þ', 'ẞ': 'ß'}


def signes(k):
    """{caractère: (fer, or)}, {accent: fer}, la griffe du Ľ"""
    T, W = k.T, k.W; E_, RP = k.q(44, .85), .76*T; ps = Atelier(k.q(66, .95)); K = .53                         # les petits chiffres : dessinés plus gras, puis réduits
    hz = lambda x0, x1, y, e=E_: boite(x0, y-e/2, x1, y+e/2)
    vt = lambda x, y0, y1, e=E_: boite(x-e/2, y0, x+e/2, y1)
    def suite(*g, e=52):
        o = g[0]
        for x in g[1:]: o = U(o, bouge(x, o.bounds[2]+e-x.bounds[0]))
        return o
    def oblique(x0, x1, y0, y1, e): q = (x1-x0)/(y1-y0); return et(trait(x0-90*q, y0-90, x1+90*q, y1+90, e), boite(-900, y0, 2000, y1))
    calme = lambda f: k.fait(f, 0)[0]
    # ------------------------------------------------------------ la ponctuation
    def point(x=0, y=RP, d=RP): return disque(x+d, y, d)
    def griffe(x=0, y=RP, d=RP, l=1.0): f = Fer(x+1.56*d, y, -90).arc(d*2.5*l, -62); return U(disque(x+d, y, d), f.forge(.88*d, fin='pointe', l1=f.L*.98))
    def points(b): return U(b, disque(RP, 560, RP))
    def exclam(): return U(k.V(0, 236, H), point(-RP))
    def question():
        r = W-10; f = Fer(-1, H-T/2, 0).av(1).arc(r, -90).ay(M+170).arc(r, -60).arc(r, 60).ay(236).forge(T); return U(k.fer(k.crosse(Fer(0, H-T/2, 180), 1, r)), f, point(-RP))
    def renverse(g): b = g.bounds; return demi_tour(g, (b[0]+b[2])/2)
    RA = .74*T
    def apo(): return griffe(0, H-RA, RA, 1.2)
    def apo_o(): g = apo(); b = g.bounds; return demi_tour(g, (b[0]+b[2])/2, (b[1]+b[3])/2)
    def bas_(): return griffe(0, RA, RA, 1.2)
    def droit(): return vt(0, H-236, H)
    def chevron(): w, h = 104, 196; e = E_*.96; g = et(trait(-60*w/h, M-60, w+60*w/h, M+h+60, e), boite(-500, M, 900, M+h)); return U(g, reflet(g))
    def chevrons(): return U(chevron(), bouge(chevron(), E_+76))
    def paren(): R = 1500; g = et(anneau(R, M, R, T), boite(-200, M-600, 400, M+600)); return g
    def crochet(): e = .92*T; return U(vt(0, -100, 1100, T), hz(-T/2, 124, 1100-e/2, e), hz(-T/2, 124, -100+e/2, e))
    def accolade(): e = .92*T; r = k.q(72, .5); f = Fer(150+r, 1100-e/2, 180).ax(2*r).arc(r, 90).ay(M+r).arc(r, -90).ax(-20); return U(f.forge(e), reflet(f.forge(e)))
    L_ = 320
    def moins_(): return hz(0, L_, M)
    def plus_(): return U(moins_(), vt(L_/2, M-L_/2, M+L_/2))
    def egal(): return U(hz(0, L_, M+58+.25*E_), hz(0, L_, M-58-.25*E_))
    def fois(): q = 132; return U(trait(0, M-q, 2*q, M+q, E_), trait(0, M+q, 2*q, M-q, E_))
    def divise(): d = .92*RP; return U(moins_(), disque(L_/2, M+E_/2+46+d, d), disque(L_/2, M-E_/2-46-d, d))
    def infer(): h, w = 176, L_-20; g = et(trait(-90*w/h, M-90, w+90*w/h, M+h+90, E_), boite(-900, M, w, 900)); return U(g, reflet(g))
    def asterisque(): y = H-150; return U(*[biais(k, 0, y, a, 146, .86*E_) for a in (30, 90, 150)])
    def diese(): d, h = k.q(74, .6), k.q(120, .5); return U(vt(-d, 150, 850), vt(d, 150, 850), *[hz(-d-104, d+104, M+s*h) for s in (-1, 1)])
    def petit(n, y=0, K=K): return bouge(ps.fait(CHIFFRES[n], 0)[0], 0, y, K, K)
    def rond(x, y, e=.84*E_): return k.stade(x, y, 132, 330, e)
    def pourcent(): return U(rond(0, H-165-.42*E_), oblique(118, 330, 0, H, .84*E_), rond(448, 165+.42*E_))
    def pourmille(): return U(pourcent(), rond(448+132+.84*E_+56, 165+.42*E_))
    def degre(): r = 92; return anneau(r, H-r-.4*E_, r, .8*E_)
    def fraction(a, b):
        p, q = petit(a, H-K*H), petit(b); w = p.bounds[2]; f = oblique(w-6, w+196, 0, H, .8*E_); return U(p, f, bouge(q, w+k.q(176, .8)-q.bounds[0]))
    CE = k.q(38, .5); RC_ = 318
    def cadre(): return anneau(0, M, RC_, CE)
    def copyright_(): r, h = 104, 330; f = Fer(-r, M, 90).ay(M+h/2-r).arc(r, -146).forge(CE); return U(cadre(), f, reflet(f))
    def registered(): x, y0, y1 = -88, M-178, M+178; r = 86; y = y1-CE/2-2*r+10; return U(cadre(), vt(x, y0, y1, CE), Fer(x, y1-CE/2, 0).ax(98-r).arc(r-5, -180).ax(x).forge(CE), et(trait(-10, y+20, -10+(y-y0+60)*.44, y0-40, CE), boite(-300, y0, 300, y)))
    def trademark():
        e, y0 = .78*E_, H-330; m = 66; f = Fer(0, H-e/2-m, 90).arc(m, -180).ay(y0).forge(e); f = U(f, miroir(f, 0), boite(-e/2, y0+80, e/2, H-e/2-m)); f = bouge(f, 2*m+e); return suite(U(boite(-98, H-e, 98, H), boite(-e/2, y0, e/2, H)), f, e=48)
    def ord_o(): return k.stade(0, H-150, 150, 300-.8*E_, .8*E_)
    def ord_a(): return U(ord_o(), vt(75, H-300, H, .8*E_))
    def numero(): return suite(calme(N), U(ord_o(), hz(-75-.4*E_, 75+.4*E_, H-376, .8*E_)), e=58)
    def dague(): return U(k.V(0, -60, H), hz(-122, 122, H-232, T))
    def ddague(): return U(k.V(0, -60, H+60), hz(-122, 122, H-190, T), hz(-122, 122, 250, T))
    def esper():
        """une seule barre, qui se croise une fois : un anneau en haut, un ventre en bas, une crosse au bout"""
        r = k.q(82, .7); y = H-T/2-r; b = k.q(128, .9); c = 25; f = lambda l: Fer(-r, y, 90).arc(r, -180).ay(y-60).arc(260, -c-9).av(l).arc(220, c+9); g = f(regle(lambda l: f(l).x, -b-10, 0, 700)); g.ay(T/2+b).arc(b, 180).ay(k.q(476, .4)); k.crosse(g, -1, k.q(70), a=350)
        h = Fer(-r, y+1, -90).ay(y-60).arc(260, c).av(900).forge(T); return U(k.fer(g), et(h, boite(-900, 0, 900, 1200)))
    def esper_(k_, o): g = esper(); k.dore(k.bague(k.q(-6, 0), H-T/2-k.q(82, .7)-k.q(243, .4), 3.0)); return g
    def arobase():
        e = .84*T; r = k.q(76, .8); q = k.q(46, .8); R = r+2*q; h = 300; f = Fer(r, M+h/2+k.q(30), -90).ay(M-h/2+q).arc(q, 180).ay(H-e/2-R).arc(R, 180).ay(e/2+R).arc(R, 90).ax(R*.62); return U(k.stade(0, M, 2*r, h, e), f.forge(e))
    def euro(): y = k.q(52, .7); return U(calme(C), *[hz(-W-k.q(76), k.q(40), M+s*y, .92*E_) for s in (-1, 1)])
    def dollar(): return U(calme(S), k.V(0, -110, T), k.V(0, H-T, H+110))
    def livre():
        x = -W+k.q(58); r = k.RC-10; return U(k.fer(k.crosse(Fer(x, T/2, 90).ay(H-T/2-r).arc(r, -90), -1, r)), k.B(x-k.q(84), x+k.q(136), M-20), k.B(x-k.q(84), x+20, T/2), k.fer(k.crosse(Fer(x, T/2, 0).av(k.q(120)), 1, 2.0*T, a=350)))
    def yen(): return U(calme(Y), *[hz(-k.q(134), k.q(134), y, .92*E_) for y in (M-70-k.q(70, .8), M-70-k.q(190, 2))])
    def cent(): r = W-14; f = Fer(-r, M, 90).ay(M+300-r).arc(r, -150).forge(T); return U(f, reflet(f), k.V(0, M+300, M+420), k.V(0, M-420, M-300))
    def pied_mouche(): r = 138; e = .82*E_; return U(et(disque(r, H-r, r), boite(-9, 0, r, 1200)), boite(r-1, H-2*r, 250, H), boite(250-e, -110, 250, H), boite(250+58, -110, 250+58+e, H), boite(230, H-e, 250+58+e, H))
    def section():
        r, e = k.q(100, .6), .92*T; y = 96; o = k.stade(0, M, 2*r, 2*(r+y), e); g = Fer(-r, M+y, 90).ay(H+60-e/2-r).arc(r, -180).av(k.q(34)).forge(e); return U(o, g, demi_tour(g))
    # ------------------------------------------------------------ les accents : le milieu en x = 0, le bas en y = 0 (ceux du dessous pendent)
    A_ = k.q(40, .72)
    def cadre_(g, y=0): b = g.bounds; return bouge(g, -(b[0]+b[2])/2, y-b[1])
    def aigu(l=190, e=A_*1.15): return cadre_(Fer(0, 0, 238).av(l).forge(e, fin='pointe', l1=l))
    def circ(): a, l = -44, 142; c, q = math.cos(rad(a)), math.sin(rad(a)); g = et(trait(-60*c, -60*q, l*c, l*q, A_), boite(0, -900, 900, 900)); return cadre_(U(g, miroir(g, 0)))
    def caron(): g = circ(); return bouge(g, 0, g.bounds[3], 1, -1)
    def tilde(): g = Fer(0, 0, 58).arc(62, -112).arc(62, 112); return cadre_(g.forge(A_*1.05, debut='pointe', fin='pointe', l0=g.L*.36, l1=g.L*.36), 14)
    def trema(): d = .60*T; g = k.q(30, .1); return U(disque(-d-g, d, d), disque(d+g, d, d))
    def anneau_(): r = 72; e = .74*A_; return anneau(0, r+e/2, r, e)
    def macron(): return boite(-112, 40, 112, 40+A_)
    def breve(): return cadre_(Fer(-92, 0, -72).arc(97, 144).forge(A_), 4)
    def double(): g = aigu(176, A_*1.02); w = g.bounds[2]-g.bounds[0]; return U(bouge(g, -w/2-3), bouge(g, w/2+3))
    def sous(g): return et(g, boite(-500, -500, 500, 18))
    def cedille(): g = Fer(-24, 40, -62).av(44).arc(54, -150); return sous(g.forge(.84*A_, fin='pointe', l1=110))
    def ogonek(): f = Fer(22, 40, -126).av(48).arc(56, 130).vol(70, 60, 24); return sous(f.forge(.84*A_, fin='pointe', l1=110))
    def virgule_b(): d = .58*T; return griffe(-d, -52-d, d)
    def griffe_haut(): d = .56*T; return griffe(0, H-d, d, 1.1)
    ACC = {0x300: lambda: miroir(aigu(), 0), 0x301: aigu, 0x302: circ, 0x303: tilde, 0x304: macron, 0x306: breve, 0x307: lambda: disque(0, RP, RP), 0x308: trema, 0x30A: anneau_, 0x30B: double, 0x30C: caron, 0x326: virgule_b, 0x327: cedille, 0x328: ogonek}
    # ------------------------------------------------------------ les ornements
    def lys(k, o):
        """la fleur de lys de la grille : trois pétales tenus par une bague de fer"""
        F = k.feuille; y = M-60; d = [F(0, y, 90, 480, 128, l0=.55), F(0, y-10, -90, 210, 70, l0=.4)]
        for s in (1, -1): d += [F(s*26, y-6, 90-s*20, 470, 92, -s*4, -s*196, .42), F(s*22, y, -90+s*26, 210, 46, s*10, s*130, .4)]
        k.dore(moins(U(*d), boite(-300, y-37, 300, y+37))); return U(boite(-96, y-23, 96, y+23), disque(-96, y, 23), disque(96, y, 23))
    def coq(k, o): y = M-40; k.dore(k.coquille(0, y+34, 330), k.pousse(0, y-34, 330, 180)); return U(boite(-110, y-20, 110, y+20), disque(-110, y, 20), disque(110, y, 20))
    simple = lambda g: (g, None)
    S_ = {'.': point(), ',': griffe(), ':': points(point()), ';': points(griffe()), '!': exclam(), '?': question(), '¡': renverse(exclam()), '¿': renverse(question()), '…': suite(point(), point(), point(), e=84), '·': point(0, M), '•': point(0, M, 1.9*RP),
          '’': apo(), '‘': apo_o(), '”': suite(apo(), apo(), e=26), '“': suite(apo_o(), apo_o(), e=26), '‚': bas_(), '„': suite(bas_(), bas_(), e=26), "'": droit(), '"': suite(droit(), droit(), e=52), '‹': chevron(), '«': chevrons(), '›': miroir(chevron()), '»': miroir(chevrons()),
          '-': hz(0, 176, M), '–': hz(0, 340, M), '—': hz(0, 620, M), '_': boite(0, -150-E_, 400, -150), '/': oblique(40, 330, -100, 1100, E_), '|': boite(0, -150, E_, 1150), '(': paren(), ')': miroir(paren()), '[': crochet(), ']': miroir(crochet()), '{': accolade(), '}': miroir(accolade()),
          '+': plus_(), '−': moins_(), '=': egal(), '×': fois(), '÷': divise(), '<': infer(), '>': miroir(infer()), '*': asterisque(), '#': diese(), '%': pourcent(), '‰': pourmille(), '°': degre(), '@': arobase(), '€': euro(), '$': dollar(), '£': livre(), '¥': yen(), '¢': cent(), '¶': pied_mouche(), '§': section(),
          '©': copyright_(), '®': registered(), '™': trademark(), 'ª': ord_a(), 'º': ord_o(), '†': dague(), '‡': ddague(), '№': numero(), '^': bouge(circ(), 0, 740, 1.5, 1.5), '~': bouge(tilde(), 0, M-70, 1.2, 1.2), '¼': fraction(1, 4), '½': fraction(1, 2), '¾': fraction(3, 4)}
    S_['\\'] = miroir(S_['/']); S_ |= {c: petit(i, -140) for i, c in enumerate('₀₁₂₃₄₅₆₇₈₉')} | {c: petit(i, H-K*H+30) for i, c in enumerate('⁰¹²³⁴⁵⁶⁷⁸⁹')}
    S_ = {c: simple(g) for c, g in S_.items()} | {'&': k.fait(esper_, 1), '⚜': k.fait(lys, 1), '❦': k.fait(coq, 1)}
    return S_, {m: f() for m, f in ACC.items()}, griffe_haut()
