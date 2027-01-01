"""La ponctuation, les signes et les accents : le point est un petit pied de verre, la virgule est la queue du S."""
from formes import *
from lettres import alphabet, entre, GRAISSES, Poids

H = 700
DESSOUS = (0x326, 0x327, 0x328)


def dessin(p):
    """tout le jeu pour un poids : (LETTRES, CHIFFRES, SIGNES, ACCENTS, caron_alt, outils)"""
    L, CHIFFRES, O = alphabet(p); gros = GRAISSES['74'][1]; PL, PETITS, _ = alphabet(entre(p, gros, .62))
    a, b, f, h = p.a*K, p.b*K, p.f*K, p.h*K; e = .3*p.h*K+.19*a                                       # e : la demi-épaisseur des signes
    l0, l1, lh = .74*a+4, .56*b+14, .86*a+13                                                          # le point : haut, bas, hauteur
    def moitie(x0, y0, x1, y1): return boite(x0, y0, x1, y1)
    def c(t): return D(' '.join(str(float(x)/K) if x[0] in '-0123456789.' else x for x in t.split()))     # un contour écrit sur 700
    def double_(g, y=350): return U(g, bouge(g, 0, 2*y, 1, -1))
    def suite(*g, e=52):
        o = g[0]
        for x in g[1:]: o = U(o, bouge(x, o.bounds[2]+e-x.bounds[0]))
        return o

    # ------------------------------------------------------------ la ponctuation
    def goutte(x=0, y=0, k=1): u, v, t = l0*k, l1*k, lh*k; d = (v-u)/2; return c(f'M {x+d} {y+t} L {x+d+u} {y+t} C {x+d+u} {y+.5*t} {x+v-.35*d} {y+.2*t} {x+v} {y} L {x} {y} C {x+.35*d} {y+.2*t} {x+d} {y+.5*t} {x+d} {y+t} Z')
    def lame(y=0, k=1): w, t = (l0+.16*a+6)*k, lh*k; z = .95*a*k+52; q = (.62*a+18)*k; return c(f'M 0 {y+t} L {w} {y+t} L {w} {y+.5*t} C {w} {y-.3*z} {.45*w} {y-.8*z} {-.42*w} {y-z} L {-.42*w} {y-z+q} C {-.06*w} {y-z+q+14} 0 {y-.1*t} 0 {y+.1*t} Z')
    def virgule(): return bouge(lame(), .42*(l0+.16*a+6), 0)
    def points(bas): g = goutte(); q = (bas.bounds[0]+bas.bounds[2])/2+(0 if bas.bounds[1] > -10 else .2*l1); return U(bas, bouge(g, q-l1/2, 330))
    def exclam(): w = .96*a+6; d = .5*(b-a)*.8; return U(c(f'M {-w/2-.25*d} {H} L {w/2+.25*d} {H} C {w/2-.02*w} 480 {.4*w} 330 {.3*w} {lh+74} L {-.3*w} {lh+74} C {-.4*w} 330 {-w/2+.02*w} 480 {-w/2-.25*d} {H} Z'), goutte(-l1/2))
    def question():
        x = 300+.42*p.k; i = x-.98*a; m = .46*x; y = lh+74; r_ = .5*f+.33*a; return U(c(f'M 4 {630-.14*h} C 42 686 90 {H+8} 145 {H+8} C 238 {H+8} {x} 644 {x} 546 C {x} 410 {m+r_+6} 360 {m+r_} {y} L {m-r_} {y} C {m-r_-4} 350 {i} 430 {i} 538 C {i} 616 182 {704-h} 133 {704-h} C 84 {704-h} 42 {665-h} 4 {630-1.12*h} Z'), goutte(m-l1/2))
    def renverse(g): q = g.bounds; return demi_tour(g, (q[0]+q[2])/2, H/2)
    def apo(): return bouge(lame(H-lh, .94), .4*(l0+.16*a+6), .06*lh)
    def apo_o(): g = apo(); q = g.bounds; return demi_tour(g, (q[0]+q[2])/2, (q[1]+q[3])/2)
    def bas_(): return bouge(lame(0, .94), .4*(l0+.16*a+6), 0)
    def droit(): u, v = .62*a+4, .5*b+6; d = (v-u)/2; return c(f'M {d} {H} L {d+u} {H} C {d+u} 600 {v-.3*d} 520 {v} 455 L 0 455 C {.3*d} 520 {d} 600 {d} {H} Z')
    def chevron(): v, w, t = 176, 118, 2.5*e+8; return double_(c(f'M 0 350 L {w} {350+v} L {w+t} {350+v} L {t} 350 Z'))
    def chevrons(): return U(chevron(), bouge(chevron(), 2.5*e+70))
    def barre_h(l, y=350, q=None, x=0): q = q or e; return boite(x, y-q, x+l, y+q)
    def oblique(x0, x1, y0, y1, q): u = (x1-x0)/(y1-y0); return et(trait(x0-90*u, y0-90, x1+90*u, y1+90, q), boite(-900, y0, 2000, y1))
    def barre(): return oblique(40, 300, -80, 780, e)
    def paren(): w = .34*a+8; return c(f'M 196 800 C 60 680 0 520 0 330 C 0 150 60 0 196 -110 L 196 {-110+1.3*w+20} C {96+w} 30 {2*w+10} 170 {2*w+10} 340 C {2*w+10} 510 {96+.7*w} 660 196 {800-1.1*w} Z')
    def crochet(): return U(boite(0, -110, .62*a+10, 800), boite(0, 800-1.7*e, 176, 800), boite(0, -110, 176, -110+2.3*e))
    def accolade(): return double_(Ruban(226, 800-e, 180).ax(196).to(70, 90).ay(424).to(66, -90).ax(0).plein(e), 345)
    def plus_(): return U(barre_h(420), boite(210-e, 140, 210+e, 560))
    def egal(): return U(barre_h(420, 350+40+e), barre_h(420, 350-40-e))
    def fois(): q = 210*math.sqrt(.5)+16; return U(trait(210-q, 350-q, 210+q, 350+q, e), trait(210-q, 350+q, 210+q, 350-q, e))
    def divise(): g = bouge(goutte(k=.8), 210-.4*l1, 0); v = e+44; return U(barre_h(420), bouge(g, 0, 350+v), bouge(g, 0, 350-v-.8*lh))
    def infer(): t = 2.33*e; q = (230-t/2)/420; return poly((0, 350+t/2), (420, 580), (420, 580-t), (420-(230-t)/q, 350), (420, 120+t), (420, 120), (0, 350-t/2))
    def asterisque(): q = lambda t: trait(150-150*math.cos(rad(t)), 550-150*math.sin(rad(t)), 150+150*math.cos(rad(t)), 550+150*math.sin(rad(t)), .86*e); return U(*[q(t) for t in (30, 90, 150)])
    def diese(): q = .84*e; v = lambda x: oblique(x, x+76, 0, H, q); return U(v(120+.1*a), v(300+.3*a), barre_h(470+.5*a, 236, q), barre_h(470+.5*a, 470, q, 26))
    def petit(n, y=0, k=.56): return bouge(PETITS[n](), 0, y, k, k)
    def rond_(x, y, w=150, ht=318):
        w += .3*a; q = .78*e+.1*a; return moins(O['oeuf'](x/K, (x+w)/K, y/K, (y+ht)/K, .4, .28), O['oeuf']((x+1.9*q)/K, (x+w-1.5*q)/K, (y+2.1*q)/K, (y+ht-1.5*q)/K, .38, .26))
    def pourcent(): w = 150+.3*a; return U(rond_(0, 388), oblique(w-30, w+176, 0, H, .8*e), rond_(w+136, -6))
    def pourmille(): w = 150+.3*a; return U(pourcent(), rond_(2*w+172, -6))
    def degre(): return anneau(104, H-104, 104-.72*e, .72*e)
    def fraction(i, j):
        g = petit(i, 308); g = bouge(g, -g.bounds[0]); w = g.bounds[2]; q = petit(j); return U(g, oblique(w-30, w+186, 0, H, .7*e), bouge(q, w+126-q.bounds[0]))
    def cadre(): q = .62*e; return anneau(350, 350, 350-q, q)
    def dans(t, k, x=350, y=350): g = bouge(PL[t](), 0, 0, k, k); q = g.bounds; return U(cadre(), bouge(g, x-(q[0]+q[2])/2, y-(q[1]+q[3])/2))
    def copyright_(): return dans('C', .5, 346)
    def registered(): return dans('R', .5, 356)
    def trademark(): t, m = bouge(PL['T'](), 0, H*.54, .46, .46), bouge(PL['M'](), 0, H*.54, .46, .46); return suite(t, m, e=34)
    def ord_o(): g = bouge(moins(O['oeuf'](-34, 430, 0, 1000, .4, .28), O['oeuf'](-34+1.5*p.a, 430-p.a, 1.1*p.b, 1000-1.5*p.h, .36, .26)), 24, H*.5, .5, .5); return g
    def ord_a(): return bouge(PL['A'](), 20, H*.5, .5, .5)
    def numero(): g = ord_o(); return suite(L['N'](), U(g, boite(0, H*.5-44-1.5*e, 230, H*.5-44)), e=52)
    def dague(): return U(c(f'M {160-.6*a-2} {H} L {160+.6*a+2} {H} C {160+.5*a} 400 {160+.3*a+6} 100 {160+.2*a+5} -100 L {160-.2*a-5} -100 C {160-.3*a-6} 100 {160-.5*a} 400 {160-.6*a-2} {H} Z'), barre_h(320, 512))
    def ddague(): return U(boite(160-e, -100, 160+e, H), barre_h(320, 512), barre_h(320, 88))
    def esper():
        """l'esperluette : la petite tête du R, la panse du B, la jambe qui file à droite"""
        P = p; A_, B1, F1, H1, k = P.a, P.b, P.f, P.h, P.k; x1 = 430+.8*k; m = 226+.5*k; yb = .64*B1+4; bord = min(x1-40, x1+40-1.15*F1); oeuf = O['oeuf']
        tete = oeuf(m-148-.15*k, m+150+.15*k, 560, 1012, .52, .3); otete = oeuf(m-148-.15*k+.92*A_, m+150+.15*k-.66*A_, 560+1.15*H1, 1012-H1, .5, .3)
        panse = D(f'M {m-60} 700 C {m-170} 600 -34 440 -34 268 C -34 90 60 -12 206 -12 C 380 -12 {x1+20} 130 {x1+70} 420 L {x1+150} 420 L {x1+150} {420+1.15*H1} L {bord} {420+1.15*H1} L {bord} 420 L {x1+70-1.15*F1-8} 420 C {x1-50} 230 {.5*x1+110} {yb} {.5*x1+10} {yb} C {.5*x1-60} {yb} {-34+1.25*A_} {yb+.4*(310-yb)} {-34+1.25*A_} 310 C {-34+1.25*A_} 420 {m-60} 540 {m+40} 640 Z')
        x2 = x1+150; w = .86*B1+20; jambe = D(f'M {m-120} 800 C {m-60} 560 {x2-w-150} 220 {x2-w} 0 L {x2} 0 C {x2-150} 190 {m+110} 430 {m+24} 700 Z')
        return U(moins(U(tete, panse), otete), moins(jambe, otete))
    def arobase():
        """absinthe = anarchie : le A perce le rond en haut et en bas, sa barre sort à gauche et devient le rond à droite ; le rond reste ouvert en bas à droite, c'est encore un @"""
        q = .74*e+5; R = 356-q; cx, cy = 372, 330; y = 262; tl, bl, tr, br = .56*a+6, .58*b+8, .66*f+8, .66*p.F*K+8; w = .40*(tl+tr)
        jambe_ = lambda s_, t0, t1, pied: D(' '.join(str(v) for v in ('M', (cx-s_*w)/K, 800/K, 'C', (cx-s_*(w+26))/K, 540/K, (cx-s_*146)/K, 170/K, (cx-s_*pied)/K, -100/K, 'L', (cx-s_*(pied-t1))/K, -100/K, 'C', (cx-s_*(146-.5*(t0+t1)))/K, 170/K, (cx-s_*(w+26-t0))/K, 540/K, (cx-s_*(w-t0))/K, 800/K, 'Z')))
        sl = .5*p.s*K; t = sl/2+.72*q+5; g = jambe_(1, tl, bl, 262); d = jambe_(-1, tr, br, 250); a0 = math.degrees(math.asin((y-t-cy)/R))-9; a1 = -46
        rond = moins(poly(arc(cx, cy, R+q, a0, 270), arc(cx, cy, R-q, 270, a0)), boite(cx+.7*R, -200, 900, y-t)); bas = moins(poly(arc(cx, cy, R+q, 268, 360+a1), arc(cx, cy, R-q, 360+a1, 268)), *[bouge(d, i) for i in range(round(.5*tr), 170, 9)])      # le bas du rond s'arrête dans le pied droit
        x0 = et(g, boite(-100, y-1, 900, y+1)).bounds[2]; x1 = et(d, boite(-100, y-1, 900, y+1)).bounds[0]; coin = poly((cx-w+3, 798), (cx+w-3, 798), (cx+.9*w, cy+R), (cx-.9*w, cy+R))
        barre_ = boite(cx-R-q-44, y-t, cx+R-.4*q, y+t); f_ = poly(arc(x0+sl/2-2, y, sl/2, 270, 90), arc(x1-sl/2+2, y, sl/2, 90, -90)); return moins(U(rond, bas, g, d, barre_, coin), f_)
    def euro(): x = .42*300; y = 350; t = .72*e+.1*h; u = .78*(p.s*K)/2; return U(bouge(L['C'](), 40), boite(-36, y+u, 250, y+u+2*t), boite(-36, y-u-2*t, 250, y-u))
    def dollar():
        g = L['S'](); q = g.bounds; x = (q[0]+q[2])/2; bas = lambda u: et(g, boite(u-1, -40, u+1, 260)).bounds[1]
        return U(g, boite(x-e, H-4, x+e, 796), boite(x-e, -96, x+e, max(bas(x-e), bas(x+e))+10))
    def livre():
        A_, H1 = p.a, p.h; x = 84; w = 430+p.k; return U(bouge(O['gras'](0, 720), x*K), D(f'M {x} 690 L {x} 720 C {x} 900 {x+70} 1000 {x+196} 1000 L {w} 1000 L {w} {1000-H1} L {x+A_+118} {1000-H1} C {x+A_+36} {1000-H1} {x+A_} 850 {x+A_} 690 Z'), O['socle'](x+.4*A_, w+8, x+.5*p.b+.5*A_), bloc(-16, 456, x+A_+150, 456+1.15*H1))
    def yen(): m = (.5*(424+p.k)+10)*K; t = .7*e+.1*h; u = .78*(p.s*K)/2; y = 190; return U(L['Y'](), boite(m-158, y+u, m+158, y+u+2*t), boite(m-158, y-u-2*t, m+158, y-u))
    def cent(): g = bouge(PL['C'](), 0, 126, .64, .64); q = g.bounds; x = (q[0]+q[2])/2+8; return U(g, boite(x-.9*e, q[3]-4, x+.9*e, q[3]+84), boite(x-.9*e, q[1]-64, x+.9*e, q[1]+.5*b))
    def pied_mouche(): q = .9*e; R = 196; return U(et(disque(R, H-R, R), boite(-9, 0, R+1, 900)), boite(R, H-2*R, 300, H), boite(300-2*q, -100, 300, H), boite(430-2*q, -100, 430, H), boite(290, H-1.7*q, 430, H))
    def section():
        """deux crosses prises l'une dans l'autre"""
        q = .94*e; R = 84+.25*a; u = 42; l = 2*R*math.cos(rad(u))/math.cos(rad(90-u)); t = Ruban(0, 0, 70).to(R, 200)
        v = max(0, (800-q-R-(350-.9*R)-2*R*math.sin(rad(u))-l*math.cos(rad(u)))/2); t.av(v).to(R, u); A0 = (t.x, t.y); t.av(l); A1 = (t.x, t.y); t.to(R, -u).av(v); b_ = t.plein(q).bounds; dx, dy = -b_[0], 800-b_[3]; cx = (b_[2]-b_[0])/2; P0, P1 = [(2*cx-x-dx, 700-y-dy) for x, y in (A0, A1)]
        cote = lambda x, y: (P1[0]-P0[0])*(y+dy-P0[1])-(P1[1]-P0[1])*(x+dx-P0[0]); n = len(t.l); pos = (t.x, t.y, t.d); z0 = cote(t.x, t.y); z = 0
        while z < 150:                                  # le bout s'arrête pile dans la diagonale de l'autre crosse
            z += 1; t.l = t.l[:n]; t.x, t.y, t.d = pos; t.to(R, -z)
            if cote(t.x, t.y)*z0 <= 0: break
        g = bouge(t.plein(q), dx, dy); return U(g, demi_tour(g, cx, 350))
    def circ(): return bouge(accent_circ(), 150, 512)

    # ------------------------------------------------------------ le verre et la bouteille : lourds en bas, gras à gauche
    def verre():
        """le verre à absinthe : le calice, la boule où tient la dose, le pied ; dessus, la cuillère et son sucre"""
        P = p; w = 430+.9*P.k; m = .5*w+6; y = 790-.3*P.h; r = 72+.3*P.a; c_ = .26*P.a+18; A_, F1 = .92*P.a, P.f; z = 404; pied = .5*w-20; u = .5*P.h+30
        dehors_ = D(f'M 0 {y} C 10 {y-190} {m-r-40} {z+130} {m-r+6} {z+40} C {m-r-34} {z-6} {m-r-34} {z-96} {m-c_-8} {z-138} C {m-c_+4} {z-190} {m-c_-6} {u+50} {m-pied-20} {u} L {m-pied-20} 0 L {m+pied+20} 0 L {m+pied+20} {u} C {m+c_+2} {u+50} {m+c_-8} {z-190} {m+c_} {z-138} C {m+r+26} {z-96} {m+r+26} {z-6} {m+r-10} {z+40} C {m+r+30} {z+130} {w-10} {y-190} {w} {y} Z')
        n = y-84-.1*P.h; vide = D(f'M {A_} {y+10} C {A_+2} {y-30} {A_+6} {n+20} {A_+12} {n} L {w-F1-8} {n} C {w-F1-3} {n+20} {w-F1} {y-30} {w-F1} {y+10} Z'); v = .84*P.s; n1 = n-1.02*P.h; f_ = fente(A_+30, w-F1-26, n1-v, n1)
        t = .62*(.5*P.h+16)*1.9; q = y+.36*P.s+8; cu = bloc(-84, q, w+150, q+t); q += t+.3*P.s+6; cote = 1016-q; return U(moins(dehors_, vide, f_), cu, bloc(m-.5*cote-4, q, m+.5*cote+4, 1016))
    def bouteille():
        """la bouteille à long cou : le bouchon, la bague, l'étiquette et sa fente"""
        P = p; w = 336+.8*P.k; m = .5*w; c_ = 38+.22*P.a; ht = 1190; A_, F1 = .86*P.a, .9*P.f
        corps_ = D(f'M -14 0 L {w+14} 0 C {w+2} 80 {w} 150 {w} 240 L {w} 400 C {w} 560 {m+c_} 530 {m+c_} 740 L {m+c_} {ht-20} L {m-c_} {ht-20} L {m-c_} 740 C {m-c_} 530 0 560 0 400 L 0 240 C 0 150 -2 80 -14 0 Z')
        y0 = .5*P.b+8; v = .84*P.s; y1 = y0+v+1.02*P.h; return U(moins(corps_, D(f'M {A_} {y1} L {w-F1} {y1} L {w-F1} 392 L {A_} 392 Z'), fente(A_, w-F1, y0, y0+v)), bloc(m-c_-22, ht-160, m+c_+22, ht-160+.6*P.h+12), bloc(m-c_-8, ht-64, m+c_+8, ht))
    def tilde_(): g = bouge(accent_tilde(), 0, 0, 1.35, 1.35); q = g.bounds; return bouge(g, -q[0], 350-(q[1]+q[3])/2)

    # ------------------------------------------------------------ les accents : le milieu en x = 0, le bas en y = 0 (ceux du dessous pendent)
    E = .88*e
    def accent_aigu(x=0, k=1): u, v = (.4*a+8)*k, (.62*a+18)*k; t = 142; return c(f'M {x-34-.5*u} 4 L {x-34+.5*u} 4 L {x+44+.5*v} {t} L {x+44-.5*v} {t} Z')
    def accent_grave(): return bouge(accent_aigu(), sx=-1)
    def accent_circ(): u, v = .44*a+12, .36*a+10; return c(f'M {-112-.2*a} 4 L {-112-.2*a+1.25*v+8} 4 L 0 {128-1.35*u} L {112+.2*a-1.25*v-8} 4 L {112+.2*a} 4 L {.42*u+6} 132 L {-.42*u-6} 132 Z')
    def accent_caron(): return bouge(accent_circ(), 0, 136, 1, -1)
    def accent_tilde(): t, R = 50, 62; g = Ruban(0, 0, t).to(R, -2*t).to(R, 2*t).plein(min(E, 30)); q = g.bounds; return bouge(g, -(q[0]+q[2])/2, 12-q[1])
    def accent_trema(): g = goutte(k=.82); w = .82*l1; return U(bouge(g, -w-20, 8), bouge(g, 20, 8))
    def accent_point(): return bouge(goutte(k=.94), -.47*l1, 6)
    def accent_rond(): q = min(.78*E, 21); return anneau(0, 84, 80-q, q)
    def accent_macron(): return boite(-124, 20, 124, 20+1.9*E)
    def accent_breve(): return Ruban(-82, 138, -90).av(26).to(82, 180).av(26).plein(min(E, 30))
    def accent_double(): x = 46+.36*a; return U(accent_aigu(-x+4, .86), accent_aigu(x+4, .86))
    def sous_ligne(g): return et(g, boite(-500, -500, 500, 6))
    def cedille(): q = min(.9*E, 26); R = max(44, q+14); y = -44-q; return U(boite(-8-q, y-q, -8+q, 46), et(Ruban(-8-q, y, 0).ax(16).to(R, -180).ax(-62).plein(q), boite(-500, -500, 500, 6)))
    def ogonek(): return sous_ligne(Ruban(0, 0, -118).av(128).to(70, 118).av(24).cale(60, -150).plein(min(E, 28)))
    def virgule_b(): return bouge(lame(-60-lh*.8, .8), 0, 0)
    def caron_alt(): return bouge(lame(H-.84*lh, .84), .34*l0, 0)
    ACCENTS = {0x300: accent_grave, 0x301: accent_aigu, 0x302: accent_circ, 0x303: accent_tilde, 0x304: accent_macron, 0x306: accent_breve, 0x307: accent_point, 0x308: accent_trema, 0x30A: accent_rond, 0x30B: accent_double, 0x30C: accent_caron,
               0x326: virgule_b, 0x327: cedille, 0x328: ogonek}
    SIGNES = {'.': goutte, ',': virgule, ':': lambda: points(goutte()), ';': lambda: points(virgule()), '!': exclam, '?': question, '¡': lambda: renverse(exclam()), '¿': lambda: renverse(question()),
              '…': lambda: suite(goutte(), goutte(), goutte(), e=78), '·': lambda: goutte(0, 350-lh/2), '•': lambda: goutte(0, 350-.85*lh, 1.7), '’': apo, '‘': apo_o, '”': lambda: suite(apo(), apo(), e=12), '“': lambda: suite(apo_o(), apo_o(), e=12), '‚': bas_, '„': lambda: suite(bas_(), bas_(), e=12),
              "'": droit, '"': lambda: suite(droit(), droit(), e=40), '‹': chevron, '«': chevrons, '›': lambda: miroir(chevron()), '»': lambda: miroir(chevrons()),
              '-': lambda: barre_h(190, 290), '–': lambda: barre_h(380, 290), '—': lambda: barre_h(700, 290), '_': lambda: boite(0, -150, 480, -150+2*e), '/': barre, '\\': lambda: miroir(barre()), '|': lambda: boite(0, -150, 2*e, 820),
              '(': paren, ')': lambda: miroir(paren()), '[': crochet, ']': lambda: miroir(crochet()), '{': accolade, '}': lambda: miroir(accolade()), '+': plus_, '−': lambda: barre_h(420), '=': egal, '×': fois, '÷': divise, '<': infer, '>': lambda: miroir(infer()),
              '*': asterisque, '#': diese, '%': pourcent, '‰': pourmille, '°': degre, '&': esper, '@': arobase, '€': euro, '$': dollar, '£': livre, '¥': yen, '¢': cent, '¶': pied_mouche, '§': section, '©': copyright_, '®': registered, '™': trademark, '🍷': verre, '🍾': bouteille, 'ª': ord_a, 'º': ord_o,
              '†': dague, '‡': ddague, '№': numero, '^': circ, '~': tilde_, '¹': lambda: petit(1, 308), '²': lambda: petit(2, 308), '³': lambda: petit(3, 308), '¼': lambda: fraction(1, 4), '½': lambda: fraction(1, 2), '¾': lambda: fraction(3, 4)}
    return L, CHIFFRES, SIGNES, ACCENTS, caron_alt, dict(O, lh=lh, l1=l1, e=e)
