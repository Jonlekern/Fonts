"""Les lettres et les chiffres : chacune est un ruban qui passe devant sa hampe.
Les règles : une seule épaisseur, une seule fente, des droites et des arcs, et une pente de 30 degrés pour le ruban."""
import math
from formes import *

H = 700                                    # la hauteur des capitales et des chiffres
P = 30                                     # la pente du ruban
O_ = 10                                    # ce que les ronds dépassent en haut et en bas


def alphabet(T=100, G=None):
    """T : l'épaisseur du ruban, G : la fente. Rend (lettres, chiffres, outils). Tout le reste suit."""
    G = 15+.11*T if G is None else G; h = T/2; r = max(76, h+24)                # r : le rayon du petit demi-tour
    m = T-100; gras = max(m, 0); large = m*(.6 if m > 0 else .3)                  # une graisse plus forte prend un peu plus de largeur
    HAUT, BAS = H-h, h; XS = r+h+max(60, h+10); FIN = XS+144-.5*gras; tan = math.tan(rad(P)); GRAND = H/2-h
    def hampe(x, y0=0, y1=H): return boite(x-h, y0, x+h, y1)
    def tr(x0, y0, x1, y1): return trait(x0, y0, x1, y1, h)
    def ruban(b): return b.plein(h)
    def sous(b, g): return moins(g, b.fente(h+G, 'c', 'f' if 'f' in b.m else None))
    def ras(g): return et(g, boite(-900, 0, 2000, H))                       # coupé net en haut et en bas
    def pli(R, a=P): return R*(1+math.cos(rad(a)))                           # la hauteur que prend un demi-tour moins a
    def descend(b, y, a=P): return b.av((b.y-y)/math.sin(rad(a)))            # file en pente jusqu'à la hauteur y
    def boucle(x=None): return Ruban(XS+h if x is None else x, HAUT, 180).ax(r+h).to(r, 180-P).ici('c')     # le demi-tour en haut à gauche
    def panse(k):
        """la panse qui retombe pile sur le ruban, k plus loin que la hampe"""
        R = (pli(r)+tan*(60+k+r/2)-7)/2; b = boucle(); y = lambda x: b.y-(x-b.x)*tan                          # y : l'axe du ruban
        return et(ruban(Ruban(XS, HAUT, 0).ax(XS+k).to(R, -180).av(40)), poly((-50, y(-50)), (900, y(900)), (900, 900), (-50, 900)))
    def crosse(x, y=HAUT): return Ruban(0, 0, 180-P).av(36).to(r, P-180).cale(x, y)                          # un bout replié, qui arrive en haut vers la droite
    def bout(b, s=-1): return b.to(r, s*(180-P)).av(36)                      # le même repli, à la fin

    def A():
        dx, pg, pd = 158, h+4, 450+h+(.9*gras or large); k = dx/650; g = tr(pg-65*k, -65, pg+k*HAUT, HAUT); d = tr(pd-k*HAUT, HAUT, pd+65*k, -65)
        e = h/math.cos(math.atan(k)); g0 = pg+k*(H-T)-e-36-.3*max(-m, 0); b = Ruban(g0, HAUT, 0).ax(pd-38).to(r, P-180).ici('c').ax(100); droite = poly((pg-65*k, -65), (pg+dx, 650), (pg+dx, 900), (900, 900), (900, -65))
        return ras(U(g, sous(b, d), et(ruban(b), droite), tr(g0, HAUT, 300, HAUT)))
    def B():
        b = boucle().ax(XS+148).ici('f'); b.to((b.y-BAS)/(1+math.cos(rad(P))), P-180).ax(XS-h)
        return U(sous(b, hampe(XS)), ruban(b), panse(75))
    def C():
        R = GRAND+O_/2; y = HAUT-R; t = -44; return ruban(bout(Ruban(350+R*math.cos(rad(t)), y+R*math.sin(rad(t)), t-90).to(R, -270-t).ax(404)))
    def D():
        b = Ruban(XS-h, BAS, 0).ax(XS+76).to(GRAND, 180).ax(r+h).to(r, 180-P).ici('c').ax(FIN); return U(sous(b, hampe(XS)), ruban(b))
    def E():
        X, s = 46+h, max(r-14, h+12); y = 306; b = descend(Ruban(0, HAUT, 0).to(r, P-180), y+pli(s)).ici('c').to(s, 180-P).cale(X+T+s+G-min(G, .325*max(T-20, 0)), y)       # la boucle mord dans la hampe
        _, c, q, a0, _ = b.l[0]; x = c[0]; w = x+r+h; b.ax(w-24)
        return U(sous(b, hampe(X)), ruban(b), tr(X-h, HAUT, x+2, HAUT), ruban(Ruban(X-h, BAS, 0).ax(w+18-h-r).to(r, 90).av(26)))
    def bras(X, y, x1, g, x0=None):
        """un bras tout droit qui passe devant g"""
        return U(moins(g, boite(-900, y-h-G, 2000, y+h+G)), tr(X-h if x0 is None else x0, y, x1, y))
    def F(): X = 46+h; return U(bras(X, 318-.8*gras, 404, hampe(X)), ruban(bout(Ruban(X-h, HAUT, 0).ax(352))))
    def G_():
        R = GRAND+O_/2; b = Ruban(404, HAUT, 180).ax(350).to(R, 90).to(R, 90)
        return U(ruban(b.ax(442).to(r+O_/2, 90).ay(330-r-.4*gras).to(r, 90).ax(318)), ruban(bout(Ruban(396, HAUT, 0).ax(404))))
    def H_(): b = boucle().ax(XS+152+large).to(200, P-90).ay(0); return U(sous(b, hampe(XS)), ruban(b))
    def I(): return hampe(h)
    def J(): x = 330; return U(ruban(Ruban(x, H, -90).ay(BAS-O_+140).to(140, -180).av(34)), ruban(Ruban(x+h, HAUT, 180).ax(x-78-h).to(r, 180-P).av(30)))
    def K():
        b = boucle().ax(XS+114+large).to(176, P-90).ay(0); bras_ = Ruban(XS+238+large+1.2*gras, H, -90).ay(604).to(150, P-90).ax(XS+10); c = b.l[b.m['c']]
        y = lambda x: c[1][1]-(x-c[1][0])*tan; haut = poly((-50, y(-50)), (900, y(900)), (900, 900), (-50, 900))                      # le bras s'arrête dans le ruban
        return U(sous(b, hampe(XS)), ruban(b), et(ruban(bras_), haut))
    def L():
        q = max(62, h+12); y = BAS+pli(r); b = descend(Ruban(146+h, H, -90).ay(y+16+q*math.cos(rad(P))).to(q, P-90), y).to(r, 180-P); return ruban(b.ax(b.x+250).to(r, 90).av(26))
    def M():
        e = 232+large; b = Ruban(XS+2*e, 0, 90).ay(HAUT-170).to(170, 90).ax(r+h).to(r, 180-P).ici('c').ax(FIN-12); return U(sous(b, hampe(XS)), ruban(b), hampe(XS+e, 0, HAUT))
    def N(): b = Ruban(XS+332+large, 0, 90).ay(HAUT-190).to(190, 90).ax(r+h).to(r, 180-P).ici('c').ax(FIN); return U(sous(b, hampe(XS)), ruban(b))
    def rond(): R = H/2+O_; return disque(R, H/2, R), anneau(R, H/2, R-h, h)
    def O():
        c, a = rond(); q = lambda x: 512-tan*(x-O_); l = trait(-100, q(-100), 328, q(328), h)
        return U(moins(a, et(trait(-100, q(-100), 328, q(328), h+G), boite(-50, -50, 350, 760))), et(l, c))
    def P_():
        R, x = 130, XS+100-gras; b = descend(boucle(x), HAUT-pli(R)).to(R, 180+P).ax(x); return U(sous(b, hampe(XS)), ruban(b))
    def Q():
        _, a = rond(); q = lambda x: 146-tan*(x-558); return U(moins(a, et(trait(378, q(378), 716, q(716), h+G), boite(410, -50, 900, 760))), trait(378, q(378), 716, q(716), h))
    def R_():
        b = boucle().ax(XS+152).to(176, P-90).ay(0); return U(sous(b, hampe(XS)), ruban(b), panse(160))
    def S():
        s = (HAUT-BAS)/(1+math.cos(rad(P))+tan*math.sin(rad(P))); a, c = s*.46, s*.54                # le petit rond du haut, la pente, le grand rond du bas
        b = Ruban(0, 0, P).av(36).to(r, 180-P).cale(282+h, HAUT).ax(140+h).to(a, 180-P); return ruban(bout(descend(b, BAS+pli(c)).to(c, P-180).ax(r+h)))
    def T_():
        x = 270+large/2; b = ruban(bout(Ruban(x, HAUT, 0).ax(x+164))); return U(b, bouge(b, 2*x, sx=-1), hampe(x))
    def plonge(c, g): return U(moins(g, et(c.fente(h+G, 'c'), boite(-50, 200, XS+h+1, HAUT-h))), ruban(c))
    def U_():
        R = 184+large/2; return plonge(boucle().ax(FIN), ruban(Ruban(XS+2*R, H, -90).ay(BAS-O_+R).to(R, -180).ay(H)))
    def V():
        dx, x0 = 214+large/2, r+h+56; k = dx/H; e = h/math.cos(math.atan(k)); g = tr(x0-65*k, H+65, x0+dx+65*k, -65); d = tr(x0+2*dx+65*k, H+65, x0+dx-65*k, -65)
        c = Ruban(x0+30, HAUT, 180).ax(r+h).to(r, 180-P).ici('c').ax(700); X = x0+dx
        a_droite = poly((X, -200), (X, 0), (x0-200*k, H+200), (900, 900), (900, -200)); a_gauche = poly((X, -200), (X, 0), (X+dx+200*k, H+200), (-200, 900), (-200, -200))
        return ras(U(sous(c, et(g, a_gauche)), et(d, a_droite), moins(et(ruban(c), poly((-300, 900), (x0+e-200*k, 900), (X+e, 0), (-300, 0))), trait(x0+2*dx+65*k, H+65, x0+dx-65*k, -65, h+G))))
    def W():
        R = 128+large/2; b = Ruban(XS+4*R, H, -90).ay(BAS-O_+R).to(R, -180).ay(560); e = Ruban(XS+2*R, 560, -90).ay(BAS-O_+R).to(R, -180).ay(H); return plonge(boucle().ax(FIN), U(ruban(b), ruban(e)))
    def X(): x = 500+large; return ras(U(moins(tr(x, 765, 20, -65), trait(20, 765, x, -65, h+G)), tr(20, 765, x, -65)))
    def Y():
        d = Ruban(500, 765, -122).ay(330).to(120, 32).ay(-65); x = d.x; return ras(U(ruban(d), et(moins(tr(2*x-500, 765, x+8, 275), d.fente(h+G)), boite(-300, 0, x, 800))))
    def Z(): return ruban(descend(Ruban(20, HAUT, 0).ax(360).to(r, -135), BAS+pli(r, 45), 45).to(r, 135).ax(486))

    # ------------------------------------------------------------ les chiffres
    def n0(): R = 186+large/2; x = R+h; return ruban(Ruban(x, HAUT+O_, 180).to(R, 90).ay(BAS-O_+R).to(R, 180).ay(HAUT+O_-R).to(R, 90))
    def n1(): x = 164+h; k = lambda u: H-h/math.cos(rad(P))-tan*(x-h-u); return U(hampe(x), et(tr(x+60, k(x+60), 20, k(20)), boite(-100, 0, x, H)))
    def n2(): a = 42; return ruban(descend(crosse(r+h).ax(240).to(142, a-180), BAS+pli(r, a), a).to(r, 180-a).ax(456))
    def n3():
        """le haut plié comme un Z, la panse part du pli"""
        b = Ruban(20, HAUT, 0).ax(330).to(r, P-180); R = min(174, (b.y-.3*h-(b.x-250)*tan-BAS)/2); y = BAS+2*R; x = b.x-(b.y-y-.3*h)/tan
        return U(et(ruban(b.ax(x-90)), U(boite(x, y-h+1, 900, 900), boite(-50, HAUT-h-1, 900, 900))), ruban(Ruban(x, y, 0).ax(max(264, x)).to(R, -180).ax(r+h).to(r, P-180).av(36)))
    def n4():
        x, a, y = 298+h, 56, 128+h; t = rad(a); b = descend(Ruban(x-h+h/math.sin(t)+1+60*math.cos(t), H+60*math.sin(t), a-180), y+pli(r, a), a).to(r, 180-a).ax(x+136)
        return U(moins(hampe(x), boite(x-h-9, y-h-G, x+h+9, y+h+G)), et(ruban(b), U(boite(-200, 0, x+h, H), boite(-200, 0, 900, y+h+1))))
    def n5():
        X_, R = 32+h, 178; y = BAS+2*R; b = Ruban(X_-h, y, 0).ax(246).to(R, -180).ax(r+h).to(r, P-180).av(36)
        return U(hampe(X_, y+h+G), tr(X_-h, HAUT, 404, HAUT), ruban(b))
    def n6():
        """un seul ruban : la panse remonte et plonge derrière le côté gauche"""
        R = 168-.8*gras; return ruban(Ruban(0, 0, P).av(36).to(r, 180-P).cale(322, HAUT).ax(h+R).to(R, 90).ay(BAS-O_+R).to(R, 180).to(R, 90).ax(2*h+G))
    def n7(): return ras(ruban(crosse(r+h).ax(356).to(r, -116).ay(-90)))
    def n8():
        """un seul ruban en huit : il se croise au milieu"""
        s = (HAUT-BAS+2*O_)/(1+math.cos(rad(P))+tan*math.sin(rad(P))); a, c = s*.467, s*.533; x = c+h; v = 40
        b = Ruban(0, 0, 180).to(a, 180-P-v).ici('c').to(a, v).av(tan*s).to(c, -v).ici('f').to(c, P-180+v).cale(x, BAS-O_); g = ruban(b)
        return U(g, moins(bouge(g, 2*x, sx=-1), b.fente(h+G, 'c', 'f')))
    def n9(): g = n6(); b = g.bounds; return demi_tour(g, (b[0]+b[2])/2, H/2)
    lettres = dict(A=A, B=B, C=C, D=D, E=E, F=F, G=G_, H=H_, I=I, J=J, K=K, L=L, M=M, N=N, O=O, P=P_, Q=Q, R=R_, S=S, T=T_, U=U_, V=V, W=W, X=X, Y=Y, Z=Z)
    outils = dict(h=h, G=G, r=r, HAUT=HAUT, BAS=BAS, hampe=hampe, tr=tr, ruban=ruban, bras=bras, crosse=crosse, bout=bout, boucle=boucle, descend=descend, pli=pli, ras=ras, GRAND=GRAND, rond=rond, sous=sous)
    return lettres, [n0, n1, n2, n3, n4, n5, n6, n7, n8, n9], outils


GRAISSES = {'Thin': (100, 20), 'Light': (300, 46), 'Regular': (400, 72), 'Bold': (700, 100), 'Black': (900, 128)}      # nom : (poids, épaisseur du ruban)
