"""Les chiffres, la ponctuation, les signes, les lettres en plus et les accents : le même fer, les mêmes rivets, les mêmes pointes."""
import math
from formes import *
from lettres import alphabet, H, SABRE

DESSOUS = (0x326, 0x327, 0x328)


def chiffres(T, rivets=True):
    """de 0 à 9"""
    _, _, K = alphabet(T, rivets); u, v, D, M, RO = K['u'], K['v'], K['D'], K['M'], K['RO']; riv, fini, tige, barre, enroule, sabre, BO, PT = (K[k] for k in 'riv fini tige barre enroule sabre BO PT'.split())
    bas, haut = M-RO, M+RO                          # l'axe du fer, en bas et en haut
    stade = lambda r, ht: U(disque(0, bas+ht-r, r+T/2), disque(0, bas+r, r+T/2), boite(-r-T/2, bas+r, r+T/2, bas+ht-r))
    def tete(r, x=0, y=haut, s=1): """le bout du haut qui part vers la gauche et s'enroule"""; return Fer(x, y, 180).arc(r, 38*s).vol(r, 1.4*u, 62*s).vol(1.4*u, .60*u, 195*s).forge(T, fin='boule', l1=v(330, 2.5))
    def zero(): r = 158; k = 4/3*math.tan(math.pi/8); g = stade(r, haut-bas); c = U(disque(0, haut-r, r-T/2), disque(0, bas+r, r-T/2), boite(-r+T/2, bas+r, r-T/2, haut-r)); return moins(g, c)
    def un(): q = 1.2*u; c = Fer(0, M, 90).ay(haut-q).arc(q, 208); return U(c.forge(T, fin='corne1', l1=q*rad(208)), tige(0, 2*u, M+1), K['ancre'](0))
    def deux():
        r = 142; f = Fer(0, haut, 0).arc(r, -119); f.ay(T/2); x = f.x; riv((x, T/2)); f.av(80); c = et(f.forge(T), boite(-900, 0, 900, 900))
        return U(tete(r), c, barre(x-D, x+20, T/2), enroule(Fer(x, T/2, 0).av(v(236, .4)), 1, v(73, .12), v(28, .22), v(212, -1.5)).forge(T, fin='boule', l1=v(324, -.6)))
    def trois():
        y = 368; a, b = (haut-y)/2, (y-bas)/2; return U(tete(a), Fer(0, haut, 0).arc(a, -180).forge(T), Fer(1, y, 180).av(92).forge(T, fin='pointe', l1=80), Fer(0, y, 0).arc(b, -180).forge(T), reflet(tete(b, y=H-bas)))
    def quatre():
        x, y, g = 92, v(196, .1), -178; riv((x, y), (g, y)); a = math.atan2(HB_-y, x-g); l = 60; d = trait(g-l*math.cos(a), y-l*math.sin(a), x+l*math.cos(a), HB_+l*math.sin(a), T); return U(sabre(x, 1), barre(g-.7*D, x+D, y), et(d, boite(-900, y, x, 900)))
    def cinq():
        x, y = -112, 414; b = (y-bas)/2; riv((x, H-T/2), (x, y)); return U(barre(x-.75*D, 176, H-T/2), tige(x, y-T/2, H-T/2), barre(x-.75*D, 12, y), Fer(10, y, 0).arc(b, -180).forge(T), reflet(tete(b, 11, H-bas)))
    def six():
        r = 178; q = 262; f = Fer(-r, bas+r, 90).ay(haut-q).arc(q, -84).vol(q*.62, 1.45*u, -62).vol(1.45*u, .60*u, -190); return U(anneau(0, bas+r, r, T), f.forge(T, fin='boule', l1=v(330, 2.5)))
    def sept():
        x = 172; f = Fer(x, H-T/2, -116).av(190).arc(900, 26); f = f.ay(-20); riv((x-4, H-T/2)); g = et(f.forge(T), boite(-900, 0, 900, H)); y = 318; m = min(f.p, key=lambda p: abs(p[1]-y))[0]; riv((m, y))
        return U(g, barre(m-D-10, m+D+10, y), enroule(Fer(x+.6*D, H-T/2, 180).ax(-96), 1, 1.5*u, .55*u).forge(T, **BO))
    def huit(): b = 177; a = (haut-bas)/2-b; riv((0, bas+2*b)); return U(anneau(0, bas+b, b, T), anneau(0, haut-a, a, T))
    def neuf(): return demi_tour(six())
    HB_ = v(632, -1.5)
    return [fini(f) for f in (zero, un, deux, trois, quatre, cinq, six, sept, huit, neuf)]


