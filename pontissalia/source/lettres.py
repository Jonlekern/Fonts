"""Les capitales et les chiffres. La règle : lourd en bas, gras à gauche, et tout ce qui dépasse se passe tout en haut ou tout en bas."""
from formes import *


PT = 15                                               # la pointe d'un blanc n'est jamais plus fine que ça


class Poids:
    """a, b : le fût de gauche en haut et en bas ; g : son pied vers l'extérieur ; f, F, d : la même chose pour le fût de droite ;
    h : la barre ; s : la fente de la double barre ; k : ce que la lettre gagne en largeur"""
    def __init__(p, a, b, g, f, F, d, h, s, k): p.a, p.b, p.g, p.f, p.F, p.d, p.h, p.s, p.k = a, b, g, f, F, d, h, s, k


GRAISSES = {                                          # le degré, le poids, le dessin
    '45': (300, Poids(60, 116, 20, 34, 62, 18, 40, 54, -44)),
    '55': (400, Poids(88, 164, 24, 47, 82, 22, 53, 56, -22)),
    '68': (700, Poids(118, 215, 28, 62, 104, 26, 66, 56, 0)),
    '74': (900, Poids(160, 284, 34, 84, 140, 32, 84, 50, 66)),
}


def alphabet(p):
    a, b, g, f, F, d, h, s, k = p.a, p.b, p.g, p.f, p.F, p.d, p.h, p.s, p.k
    e = b-a; yb = .8*b-12; h2 = 1.06*h; G = g+.33*e; r = .74*a                       # yb : le fond des contre-formes ; r : le ventre de droite
    B = .86*b                                                                        # la hauteur des bouts coupés droit (E, S, J…)

    # ------------------------------------------------------------ les pièces
    def gras(x=0, y=1000): return D(f'M {x} {y} L {x+a} {y} L {x+a} 690 C {x+a} 400 {x+a+.29*e} 150 {x+b} 0 L {x-g} 0 C {x-.22*g} 130 {x} 270 {x} 430 Z')
    def dehors(x=0): return f'L {x-g} 0 C {x-.22*g} 130 {x} 270 {x} 430 Z'          # le bord gauche du fût, quand la lettre est d'un seul tenant
    def fin(x): return D(f'M {x-f} 1000 L {x} 1000 L {x} 430 C {x} 250 {x+.23*d} 110 {x+d} 0 L {x-F} 0 C {x-f-.19*(F-f)} 150 {x-f} 330 {x-f} 600 Z')
    def evase(x=0, y=1000, l=None):
        l = l or a; m = b-a+l; return D(f'M {x} {y} L {x+l} {y} L {x+l} 690 C {x+l} 400 {x+l+.29*e} 150 {x+m} 0 L {x-G} 0 C {x-.23*G} 150 {x} 330 {x} 600 Z')
    def barres(x0, x1, l=None): y = 1000-h-s; return moins(bloc(x0, y-h2, x1, 1000), voile(x0+(l or a)+4, x1+20, y, y+s))
    def socle(x0, x1, x=None): q = .78*s; y = 1.62*h; return moins(bloc(x0, 0, x1, y+q+.95*h), voile((x if x is not None else x0+.5*b+a*.5), x1+20, y, y+q, -1))
    def double(x0, x1, y, u, v): return moins(bloc(x0, y-s/2-1.06*h, x1, y+s/2+h), fente(u, v, y-s/2, y+s/2))

    def epaule(x, x1, f=f):
        """l'épaule qui coule du fût x jusqu'au fût fin dont le bord gauche est en x1"""
        L = x1-a-x; y = 954-h; u = x+a
        return D(f'M {x} 1000 L {u} 1000 C {u+.34*L} 985 {u+.53*L} 905 {x1-.19*L} 916 C {x1-.05*L} 922 {x1} 955 {x1} 1000 L {x1+f} 1000 L {x1+f} 540 L {x1} 540 C {x1} 752 {x1-.33*L} {y-20} {x1-.77*L} {y} C {u+.08*L} {y+6} {u} {y-10} {u} {y-50} L {x+.5*a} 690 L {x} 690 Z')
    X = 268+.7*k                                                                     # la petite tête du B et du R
    yn = min(776, 838-1.48*h+18)                                                     # là où la tête se pince
    def tete(): return D(f'M 0 1000 L {X} 1000 C {X+117} 1000 {X+140} 905 {X+77} 838 L {X-6} {yn} L {.6*a} {838-1.48*h-(X-6-.6*a)*.903} L 0 560 Z')
    def oeil(): return D(f'M {a} {1000-h} L {X-28} {1000-h} C {X+30} {1000-h} {X+34} 882 {X-6} 838 L {a} {838-(X-6-a)*.903} Z')
    def jambe(x1, haut=None):
        """la longue jambe du R et du K : mince à la taille, large au sol ; haut : les points qui la cachent dans la tête"""
        w = b+.9*g; i = X+22-.66*a; return D(f'M {X+12} 802 C {X+74} 500 {X+172} 230 {x1} 0 L {x1-w} 0 C {x1-w-34} 200 {i+30} 420 {i} 560 C {i-20} 640 {i-66} 640 {a-8} 560 {haut or f"L {a-8} 680 L {X-40} 800"} Z')
    def cap_ov(x0, x1, y0, y1, bas, haut):
        """un œuf : x0…x1, de y0 à y1 ; bas / haut : la hauteur du plus large et la pointe du dessus"""
        m = (x0+x1)/2; w = x1-x0; q = y0+bas*(y1-y0); return D(f'M {m} {y1} C {m+haut*w} {y1} {x1} {q+.56*(y1-q)} {x1} {q} C {x1} {q-.62*(q-y0)} {m+.3*w} {y0} {m} {y0} C {m-.3*w} {y0} {x0} {q-.62*(q-y0)} {x0} {q} C {x0} {q+.56*(y1-q)} {m-haut*w} {y1} {m} {y1} Z')

    # ------------------------------------------------------------ les capitales
    def A():
        w = 470+.9*k; ap = .93*a; m = 231+.45*k; gl = [(-42, 0), (74, 260), (m-ap/2-18, 650), (m-ap/2, 1000)]; x1 = w+45; dr = [(x1, 0), (x1-110, 260), (m+ap/2+30, 650), (m+ap/2, 1000)]
        yc = 259; yt = yc+s/2+1.3*h; ya = yc-s/2-1.24*h; P = lambda c: ' '.join(f'{x} {y}' for x, y in c); lo, hi = 400., 980.
        for _ in range(40):
            y = (lo+hi)/2
            if sur(dr, y)-sur(gl, y) > .62*a+1.1*f+PT: lo = y
            else: hi = y
        xt = sur(gl, lo)+.62*a; i0, i1 = -42+b+g, x1-F-d-13; mi = (i0+i1)/2; u, v = sur(gl, yt)+.98*a, sur(dr, yt)-.9*f
        return moins(D(f'M {P(gl[:1])} C {P(gl[1:])} L {m+ap/2} 1000 C {P(dr[2:3]+dr[1:2]+dr[:1])} L {i1} 0 C {i1-16} {.7*ya} {mi+38} {ya} {mi} {ya} C {mi-40} {ya} {i0+10} {.7*ya} {i0} 0 Z'), fente(sur(gl, yc)+.94*a, sur(dr, yc)-.86*f, yc-s/2, yc+s/2), D(f'M {xt} {lo} L {xt+PT} {lo} L {v} {yt} L {u} {yt} C {u+(xt-u)*.5} {yt+.34*(lo-yt)} {xt-6} {yt+.66*(lo-yt)} {xt} {lo} Z'))
    def fond(i, m, y, u): return f'C {i} {yb+.36*(y-yb)} {i-.45*(i-m)} {yb} {m} {yb} C {m-.55*(m-a-.5*e)} {yb} {a+.43*e} {yb+.3*(u-yb)} {a+.28*e} {u}'      # le fond d'une panse
    def B():
        x1 = 472+k; i = x1-.84*a; ya = 838-1.48*h-(X-6-a)*.903; m = .5*(a+.3*e+i)+10
        return moins(D(f'M 0 1000 L {X} 1000 C {X+117} 1000 {X+140} 905 {X+77} 838 L {X+14} {783-.2*h} C {X+124} 680 {x1} 470 {x1} 285 C {x1} 95 {x1-100} 0 205 0 {dehors()} Z'), oeil(), D(f'M {a} {ya} L {X-34} {838-1.48*h-25} C {X+56} 606 {i} 450 {i} 312 {fond(i, m, 312, 380)} C {a+.14*e} 500 {a} {ya-90} {a} {ya} Z'))
    def C(): x = 428+k; return D(f'M {x} 1000 L 205 1000 C 58 1000 -24 800 -24 520 C -24 240 130 50 {x} -12 L {x} {B_-12} C {290+.6*k} {B_+22} {a+30} 350 {a} 560 C {a-27} 750 {a-4} {1000-h} {a+112} {1000-h} L {x} {1000-h} Z')
    B_ = .86*b
    def Dd(): x1 = 476+k; i = x1-.8*a; m = .5*(a+.3*e+i)+10; return moins(D(f'M 0 1000 L {a+10} 1000 C 340 985 {x1} 640 {x1} 318 C {x1} 105 {x1-108} 0 205 0 {dehors()} Z'), D(f'M {a} {978-h} C {a+164} {950-h} {i} 610 {i} 340 {fond(i, m, 340, 400)} C {a+.12*e} 550 {a} 650 {a} {978-h} Z'))
    def E(): x = 440+k; return U(D(f'M 8 1000 C -12 880 -14 740 2 600 C 34 320 150 70 {x} -12 L {x} {B_-12} C {x-130} {B_+24} {a+82} 340 {a+34} 540 C {a+10} 650 {a+2} 760 {a+8} 1000 Z'), barres(20, x-45))
    def F_(): return U(gras(), barres(0, 392+k))
    def G_():
        w = 462+k; i = w-f; m = a+.55*(i-a); return D(f'M {w-44} 1000 L 212 1000 C 60 1000 -24 800 -24 470 C -24 120 40 -12 168 -12 C 240 -12 290 30 {i-54} 52 C {i-24} 64 {i-6} 44 {i+6} 0 L {w+d} 0 C {w+.2*d} 110 {w} 250 {w} 470 L {i-118} 470 L {i-118} {470-1.15*h} L {i} {470-1.15*h} L {i} 400 C {i} {yb+.36*(400-yb)} {m+.5*(i-m)} {yb} {m} {yb} C {m-.6*(m-a)} {yb} {a} 290 {a-2} 540 C {a-6} 790 {a+18} {1000-h} {a+118} {1000-h} L {w-44} {1000-h} Z')
    def H(): w = 442+k; return U(gras(), fin(w), double(.5*a, w-.5*f, 788, a+18, w-f-14))
    def I(): return evase()
    def J(): x = 322+.5*k; return D(f'M 20 1000 L {x} 1000 L {x} 480 C {x} 230 170 46 -60 -14 L -60 {B_-14} C 90 {B_+50} {x-a} 330 {x-a} 540 L {x-a} {1000-1.1*h} L 20 {1000-1.9*h} Z')
    def K_():
        x1 = 540+k; t = x1-42; q = max(1.5*f, 90); return U(gras(), D(f'M {t-1.2*f} 1000 L {t} 1000 C {t-70} 860 {X+10} 735 {a-8} 626 L {.5*a} 626 L {.5*a} {626+q-.4*a} L {a} {626+q} C {a+130} {732+q} {t-1.2*f-84} 870 {t-1.2*f} 1000 Z'), jambe(x1+14, f'L {a-8} 660 L {X-60} 740 L {X+6} 790'))
    def L(): return U(gras(), socle(.4*a, 404+k))
    def M():
        w = 706+1.7*k; n = .82*a; m = (w-f+a)/2-.5*n; return U(gras(), epaule(0, m, n), D(f'M {m} 800 L {m+n} 800 L {m+n} 690 C {m+n} 400 {m+n+.2*e} 150 {m+n+.62*e} 0 L {m-.3*e-.5*g} 0 C {m-.06*e} 150 {m} 330 {m} 600 Z'), fin(w), epaule_(m, n, w-f))
    def epaule_(x, l, x1):
        L = x1-l-x; y = 954-h; u = x+l; return D(f'M {x} 1000 L {u} 1000 C {u+.34*L} 985 {u+.53*L} 905 {x1-.19*L} 916 C {x1-.05*L} 922 {x1} 955 {x1} 1000 L {x1+f} 1000 L {x1+f} 540 L {x1} 540 C {x1} 752 {x1-.33*L} {y-20} {x1-.77*L} {y} C {u+.08*L} {y+6} {u} {y-10} {u} {y-50} L {x+.5*l} 690 L {x} 690 Z')
    def N(): w = 452+k; return U(gras(), fin(w), epaule(0, w-f))
    def O(q=None): x1 = 496+k; return moins(cap_ov(-34, x1, -12, 1012, .354, .26), fente(.5*(x1-34)-.24*(x1+34)+6, (q or .5*(x1-34)+.24*(x1+34)+6), .46*b, .46*b+s), cap_ov(-34+1.38*a, x1-.74*a, .46*b+s+.66*b*.55+.25*h, 1012-1.35*h, .30, .24))
    def P_(): x1 = 448+k; i = x1-.94*a; return moins(U(gras(), D(f'M 0 1000 L {X-18} 1000 C {X+130} 1000 {x1} 905 {x1} 790 C {x1} 636 330 530 {.5*a} 486 L 0 486 Z')), D(f'M {a} {1000-h} L {X-44} {1000-h} C {i-38} {1000-h} {i} 880 {i} 790 C {i} 690 {a+150} {512+1.7*h} {a} {486+1.5*h} Z'))
    def Q():
        x = 604+k; u = 340+.8*k+.2*(b-215); return U(O(u-24), D(f'M {u} 60 C {u+70} -10 {u+130} -96 {x} -140 L {x} {-140+.74*b} C {x-66} {-140+.74*b+28} {x-120} {.74*b-60} {x-148} {.74*b+60} L {u+60} {.74*b+60} Z'))
    def R(): return U(moins(U(gras(), tete()), oeil()), jambe(556+k))
    def S():
        x1 = 458+k; i = x1-1.12*a; t = 398+.9*k; y = 1000-h; u = .96*a; return D(f'M {t} 1000 L 112 1000 C 18 1000 -18 934 12 876 C 42 820 {i-206} 786 {i-136} 738 C {i-46} 676 {i} 616 {i} 530 C {i} 392 190 {B_+80} 6 {B_+18} L 6 -14 C 262 30 {x1} 270 {x1} 520 C {x1} 664 {x1-74} 760 {x1-166} {818+.1*(h-66)} C {x1-222} 856 {20+1.16*a} 882 {16+1.18*a} {y-22} C {14+1.18*a} {y-6} {30+1.18*a} {y} {54+1.18*a} {y} L {t} {y} Z')
    def T(): m = 160+.4*k; w = 438+.9*k; return U(evase(m, 960), D(f'M 0 1000 L {w} 1000 L {w} {1000-.94*h} L {m+a+20} {1000-1.1*h} L {m-10} {1000-1.44*h} L 0 {1000-1.76*h} Z'))
    def U_():
        w = 450+k; i = w-f; m = a+.555*(i-a); return D(f'M 0 1000 L {a} 1000 L {a} 560 C {a} 290 {m-.58*(m-a)} {yb} {m} {yb} C {m+.55*(i-m)} {yb} {i} {yb+.36*(420-yb)} {i} 420 L {i} 1000 L {w} 1000 L {w} 430 C {w} 250 {w+.23*d} 110 {w+d} 0 L {i+6} 0 C {i-2} 44 {i-22} 64 {i-52} 52 C {i-98} 30 {.5*w+15} -12 {.5*w-61} -12 C 24 -12 -30 110 -30 320 C -30 560 0 690 0 1000 Z')
    def _v(w):
        """les bords d'un V : dehors, creux"""
        m = .5*(a+w-f)+10; return m, f'{a+2} 1000 C {a+24} 720 {m-52} {yb+264} {m} {yb+98} C {m+46} {yb+264} {w-f-4} 720 {w-f+4} 1000'
    def V(): w = 424+k; m, c_ = _v(w); return D(f'M -6 1000 L {c_} L {w+6} 1000 C {w} 640 {m+.5*b+2} 250 {m+.5*b+2} 0 L {m-.5*b-g} 0 C {m-.5*b-g-12} 260 46 640 -6 1000 Z')
    def W():
        w = 384+.9*k; m, c_ = _v(w); q = w-.72*a; v = lambda: D(f'M {a+2} 1000 {c_[c_.index("C"):]} L {w-f+4} 1010 L {a+2} 1010 Z'); z = q+m; u = .5*(m+z)-10; l = max(.36*a+16, .5*(q-b-g)); t = 150+4*(l-.36*a-16)       # l, t : l'arche du milieu, plus ouverte quand la lettre est fine
        return moins(D(f'M -6 1000 L {q+w+6} 1000 C {q+w} 640 {z+.5*b+2} 250 {z+.5*b+2} 0 L {u+l} 0 C {u+.82*l} {.6*t} {u+.4*l} {t} {u} {t} C {u-.4*l} {t} {u-.82*l} {.6*t} {u-l} 0 L {m-.5*b-g} 0 C {m-.5*b-g-12} 260 46 640 -6 1000 Z'), v(), bouge(v(), q*K))
    def X_():
        w = 498+1.15*k; c = .47*w; l, r_, m, n = c-.6*a, c+.6*a, c-.6*f, c+.6*f
        return U(D(f'M -8 1000 L {a+8} 1000 C {a+40} 840 {r_-56} 720 {r_} 590 C {r_+72} 420 {w-40} 150 {w+30} 0 L {w+30-b} 0 C {w-b-34} 170 {l+72} 360 {l} 530 C {l-56} 660 {.28*l} 820 -8 1000 Z'), D(f'M {w-22-f} 1000 L {w-18} 1000 C {w-62} 840 {n+65} 700 {n} 570 C {n-75} 420 {.8*b+10} 190 {.8*b-38} 0 L -38 0 C 30 190 {m-95} 400 {m} 550 C {m+65} 680 {w-f-74} 840 {w-22-f} 1000 Z'))
    def Y(): w = 424+k; m = .5*w+10; return D(f'M -6 1000 L {a+2} 1000 C {a+16} 820 {m-50} 690 {m+6} {540+.3*(h-66)} C {m+60} 690 {w-f-6} 820 {w-f} 1000 L {w+6} 1000 C {w} 740 {m+.5*a+40} 560 {m+.5*a+28} 420 C {m+.5*a+22} 270 {m+.5*a+42} 130 {m+.5*a+.72*e+34} 0 L {m-.5*a-G-10} 0 C {m-.5*a-20} 140 {m-.5*a-6} 290 {m-.5*a-22} 420 C {m-.5*a-44} 580 32 740 -6 1000 Z')
    def Z(): x = 414+.9*k; t = 1.62*h+.78*s+.95*h; return U(D(f'M 14 1000 L {x} 1000 L {x} {1000-h} C {x-64} 720 {b+60} 440 {b-4} {t-20} L {b-4} 0 L -24 0 L -24 70 C -6 330 {x-.86*a-120} 640 {x-.86*a} {1000-h} L 14 {1000-h} Z'), socle(.6*b, x+14, .62*b+.38*a+8))
    LETTRES = {'A': A, 'B': B, 'C': C, 'D': Dd, 'E': E, 'F': F_, 'G': G_, 'H': H, 'I': I, 'J': J, 'K': K_, 'L': L, 'M': M, 'N': N, 'O': O, 'P': P_, 'Q': Q, 'R': R, 'S': S, 'T': T, 'U': U_, 'V': V, 'W': W, 'X': X_, 'Y': Y, 'Z': Z}

    # ------------------------------------------------------------ les chiffres
    c = 428+k                                                                        # la largeur commune
    def zero(): return moins(cap_ov(-24, c+10, -12, 1012, .40, .28), cap_ov(-24+1.16*a, c+10-.74*a, yb, 1012-1.2*h, .34, .25))
    def un(): return U(evase(0), D(f'M {a} 1000 L 34 1000 C 0 930 -60 886 -150 872 L -150 {872-1.25*h} C -90 {880-1.25*h} -30 {900-1.2*h} 0 {930-1.2*h} L {.5*a} {930-1.2*h} Z'))
    def deux(): t = 1.62*h+.78*s+.95*h; i = c-.98*a; return U(D(f'M 6 {900-.2*h} C 60 980 130 1012 206 1012 C 340 1012 {c} 920 {c} 780 C {c} 600 {b+80} 400 {b-4} {t-20} L {b-4} 0 L -24 0 L -24 70 C -10 330 {i} 560 {i} 770 C {i} 880 260 {1006-h} 190 {1006-h} C 120 {1006-h} 60 {950-h} 6 {900-1.6*h} Z'), socle(.6*b, c+4, .62*b+.38*a+8))
    def _ventre(x0, y, c=c): i = c+8-a; return f'C {c-70} {y} {c+8} 480 {c+8} 310 C {c+8} 100 290 -8 {x0} -14 L {x0} {B_-14} C 200 {B_+6} {i} {B_+30} {i} 320 C {i} 470 220 {y-1.1*h} {.9*a} {y-1.1*h} '
    def trois(c=c): y = 668; i = c+8-a; return D(f'M 16 1000 L {c-22} 1000 L {c-22} {1000-h} L {.5*c+26} {y-2} {_ventre(-10, y-2, c)}L {.9*a} {y-1.1*h+40} L {c-22-1.5*f-30} {1000-h} L 16 {1000-h} Z')
    def quatre(): x = 236+.5*k; y = 292; t = y+s/2+h; return moins(U(D(f'M {x} 1000 L {x+a} 1000 L {x+a} 690 C {x+a} 400 {x+a+.29*e} 150 {x+b} 0 L {x-.6*G} 0 C {x-.14*G} 150 {x} 330 {x} 600 Z'), D(f'M {x} 1000 L {x+20} 1000 L {x+20} {t-20} L -30 {t-20} L -30 {t} C 90 540 180 760 {x} 1000 Z'), double(-30, c+30, y, -30+.75*a, x-.2*a+6)), D(f'M {x} 780 L {x-PT} 780 C {x-PT-26} 660 {.5*x+.7*f} 520 {1.9*f-10} {t} L {x} {t} Z'))
    def cinq(): i = c+8-a; y = 664; return U(D(f'M 46 1000 L {c-8} 1000 L {c-8} {1000-h} L {46+.8*a} {1000-h} L {46+.8*a} {y-10} L 46 {y-60} Z'), D(f'M 46 {y-50} L {46+.6*a} {y-4} C 330 {y+46} {c+8} 520 {c+8} 320 C {c+8} 100 290 -8 -10 -14 L -10 {B_-14} C 200 {B_+6} {i} {B_+30} {i} 330 C {i} 520 190 {y-1.1*h+14} 46 {y-1.6*h} Z'))
    def six(): x1 = c+16; i = x1-.76*a; u = a+26; v = max(236, a+112); return moins(D(f'M {c-26} 1006 C 160 950 -30 640 -30 320 C -30 100 60 -12 212 -12 C 360 -12 {x1} 90 {x1} 276 C {x1} 460 {v+.5*(x1-v)} 576 {v} 576 C {v-.45*(v-u)} 576 {u+.4*(v-u)} 556 {u} 520 C {a+50} 700 260 {896-.5*h} {c-26} {1006-1.5*h} Z'), cap_ov(-30+1.3*a, i, yb, 576-h, .46, .29))
    def sept(): m = c-.94*a; return D(f'M 0 1000 L {c} 1000 L {c} {1000-h} C {c-90} 700 {c-116} 300 {c-120} 0 L {c-120-b-g} 0 C {c-310} 330 {m-60} 690 {m} {1000-h} L {.3*c} {1000-1.2*h} L 0 {1000-1.76*h} Z')
    def huit():
        x1 = c+20; m = 212+.45*k; q = .36*c; return moins(D(f'M {m} 1012 C {m+.6*q} 1012 {m+q+10} 940 {m+q+10} 852 C {m+q+10} 776 {m+q-40} 726 {m+.44*q} 690 C {m+1.2*q} 610 {x1} 450 {x1} 290 C {x1} 100 {x1-94} -12 {m} -12 C 60 -12 -34 100 -34 290 C -34 450 {m-1.3*q} 600 {m-.56*q} 690 C {m-q+34} 726 {m-q-16} 776 {m-q-16} 852 C {m-q-16} 940 {m-.62*q} 1012 {m} 1012 Z'),
                     cap_ov(-34+1.24*a, x1-.76*a, yb, 690-.72*h, .40, .17), cap_ov(m-q-16+.9*a, m+q+10-.62*a, 690+.62*h, 1012-h, .52, .3))
    def neuf(): x1 = c+12; i = x1-.9*a; return moins(D(f'M 210 1012 C 360 1012 {x1} 880 {x1} 650 C {x1} 330 290 56 4 -14 L 4 {.8*b-14} C 180 {.8*b+50} 282 290 {i-14} 446 C {i-60} 412 240 400 200 400 C 56 400 -26 520 -26 700 C -26 890 70 1012 210 1012 Z'), cap_ov(-26+1.1*a, i+.06*a, 400+1.2*h, 1012-h, .46, .29))
    CHIFFRES = [zero, un, deux, trois, quatre, cinq, six, sept, huit, neuf]

    # ------------------------------------------------------------ les lettres en plus
    def montant(x, l=.84): return bloc(x, 0, x+l*a, 1000)
    def AE():
        x = 372+.95*k; y = 259; u = lambda y: sur([(b+g-42, 0), (b+20, 250), (x-70, 640), (x, 890)], y)
        lo, hi = 500., 890.
        for _ in range(30): mi = (lo+hi)/2; lo, hi = (mi, hi) if x-u(mi) > PT else (lo, mi)
        return U(bloc(x-PT-1, lo, x+4, 990), D(f'M -42 0 C 90 300 {x-112} 700 {x-34} 1000 L {x+20} 1000 L {x+20} 890 L {x} 890 C {x-70} 640 {b+20} 250 {b+g-42} 0 Z'), montant(x), barres(x, x+340+.6*k, .84*a), socle(x, x+356+.6*k, x+.84*a+6), moins(bloc(u(y)-.3*a, y-s/2-1.06*h, x+20, y+s/2+h), fente(u(y)+4, x-10, y-s/2, y+s/2)))
    def OE(): x1 = 496+k; m = .5*(x1-34)+.1*a; return U(et(moins(cap_ov(-34, x1, 0, 1000, .354, .26), cap_ov(-34+1.3*a, x1-.5*a, .8*b, 1012-1.35*h, .34, .26)), bloc(-200, -100, m+20, 1100)), montant(m), barres(m, m+340+.6*k, .84*a), socle(m, m+356+.6*k, m+.84*a+6))
    def barre_(x0, y0, x1, y1, e): return trait(x0*K, y0*K, x1*K, y1*K, e*K)
    def Oslash(): x1 = 496+k; return U(moins(cap_ov(-34, x1, -12, 1012, .354, .26), cap_ov(-34+1.3*a, x1-.74*a, .8*b, 1012-1.35*h, .34, .25)), barre_(.5*(x1-34)-236-.3*k, -70, .5*(x1-34)+236+.3*k, 1070, .36*f+6))
    def Eth(): return U(Dd(), bloc(-92, 560, a+118, 560+1.1*h))
    def Hbar(): w = 442+k; return U(H(), bloc(-78, 788+s/2, w+78, 788+s/2+h))
    def Lbar(): return U(L(), barre_(-96, 470, a+176, 662, .5*h+4))
    def Thorn(): x1 = 448+k; i = x1-.94*a; return U(gras(), bouge(moins(D(f'M 0 1000 L {X-18} 1000 C {X+130} 1000 {x1} 905 {x1} 790 C {x1} 636 330 530 {.5*a} 486 L 0 486 Z'), D(f'M {a} {1000-h} L {X-44} {1000-h} C {i-38} {1000-h} {i} 880 {i} 790 C {i} 690 {a+150} {512+1.7*h} {a} {486+1.5*h} Z')), 0, -215*K))
    def Eszett(): x = b+56; return U(gras(), bloc(.5*a, 1000-h, x+40, 1000), bouge(trois(c-50), x*K))
    LETTRES |= {'Æ': AE, 'Œ': OE, 'Ø': Oslash, 'Ð': Eth, 'Đ': Eth, 'Ħ': Hbar, 'Ł': Lbar, 'Þ': Thorn, 'ẞ': Eszett}
    return LETTRES, CHIFFRES, dict(p=p, gras=gras, fin=fin, evase=evase, barres=barres, socle=socle, double=double, oeuf=cap_ov, B_=B_, yb=yb, X=X, e=e, G=G, dehors=dehors)


def entre(p, q, t): return Poids(*[u+(v-u)*t for u, v in zip((p.a, p.b, p.g, p.f, p.F, p.d, p.h, p.s, p.k), (q.a, q.b, q.g, q.f, q.F, q.d, q.h, q.s, q.k))])
