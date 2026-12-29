"""L'alphabet : chaque lettre sort d'une pièce de la grille. Deux dessins de même hauteur : FORGÉ (cornes, sabres, volutes, anneaux) et simple (la même charpente, coupée net)."""
import math
from formes import *

H, SABRE = 700, 40                                  # la hauteur ; ce que les pointes dépassent en haut et en bas
GRAISSES = {'Light': (300, 38), 'Regular': (400, 54), 'Bold': (700, 74)}      # la graisse, l'épaisseur du fer


def alphabet(T, rivets=True):
    """(FORGE, SIMPLE, outils) pour un fer d'épaisseur T ; rivets=False : le même dessin, sans les trous"""
    M = H/2; v = lambda x, s=0: x+s*(T-54)          # une cote du Regular, et comment elle suit l'épaisseur
    u = v(54, .5)                                   # l'échelle des ornements : elle grossit moins vite que le fer
    D = v(100, .45)                                 # ce qui dépasse d'un croisement, depuis l'axe du montant
    HB, BB = v(604, -.35), v(96, .35)               # les barres du haut et du bas
    B2 = v(124, .5)                                 # l'écart entre deux barres jumelles
    RO = M-T/2+4                                    # le grand anneau
    RV = v(11.5, .12)                               # le rivet
    R = []
    def riv(*p): R.extend(p)
    def fini(f):
        def g(): R.clear(); d = bouche(f()); return moins(d, *[disque(x, y, RV) for x, y in R]) if rivets else d
        g.nu = f; return g                          # .nu : la lettre avant qu'on la perce, ses rivets sont notés dans R
    PT = dict(fin='pointe', l1=v(178, 1.7)); BO = dict(fin='boule', l1=v(378, 3)); PA = dict(fin='patin', l1=2.2*u); COURT = .62*u; PC = dict(fin='patin', l1=COURT)      # PC : le pied court, devant une lettre qui a aussi un pied
    tige = lambda x, y0=0, y1=H: boite(x-T/2, y0, x+T/2, y1)
    barre = lambda x0, x1, y, e=T: boite(x0, y-e/2, x1, y+e/2)

    # ------------------------------------------------------------ les pièces
    def pointe(f, y, cote, a=56):
        """finit une barre montante en sabre : elle file droit, puis s'ouvre vers l'extérieur ; y = le bout"""
        bout = lambda z: z.copie().vol(5.2*u, 1.25*u, -a*cote); dy = bout(f).y-f.y; return bout(f.ay(y-dy))
    def sabre(x, cote=-1, y0=-SABRE, y1=H+SABRE): m = lambda y: pointe(Fer(x, M, 90), y, cote).forge(T, **PT); return U(m(y1), reflet(m(H-y0)))
    def demi_sabre(x, y, bout, cote=1):
        """du milieu d'une barre jusqu'à la pointe"""
        s = 1 if bout > y else -1; f = Fer(x, y, 90); h = f.copie().vol(3.4*u, 1.0*u, -54).y-y; k = min(1, .96*abs(bout-y)/h); f.av(abs(bout-y)-h*k).vol(3.4*u*k, 1.0*u*k, -54*cote); g = f.forge(T, fin='pointe', l1=min(2.3*u*k, .94*f.L)); return g if s > 0 else reflet(g, y)
    def sabrion(x, y, h, cote=1): return U(demi_sabre(x, y, y+h, cote), demi_sabre(x, y, y-h, cote))
    def cornes(x, y=H, r=None, a=208):
        """la tige s'ouvre en deux croissants ; y = le sommet"""
        r = r or 1.2*u; y0 = y-r-T*.53; f = Fer(x+T*.2, y0, 90).arc(r, -a); g = f.forge(T, fin='corne', l1=f.L); return U(g, miroir(g, x), tige(x, y0-u, y0+1))
    def ancre(x, y=0): return reflet(cornes(x, H-y, a=186))
    def enroule(f, sens, r=None, fin=None, tour=215): r, fin = r or 1.75*u, fin or .60*u; return f.vol(r, r*.92, sens*120).vol(r*.92, fin, sens*tour)
    def pied(f, lg=None, r=None):
        """la jambe descend jusqu'au sol et se plie à plat vers la droite"""
        lg, r = lg or 2.2*u, r or .26*u+T/2; t = -math.degrees(math.atan2(math.sin(rad(f.d)), math.cos(rad(f.d)))); f.av((f.y-T/2)/math.sin(rad(t))-r*math.tan(rad(t/2))); f.droit = [(p[0], p[1]) for p in f.p]; f.arc(r, t).av(lg); f.sens = 1; return f
    def au_sol(f): f.av(f.y/-math.sin(rad(f.d))+T); f.droit = [(p[0], p[1]) for p in f.p]; return f
    def sur_sol(g): return et(g, boite(-2000, 0, 3000, 1500))
    def sous_ciel(g): return et(g, boite(-2000, -800, 3000, H))
    def a_hauteur(f, y):
        q = f.droit
        for (x0, y0), (x1, y1) in zip(q[::-1], q[-2::-1]):
            if (y0-y)*(y1-y) <= 0 and y0 != y1: return x0+(x1-x0)*(y-y0)/(y1-y0)
    def bras(y, sens, lg=None, r=None):
        """une barre qui traverse le montant et finit en volute"""
        r = r or v(73, .12); lg = lg or v(215, .5); riv((0, y)); return U(barre(-D, 20, y), enroule(Fer(0, y, 0).av(lg), sens, r, v(28, .22), v(212, -1.5)).forge(T, fin='boule', l1=v(324, -.6)))
    def milieu(y, lg=None, h=None): lg = lg or v(136, -.9 if T > 54 else .1); riv((0, y), (lg, y)); return U(barre(-D, lg+T*.3, y), sabrion(lg, y, h or v(100, -.5 if T > 54 else .35)))
    def panse(y0, y1, w, fin=0): r = (y1-y0)/2; riv((0, y0), (0, y1)); return Fer(-D, y1, 0).ax(w).arc(r, -180).ax(-D).forge(T)
    def droite(y, x1): riv((0, y)); return barre(-D, x1, y)

    # ------------------------------------------------------------ forgées
    def I(): return U(tige(0, 2*u, H-2*u), cornes(0), ancre(0))
    def T_(): y = H-T/2; b = enroule(Fer(0, y, 0).av(190), -1).forge(T, **BO); riv((0, y)); return U(b, miroir(b, 0), tige(0, 2*u, y), ancre(0))
    def trois(): return [M+k*B2 for k in (-1, 0, 1)]
    def croise(d, ys): riv(*[(s*d, y) for s in (-1, 1) for y in ys]); return U(*[barre(-d-D, d+D, y) for y in ys])
    def H_(): d = v(172, .2); return U(sabre(-d), sabre(d, 1), croise(d, trois()))
    def E(): return U(sabre(0), bras(HB, -1), bras(BB, 1), milieu(M))
    def F(): return U(sabre(0), bras(HB, -1), milieu(M-6))
    def L_(): return U(sabre(0), bras(BB, 1))
    def D_(): return U(sabre(0), panse(BB, HB, v(105)))
    def B(): return U(sabre(0), panse(M+16, HB, v(112)), panse(BB, M+16, v(128)))
    YP = M-42
    def P(): return U(sabre(0), panse(YP, HB, v(105)))
    def Jambe(c=0): x = v(140); riv((x, YP)); return pied(Fer(x, YP, -76), c and COURT).forge(T, **(PC if c else PA))
    def R_(c=0): return U(sabre(0), panse(YP, HB, v(105)), Jambe(c))
    def anneaux(cx=0, lie=(-1, 1)):
        """les deux anneaux de la grille : le petit posé dans le fond du grand, tenus par quatre pattes rivetées"""
        r2 = RO-v(81, 1.1); y2 = M-RO+r2+T*.86; g = [anneau(cx, M, RO, T), anneau(cx, y2, r2, T)]
        for s in lie:
            for y in (M-v(51, .45), M+v(51, .45)): xo = s*math.sqrt(RO**2-(y-M)**2); xi = s*math.sqrt(r2**2-(y-y2)**2); g.append(barre(cx+min(xo, xi), cx+max(xo, xi), y, T*.85)); riv((cx+xo, y), (cx+xi, y))
        return U(*g)
    def queue(): return Fer(28, 286, -56).av(232).vol(216, 80, 92).forge(T, debut='pointe', l0=v(162, 1), fin='pointe', l1=v(194, 1))
    def O(): return anneaux()
    def Q(): return U(anneaux(), queue())
    def tete(): return Fer(0, M+RO, 0).arc(RO, -22).vol(RO*.8, 1.55*u, -78).vol(1.55*u, .60*u, -205).forge(T, fin='boule', l1=v(432, 3))
    def dos(): return Fer(0, M+RO, 180).arc(RO, 180).forge(T)
    def levre(): return Fer(0, M-RO, 0).arc(RO, 30).vol(RO, RO*.62, 34).forge(T, fin='pointe', l1=v(238, 1))
    def C(): return U(dos(), tete(), levre())
    def G_():
        x = v(232, -.3); f = Fer(0, M-RO, 0).arc(RO, math.degrees(math.asin(x/RO))); yb = f.y; f.av(6); y = 286; riv((x, y), (x, yb)); return U(dos(), tete(), f.forge(T), demi_sabre(x, y, y+v(103, -.6 if T > 54 else .5)), demi_sabre(x, y, -SABRE), barre(v(52, .3), x+D, y))
    def esse(fin, d=151):
        """le S : une moitié, puis son demi-tour"""
        def demi(r):
            f = Fer(0, M, d).vol(9*u, r, -38).arc(r, -(d-20))
            return f.vol(r, 1.3*u, -62).vol(1.3*u, .60*u, -205) if fin == 'boule' else f.vol(r, r*.8, -46)
        g = demi(regle(lambda r: demi(r).haut(), M+RO, 90, 240)).forge(T, **(BO if fin == 'boule' else dict(fin='pointe', l1=v(200, 1)))); return U(g, demi_tour(g))
    def S(): return esse('boule')
    def J(): r = v(140, 0); q = 1.2*u; f = enroule(Fer(0, M, -90).ay(M-RO+r).arc(r, -110), -1, r=v(124, .3)); c = Fer(0, M, 90).ay(M+RO-q).arc(q, 208); return U(f.forge(T, **BO), c.forge(T, fin='corne1', l1=q*rad(208)))
    def U_(): f = pointe(Fer(0, M-RO, 0).arc(168, 90), H+SABRE, 1).forge(T, **PT); return U(f, miroir(f, 0))
    def Y(): f = pointe(Fer(0, 300, 0).arc(160, 90), H+SABRE, 1).forge(T, **PT); riv((0, 300)); return U(f, miroir(f, 0), tige(0, 2*u, 300), ancre(0))
    def coin(a, f):
        """deux jambes qui se rejoignent en bas, le bec coupé net"""
        c, s = math.cos(rad(a)), math.sin(rad(a)); g = et(U(f, trait(0, 0, -200*c, -200*s, T)), boite(0, -200, 900, 1200)); return et(U(g, miroir(g, 0)), boite(-900, -26, 900, 1200))
    def V(): f = pointe(Fer(0, 0, 72).av(330).arc(700, 18), H+SABRE, 1).forge(T, **PT); g = coin(72, f); riv((0, v(60, 1.1))); return g
    def X(): d, a, r = v(174, .1), v(42, .2), v(150, -1); dem = lambda l: Fer(0, M, 90-a).av(l).arc(r, a); f = pointe(dem(regle(lambda l: dem(l).x, d, 0, 900)), H+SABRE, 1).forge(T, **PT); riv((0, M)); return U(f, miroir(f, 0), reflet(f), demi_tour(f))
    def diag(d): a, r = 46, 200; dia = lambda l, y=0: Fer(-d, y, -90).av(65).arc(r, a).av(l).arc(r, -a).av(65); l = regle(lambda l: dia(l).x, d, 0, 900); return dia(l, M-dia(l).y/2)
    def N(): d = v(176, .2); z = v(130, 1); return U(sabre(-d), sabre(d, 1), diag(d).forge(T, debut='pointe', fin='pointe', l0=z, l1=z))
    def Z():
        x = 170; h = enroule(Fer(x+D, H-T/2, 180).ax(-90), 1, 1.5*u, .55*u).forge(T, **BO); l = math.hypot(2*x, H-T); k = 200/l; d = sur_sol(sous_ciel(trait(-x-2*x*k, T/2-(H-T)*k, x+2*x*k, H-T/2+(H-T)*k, T))); riv((x, H-T/2), (-x, T/2)); return U(h, demi_tour(h), d)
    def branche():
        """la branche du K, qui se décolle du montant"""
        f = Fer(0, 0, 90).av(22).vol(5.5*u, 7*u, -44).av(65)
        f.vol(3.4*u, 1.45*u, -122).vol(1.45*u, .55*u, -190); return f.pousse(0, M+RO-f.haut())
    def K(): f = branche().forge(T, debut='pointe', l0=v(130, 1), **BO); riv((0, M)); return U(sabre(0), f, reflet(f))
    def M_(c=0): r = 126; y = M+RO-r; j = Fer(0, y, 90).arc(r, -173); g = pied(j.copie(), COURT).forge(T, **PC) if c else None; f = pied(j).forge(T, **PA); return U(g if c else f, miroir(f, 0), Fer(0, y, -90).ay(96).forge(T, fin='pointe', l1=v(162, 1)))
    def W(): r = 126; y = M-RO+r; f = pointe(Fer(0, y, -90).arc(r, 173), H+SABRE, 1, a=50).forge(T, **PT); return U(f, miroir(f, 0), Fer(0, y, 90).ay(H-96).forge(T, fin='pointe', l1=v(162, 1)))
    def traverses(f, y, g, d=None):
        """deux barres rivetées en travers des jambes"""
        ys = (y, y+v(119, .3)); xs = [a_hauteur(f, y) for y in ys]; riv(*[(s*x, y) for x, y in zip(xs, ys) for s in (-1, 1)]); return U(d or g, miroir(g, 0), *[barre(-x-D, x+D, y) for x, y in zip(xs, ys)])
    def A(c=0):
        """l'anneau posé dans le creux des deux jambes : le cœur de la grille"""
        r = v(140, -.25); yc = M+RO-r; q = r+.9*T; ph = 6; f = Fer(q*math.cos(rad(ph)), yc+q*math.sin(rad(ph)), ph-90).arc(q, -30).vol(q, 6*q, -5).vol(6*q, 81, 8).arc(81, 34); k = dict(debut='pointe', l0=v(151, 1)); d = pied(f.copie(), COURT).forge(T, **k, **PC) if c else None; pied(f)
        return U(anneau(0, yc, r, T), traverses(f, v(172, -1), f.forge(T, **k, **PA), d))
    FORGE = {c: fini(f) for c, f in zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', (A, B, C, D_, E, F, G_, H_, I, J, K, L_, M_, N, O, P, Q, R_, S, T_, U_, V, W, X, Y, Z))}

    # ------------------------------------------------------------ simples
    XE = v(250, .1)
    def a_(c=0): j = Fer(0, M+RO, 0).arc(108, -81); d = pied(j.copie(), COURT).forge(T, **PC) if c else None; f = pied(j); return traverses(f, v(196, -.6), f.forge(T, **PA), d)
    def b_(): return U(tige(0), panse(M+16, HB, v(112)), panse(BB, M+16, v(128)))
    def bec(): return Fer(0, M+RO, 0).arc(RO, -30).vol(RO, RO*.62, -34).forge(T, fin='pointe', l1=v(238, 1))
    def c_(): return U(dos(), bec(), levre())
    def d_(): return U(tige(0), panse(BB, HB, v(105)))
    def e_(): return U(tige(0), droite(HB, XE), droite(M, v(190)), droite(BB, XE))
    def f_(): return U(tige(0), droite(HB, XE), droite(M-6, v(190)))
    def g_(): x = v(232, -.3); f = Fer(0, M-RO, 0).arc(RO, math.degrees(math.asin(x/RO))); yb = f.y; f.av(6); y = 286; riv((x, y), (x, yb)); return U(dos(), bec(), f.forge(T), tige(x, 0, y+T/2), barre(v(52, .3), x+D, y))
    def h_(): d = v(172, .2); return U(tige(-d), tige(d), croise(d, (M-B2/2, M+B2/2)))
    def i_(): return tige(0)
    def j_(): r = v(140); return U(tige(0, M), Fer(0, M, -90).ay(M-RO+r).arc(r, -110).vol(r, r*.8, -40).forge(T, fin='pointe', l1=v(200, 1)))
    def k_():
        f = Fer(0, 0, 90).av(22).vol(5.5*u, 7*u, -44); f.av((H-(M-60)-f.y)/math.sin(rad(f.d))+T).pousse(0, M-60); g = sous_ciel(f.forge(T, debut='pointe', l0=v(130, 1))); riv((0, M)); return U(tige(0), g, reflet(g))
    def l_(): return U(tige(0), droite(BB, XE))
    def m_(): r = 126; y = M+RO-r; f = sur_sol(au_sol(Fer(0, y, 90).arc(r, -173)).forge(T)); return U(f, miroir(f, 0), tige(0, 96, y))
    def n_(): d = v(176, .2); z = v(130, 1); return U(tige(-d), tige(d), diag(d).forge(T, debut='pointe', fin='pointe', l0=z, l1=z))
    def o_(): return anneau(0, M, RO, T)
    def p_(): return U(tige(0), panse(YP, HB, v(105)))
    def q_(): return U(o_(), queue())
    def r_(c=0): return U(tige(0), panse(YP, HB, v(105)), Jambe(c))
    def s_(): return esse('pointe')
    def t_(): y = H-T/2; riv((0, y)); return U(tige(0), barre(-v(230), v(230), y))
    def u_(): f = Fer(0, M-RO, 0).arc(168, 90).ay(H).forge(T); return U(f, miroir(f, 0))
    def v_(): g = coin(72, sous_ciel(Fer(0, 0, 72).av(900).forge(T))); riv((0, v(60, 1.1))); return g
    def w_(): return reflet(m_())
    def x_(): a = 62; q = M/math.tan(rad(a)); k = 1.2; l = lambda s: sur_sol(sous_ciel(trait(-s*q*k, M-M*k, s*q*k, M+M*k, T))); riv((0, M)); return U(l(1), l(-1))
    def y_(): f = Fer(0, 300, 0).arc(160, 90).ay(H).forge(T); riv((0, 300)); return U(f, miroir(f, 0), tige(0, 0, 300))
    def z_():
        x = 170; l = math.hypot(2*x, H-T); k = 200/l; d = sur_sol(sous_ciel(trait(-x-2*x*k, T/2-(H-T)*k, x+2*x*k, H-T/2+(H-T)*k, T))); riv((x, H-T/2), (-x, T/2)); return U(barre(-v(190), x+D, H-T/2), barre(-x-D, v(190), T/2), d)
    SIMPLE = {c: fini(f) for c, f in zip('abcdefghijklmnopqrstuvwxyz', (a_, b_, c_, d_, e_, f_, g_, h_, i_, j_, k_, l_, m_, n_, o_, p_, q_, r_, s_, t_, u_, v_, w_, x_, y_, z_))}
    COURTS = {c: fini(lambda f=f: f(1)) for c, f in zip('RAMra', (R_, A, M_, r_, a_))}
    K_ = {k: x for k, x in locals().items() if k not in ('K_',)}
    return FORGE, SIMPLE, K_