def dessin(T, rivets=True):
    """tout le jeu pour un fer d'épaisseur T : (LETTRES, CHIFFRES, SIGNES, ACCENTS, caron_alt)"""
    FORGE, SIMPLE, K = alphabet(T, rivets); CHIFFRES = chiffres(T, rivets); PETITS = chiffres(80+.3*(T-54), rivets)
    u, v, D, M, RO, HB, BB, B2, YP = (K[k] for k in 'u v D M RO HB BB B2 YP'.split()); riv, fini, tige, barre, sabre, panse, pied = (K[k] for k in 'riv fini tige barre sabre panse pied'.split())
    E, RP = v(50, .84), v(41, .5)                   # l'épaisseur des signes ; le rayon du point, une tête de rivet
    trou = lambda *p: riv(*p)
    def suite(*g, e=52):
        o = g[0]
        for x in g[1:]: o = U(o, bouge(x, o.bounds[2]+e-x.bounds[0]))
        return o
    hz = lambda x0, x1, y, e=E: boite(x0, y-e/2, x1, y+e/2)
    vt = lambda x, y0, y1, e=E: boite(x-e/2, y0, x+e/2, y1)
    def lame(f, e=E, l=None): """une lame pointue aux deux bouts"""; l = l or f.L*.46; return f.forge(e, debut='pointe', fin='pointe', l0=l, l1=l)

    # ------------------------------------------------------------ la ponctuation
    def point(x=0, y=RP-4, d=RP): return disque(x+d, y, d)
    def griffe(x=0, y=RP-4, d=RP, l=1.0):
        """une tête de rivet et sa pointe"""
        f = Fer(x+2*d-.44*d, y, -90).arc(d*2.4*l, -62); return U(disque(x+d, y, d), f.forge(.88*d, fin='pointe', l1=f.L*.98))
    def virgule(): return griffe()
    def points(b): return U(b, disque(RP, 400, RP))
    def exclam(): return U(Fer(0, H, -90).ay(200).forge(1.35*T, fin='pointe', l1=470), point(-RP))
    def question():
        def f(R): return Fer(0, 190, 90).av(14).vol(150, 210, -44).vol(420, R, 24).arc(R, 110)
        R = regle(lambda R: f(R).haut(), M+RO, 60, 300); g = f(R).arc(R, 30).vol(R, 1.4*u, 60).vol(1.4*u, .60*u, 195).forge(T, fin='boule', l1=v(330, 2.5)); return U(g, point(-RP))
    def renverse(g): b = g.bounds; return demi_tour(g, (b[0]+b[2])/2, M)
    RA = RP*.86
    def apo(): return griffe(0, H-RA, RA)
    def apo_o(): g = apo(); b = g.bounds; return demi_tour(g, (b[0]+b[2])/2, (b[1]+b[3])/2)
    def bas_(): return griffe(0, RA-4, RA)
    def droit(): return Fer(0, H, -90).av(210).forge(1.05*T, fin='pointe', l1=200)
    def chevron(): w, h = 118, 172; e = E*.98; g = et(trait(-60*w/h, M-60, w+60*w/h, M+h+60, e), boite(-500, M, 900, M+h)); return U(g, reflet(g))
    def chevrons(): return U(chevron(), bouge(chevron(), E+78))
    def oblique(x0, x1, y0, y1, e): k = (x1-x0)/(y1-y0); return et(trait(x0-90*k, y0-90, x1+90*k, y1+90, e), boite(-900, y0, 2000, y1))
    def barre_o(): return oblique(40, 340, -110, 810, E)
    def paren(): R, a = 560, 52; return lame(Fer(0, 0, 270-a).arc(R, 2*a), 1.1*T, 260)
    def paren_(): g = paren(); b = g.bounds; return bouge(g, -b[0], M-(b[1]+b[3])/2)
    def crochet(): trou((0, 780), (0, -80)); return U(vt(0, -130, 830), hz(-.42*D, 158, 780), hz(-.42*D, 158, -80))
    def accolade(): f = Fer(250, 830-E/2, 180).ax(196).arc(80, 90).ay(424).arc(74, -90).ax(0); g = f.forge(E); trou((44, M)); return U(g, reflet(g), hz(0, 90, M))
    L_ = 440
    def moins_(): return hz(0, L_, M)
    def plus_(): trou((L_/2, M)); return U(moins_(), vt(L_/2, M-L_/2, M+L_/2))
    def egal(): return U(hz(0, L_, M+76+.2*E), hz(0, L_, M-76-.2*E))
    def fois(): q = 172; trou((q, M)); return U(trait(0, M-q, 2*q, M+q, E), trait(0, M+q, 2*q, M-q, E))
    def divise(): d = RP*.92; return U(moins_(), disque(L_/2, M+E/2+50+d, d), disque(L_/2, M-E/2-50-d, d))
    def infer(): h, w = 205, L_-20; e = E; g = et(trait(-90*w/h, M-90, w+90*w/h, M+h+90, e), boite(-900, M, w, 900)); return U(g, reflet(g))
    def asterisque(): trou((0, 536)); q = lambda a: lame(Fer(-168*math.cos(rad(a)), 536-168*math.sin(rad(a)), a).av(336), E*1.05, 150); return U(q(30), q(90), q(150))
    def diese():
        """un morceau de grille"""
        d, ys = v(94, .2), (M-v(94, .2), M+v(94, .2)); trou(*[(s*d, y) for s in (-1, 1) for y in ys]); return U(vt(-d, 60, 640), vt(d, 60, 640), *[hz(-d-150, d+150, y) for y in ys])
    KP = .56                                        # les petits chiffres n'ont pas de rivets : trop petits pour se lire, `bouche` les remplit
    def petit(n, y=0, k=KP): return bouge(PETITS[n](), 0, y, k, k)
    def inf(n): return lambda: petit(n, -150)
    def sup(n): return lambda: petit(n, H-KP*H+30)
    rond_ = lambda x, y, r=86, ht=330, e=.86*E: moins(U(disque(x+r, y+ht-r, r), disque(x+r, y+r, r), boite(x, y+r, x+2*r, y+ht-r)), U(disque(x+r, y+ht-r, r-e), disque(x+r, y+r, r-e), boite(x+e, y+r, x+2*r-e, y+ht-r)))
    def pourcent(): return U(rond_(0, 370), oblique(196, 444, 0, H, .86*E), rond_(468, 0))
    def pourmille(): return U(pourcent(), rond_(468+172+56, 0))
    def degre(): r = 116; return anneau(r, H-r, r-.42*E, .84*E)
    def fraction(a, b): p = petit(a, H-KP*H); q = petit(b); w = p.bounds[2]; return U(p, oblique(w-34, w+206, 0, H, .8*E), bouge(q, w+(150 if b == 4 else 190)-q.bounds[0]))
    CE = v(41, .5)
    def cadre(): return anneau(366, M, 366-CE/2, CE)
    def arc_c(cx, cy, R, a, e, l): return Fer(cx+R*math.cos(rad(a)), cy+R*math.sin(rad(a)), a+90).arc(R, 360-2*a).forge(e, debut='pointe', fin='pointe', l0=l, l1=l)
    def copyright_(): return U(cadre(), arc_c(374, M, 162, 40, 1.08*CE, 190))
    def registered(): x, e, y0, y1 = 290, CE, 170, 532; y = 338; r = (y1-e/2-y)/2; return U(cadre(), boite(x-e/2, y0, x+e/2, y1), Fer(x, y1-e/2, 0).ax(398).arc(r, -180).ax(x).forge(e), et(trait(388, y+30, 388+(y+30-y0+40)*.36, y0-40, e), boite(0, y0, 900, y)))
    def trademark():
        e, y0 = .78*E, 392; m = 74; f = Fer(0, H-e/2-m, 90).arc(m, -180).ay(y0).forge(e); f = U(f, miroir(f, 0), boite(-e/2, y0+70, e/2, H-e/2-m)); return suite(U(boite(-112, H-e, 112, H), boite(-e/2, y0, e/2, H)), f, e=52)
    def ord_o(): return anneau(132, H-132, 132-.41*E, .82*E)
    def ord_a(): return U(ord_o(), boite(264-.82*E, H-264, 264, H))
    def numero(): return suite(SIMPLE['n'].nu(), U(ord_o(), hz(0, 264, 344, .82*E)), e=60)
    def dague(): trou((0, 520)); return U(Fer(0, H, -90).ay(-110).forge(1.1*T, fin='pointe', l1=430), hz(-150, 150, 520, T))
    def ddague(): trou((0, 520), (0, 130)); return U(Fer(0, -140, 90).ay(790).forge(1.1*T, debut='pointe', fin='pointe', l0=150, l1=150), hz(-150, 150, 520, T), hz(-150, 150, 130, T))
    def esper():
        """une seule barre, qui se croise deux fois"""
        R, R2 = 112, 152; b = Fer(0, M+RO, 0).arc(R, -140); y2 = M-RO+R2*(1+math.cos(rad(40))); b.ay(y2).arc(R2, 140).vol(520, 190, 56)
        a = Fer(1, M+RO, 180).av(2).arc(R, 132).ay(-70); g = b.forge(T, fin='pointe', l1=v(230, 1)); return U(g, et(a.forge(T), boite(-900, 0, 900, 900)))
    def arobase():
        """la hampe repasse sous l'anneau et file en grand cercle, comme les anneaux de la grille"""
        e = .86*T; R, r = 372-e/2, 112; q = (R-r)/2; f = Fer(r, M+r+30, -90).ay(M-30).arc(q, 180).ay(M).arc(R, 302); trou((r, M)); return U(anneau(0, M, r, e), f.forge(e, fin='pointe', l1=260))
    def euro():
        x = -RO; ys = (M-v(56, .5), M+v(56, .5)); xs = [-math.sqrt(RO**2-(y-M)**2) for y in ys]; trou(*zip(xs, ys)); return U(SIMPLE['c'].nu(), *[hz(a-.8*D, 60, y) for a, y in zip(xs, ys)])
    def dollar(): q = M-RO; trou((0, q), (0, H-q)); return U(SIMPLE['s'].nu(), vt(0, -100, q+1, T), vt(0, H-q-1, 800, T))
    def livre():
        x = 0; r = 122; f = Fer(x, M, 90).ay(M+RO-r).arc(r, -150).vol(r, 1.4*u, -40).vol(1.4*u, .6*u, -150).forge(T, fin='boule', l1=v(300, 2)); trou((x, 330), (x, T/2)); return U(f, tige(x, T/2, M+1), hz(x-D, x+190, 330), K['enroule'](Fer(x, T/2, 0).av(v(216, .5)), 1, v(73, .12), v(28, .22), v(212, -1.5)).forge(T, fin='boule', l1=v(324, -.6)), barre(x-D, x+20, T/2))
    def yen(): ys = (v(96, -.3), v(96, -.3)+v(110, .4)); trou(*[(0, y) for y in ys]); return U(SIMPLE['y'].nu(), *[hz(-168, 168, y) for y in ys])
    def cent(): R = 186; return U(arc_c(0, M, R, 42, E, 200), vt(0, M+R, M+R+118), vt(0, M-R-118, M-R))
    def pied_mouche(): r = 176; e = .82*E; return U(et(disque(r, H-r, r), boite(-9, 0, r, 900)), boite(r-1, H-2*r, 330, H), boite(330-e, -110, 330, H), boite(330+66, -110, 330+66+e, H), boite(300, H-e, 330+66+e, H))
    def section():
        """un anneau pris entre deux crochets"""
        r, e = 128, .92*T; f = Fer(-r, 400, 90).ay(H+90-e/2-r).arc(r, -128).vol(r, r*.7, -36); k = f.forge(e, fin='pointe', l1=170); y = 100; o = moins(U(disque(0, M+y-20, r+e/2), disque(0, M-y+20, r+e/2), boite(-r-e/2, M-y+20, r+e/2, M+y-20)), U(disque(0, M+y-20, r-e/2), disque(0, M-y+20, r-e/2), boite(-r+e/2, M-y+20, r-e/2, M+y-20))); return U(o, k, demi_tour(k))
    def circ(): return bouge(accent_circ(), 0, 530)
    def tilde_(): g = bouge(accent_tilde(), 0, 0, 1.25, 1.25); b = g.bounds; return bouge(g, 0, M-(b[1]+b[3])/2)

    # ------------------------------------------------------------ les lettres en plus, forgées puis simples
    def AE(f):
        q = pied(Fer(v(18, .3), HB+T/2-1, -69)); g = et(miroir(q.forge(T, **K['PA']), 0), boite(-900, -9, 0, HB+T/2)); x = -K['a_hauteur'](q, M); trou((x, M)); return U((FORGE['E'] if f else SIMPLE['e']).nu(), g, barre(x-D, 0, M))
    def OE(f): return U((FORGE['E'] if f else SIMPLE['e']).nu(), Fer(1-D, HB, 180).av(1).arc((HB-BB)/2, 180).av(1).forge(T))
    def Dbar(f): trou((0, M)); return U((FORGE['D'] if f else SIMPLE['d']).nu(), barre(-D-24, 118, M))
    def Hbar(f): d = v(172, .2); S = (lambda x, c: sabre(x, c)) if f else (lambda x, c: tige(x)); return U(S(-d, -1), S(d, 1), K['croise'](d, (v(590, -.4), M, M-B2) if f else (v(590, -.4), M)))
    def travers(x, y, a, l, e=T): return Fer(x-l*math.cos(rad(a)), y-l*math.sin(rad(a)), a).av(2*l)
    def Lbar(f): trou((0, 384)); return U((FORGE['L'] if f else SIMPLE['l']).nu(), lame(travers(0, 384, 28, 158), T, 130) if f else trait(-126, 384-67, 126, 384+67, T))
    def Obar(f): g = travers(0, M, 52, 470); return U((FORGE['O'] if f else SIMPLE['o']).nu(), lame(g, T, 230))
    def Thorn(f): y0, y1 = 190, 498; return U(sabre(0) if f else tige(0), panse(y0, y1, v(105)))
    def Eszett(f):
        r = 128; y = 404; b = (y-(M-RO))/2; g = Fer(0, M, 90).ay(M+RO-r).arc(r, -180); q = 2*r-v(118, .4); g.ay(y+q).arc(q, -90); g.ax(v(98, .4)); h = Fer(v(98, .4), y, 0).ax(v(128, .3)).arc(b, -180).vol(b, b*.9, -26).forge(T, fin='pointe', l1=b*2.1)
        s = et(sabre(0), boite(-900, -900, 900, M+1)) if f else tige(0, 0, M+1); return U(s, g.forge(T), h)
    PLUS = {'Æ': AE, 'Œ': OE, 'Ð': Dbar, 'Đ': Dbar, 'Ħ': Hbar, 'Ł': Lbar, 'Ø': Obar, 'Þ': Thorn, 'ẞ': Eszett}
    BASSE = {'Æ': 'æ', 'Œ': 'œ', 'Ð': 'ð', 'Đ': 'đ', 'Ħ': 'ħ', 'Ł': 'ł', 'Ø': 'ø', 'Þ': 'þ', 'ẞ': 'ß'}
    LETTRES = {**FORGE, **{c: fini(lambda f=f: f(True)) for c, f in PLUS.items()}, **SIMPLE, **{BASSE[c]: fini(lambda f=f: f(False)) for c, f in PLUS.items()}}

    # ------------------------------------------------------------ les accents : le milieu en x = 0, le bas en y = 0 (ceux du dessous pendent)
    A = v(46, .72)
    def cadre_(g, y=0): b = g.bounds; return bouge(g, -(b[0]+b[2])/2, y-b[1])
    def accent_aigu(l=198, e=A*1.22): return cadre_(Fer(0, 0, 240).av(l).forge(e, fin='pointe', l1=l))
    def accent_grave(): return miroir(accent_aigu(), 0)
    def accent_circ(): f = Fer(0, 0, -28).vol(300, 180, -34); g = et(U(f.forge(A*1.2, fin='pointe', l1=f.L), Fer(0, 0, 152).av(60).forge(A*1.2)), boite(-.5, -900, 900, 900)); return cadre_(U(g, miroir(g, 0)))
    def accent_caron(): g = accent_circ(); return bouge(g, 0, g.bounds[3], 1, -1)
    def accent_tilde(): g = Fer(0, 0, 56).arc(82, -106).arc(82, 106); return cadre_(lame(g, A*1.12, g.L*.4), 8)
    def accent_trema(): d = .92*RP; return U(disque(-d-32, d+4, d), disque(d+32, d+4, d))
    def accent_point(): return disque(0, RP+4, RP)
    def accent_rond(): r = 92; e = .78*A; return anneau(0, r, r-e/2, e)
    def accent_macron(): return boite(-140, 40, 140, 40+1.05*A)
    def accent_breve(): return cadre_(lame(Fer(-112, 0, -76).arc(115, 152), A*1.2, 140), 4)
    def accent_double(): g = accent_aigu(188, A*1.08); w = g.bounds[2]-g.bounds[0]; return U(bouge(g, -w/2-4), bouge(g, w/2+4))
    def sous(g): return et(g, boite(-500, -500, 500, 18))              # le haut entre dans le fer de la lettre : la soudure ne se voit pas
    def cedille(): f = Fer(-26, 40, -58).av(40).arc(50, -128).vol(58, 44, -34); return sous(f.forge(A, fin='pointe', l1=126))
    def ogonek(): f = Fer(20, 40, -128).av(50).arc(66, 122).vol(80, 60, 30); return sous(f.forge(A, fin='pointe', l1=120))
    def virgule_b(): return griffe(-.86*RP, -64-.86*RP, .86*RP)
    def caron_alt(): return griffe(0, H-.8*RP, .8*RP)
    ACCENTS = {0x300: accent_grave, 0x301: accent_aigu, 0x302: accent_circ, 0x303: accent_tilde, 0x304: accent_macron, 0x306: accent_breve, 0x307: accent_point, 0x308: accent_trema, 0x30A: accent_rond, 0x30B: accent_double, 0x30C: accent_caron,
               0x326: virgule_b, 0x327: cedille, 0x328: ogonek}

    SIGNES = {'.': point, ',': virgule, ':': lambda: points(point()), ';': lambda: points(virgule()), '!': exclam, '?': question, '¡': lambda: renverse(exclam()), '¿': lambda: renverse(question()),
              '…': lambda: suite(point(), point(), point(), e=96), '·': lambda: point(0, M), '•': lambda: point(0, M, 2*RP), '’': apo, '‘': apo_o, '”': lambda: suite(apo(), apo(), e=30), '“': lambda: suite(apo_o(), apo_o(), e=30), '‚': bas_, '„': lambda: suite(bas_(), bas_(), e=30),
              "'": droit, '"': lambda: suite(droit(), droit(), e=52), '‹': chevron, '«': chevrons, '›': lambda: miroir(chevron()), '»': lambda: miroir(chevrons()),
              '-': lambda: hz(0, 236, M), '–': lambda: hz(0, 460, M), '—': lambda: hz(0, 820, M), '_': lambda: boite(0, -170, 560, -170+E), '/': barre_o, '\\': lambda: miroir(barre_o()), '|': lambda: boite(0, -170, E, 850),
              '(': paren_, ')': lambda: miroir(paren_()), '[': crochet, ']': None, '{': accolade, '}': None, '+': plus_, '−': moins_, '=': egal, '×': fois, '÷': divise, '<': infer, '>': lambda: miroir(infer()),
              '*': asterisque, '#': diese, '%': pourcent, '‰': pourmille, '°': degre, '&': esper, '@': arobase, '€': euro, '$': dollar, '£': livre, '¥': yen, '¢': cent, '¶': pied_mouche, '§': section, '©': copyright_, '®': registered, '™': trademark, 'ª': ord_a, 'º': ord_o,
              '†': dague, '‡': ddague, '№': numero, '^': circ, '~': tilde_, '¼': lambda: fraction(1, 4), '½': lambda: fraction(1, 2), '¾': lambda: fraction(3, 4)}
    SIGNES |= {c: inf(i) for i, c in enumerate('₀₁₂₃₄₅₆₇₈₉')} | {c: sup(i) for i, c in enumerate('⁰¹²³⁴⁵⁶⁷⁸⁹')}
    percer = {c: fini(f) for c, f in SIGNES.items() if f}
    SIGNES = {c: percer[c] if f else (lambda q='['if c == ']' else '{': miroir(percer[q]())) for c, f in SIGNES.items()}
    return LETTRES, CHIFFRES, SIGNES, ACCENTS, caron_alt, K['COURTS']
