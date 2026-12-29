"""Les lettres. Chaque fonction reçoit l'atelier k et o : o = True, la grande lettre dorée ; o = False, la même au calme, tout en fer."""
from atelier import *

FL = 205                                            # la pousse pendue sous une crosse


def pend(k, f, l=FL):
    """la pousse dorée pendue sous une crosse, comme sous les volutes de la grille"""
    b = min(f.p[len(f.p)*2//3:], key=lambda p: p[1]); k.dore(k.pousse(b[0], b[1]-k.T*.18, l, 180))
def pied(k, x, sens, y=H, r=96, a=345):
    """une barre qui descend de y et finit en crosse au pied, vers la gauche (-1) ou la droite (1)"""
    r = k.q(r); return k.fer(k.crosse(Fer(x, y, -90).ay(k.T/2+r).arc(r, sens*90), sens, r, a=a))

def A(k, o, g=1, d=1):
    """g, d : le pied de gauche, le pied de droite ; 0 = tout droit"""
    T, W = k.T, k.W; r = k.q(96)
    def jambe(c): f = Fer(0, H-T/2, 0).arc(W, -90); return k.fer(k.crosse(f.ay(T/2+r).arc(r, 90), 1, r, a=345)) if c else f.ay(0).forge(T)
    if o: k.dore(k.pousse(0, H-T*.75, 230, 180))
    return U(jambe(d), miroir(jambe(g), 0), k.attache(-W, W, 372))
def B(k, o):
    T, W = k.T, k.W; x = -W; y = M+44; r = k.q(104); px = x+2.3*T; c = 63
    def ventre(y0, r, L, s): f = Fer(x, y0, 0).av(L).arc(r, -s*90); q = lambda m: f.copie().ay(m).arc(r, -s*c); m = regle(lambda m: q(m).y-s*math.tan(rad(90-c))*(q(m).x-px), y, y+s*20, y0-s*r); return q(m).ax(px-60)
    if not o: v = lambda y0, y1, r, L: Fer(x, y1, 0).av(L).arc(r, -90).ay(y0+r).arc(r, -90).ax(x).forge(T); return U(k.V(x), v(y, H-T/2, r, 92), v(T/2, y, r+12, 104))
    a = et(ventre(H-T/2, r, 92, 1).forge(T), boite(-999, y, 999, 1200)); b = et(ventre(T/2, r+12, 104, -1).forge(T), boite(-999, -99, 999, y)); g = moins(U(a, b), boite(-999, y-150, px-.75*T, y+150))
    k.dore(k.bague(x+T, y, 3.0, 1)); return U(k.V(x), g)
def haut_C(k, o, r): f = Fer(-r, M, 90).ay(H-k.T/2-r).arc(r, -90); k.crosse(f, -1, r); o and pend(k, f, o); return k.fer(f)
def C(k, o): g = haut_C(k, 0, k.W+6); r = haut_C(k, o and FL, k.W+6); return U(r, reflet(g))
def D(k, o):
    T, W = k.T, k.W; x = -W; r = W+6; g = Fer(x, H-T/2, 0).av(2*W-r+10).arc(r, -90).ay(T/2+r).arc(r, -90).ax(x).forge(T); c = x+.5*T+(2*W+10-T)/2; g = U(k.V(x), g)
    if not o: return g
    k.dore(k.bague(c, H-1.42*T, 1.9, .95), k.bague(c, 1.42*T, 1.9, .95)); return U(g, k.stade(c, M, 2*W+10-3.4*T, H-5.05*T, k.t))
def E(k, o, bas=1):
    T, W, r = k.T, k.W, k.RC; x = -W; y = M+14; h = k.fer(k.crosse(Fer(x, M, 90).ay(H-T/2-r).arc(r, -90), -1, r)); b = reflet(h) if bas else k.V(x, 0, M)
    if o: k.dore(k.bague(x, y, 2.2), k.pousse(x+k.q(108, 1.5), y, 180, -90)); return U(h, k.B(x, x+k.q(113, 1.5), y, .7*T), b)
    return U(h, b, k.bille(Fer(x, y, 0).av(k.q(176, .8))))
def F(k, o): return E(k, o, 0)
def G(k, o):
    T = k.T; r = k.W+6; g = haut_C(k, o and k.q(195, -1.2), r); h = Fer(-r, M, -90).ay(T/2+r).arc(r, 180).ay(M-k.q(100, 2.4)); k.crosse(h, 1, 2.0*T, a=350)
    if o: k.dore(k.bague(r, k.q(262, -1.5), 2.2))
    return U(g, k.fer(h))
def H_(k, o):
    W = k.W; g = U(k.V(-W), k.V(W))
    if o: k.dore(k.perle(0, M)); return U(g, k.attache(-W, W, M+74), k.attache(-W, W, M-74, -1))
    return U(g, k.attache(-W, W, M-30))
def I(k, o):
    T = k.T
    if not o: return k.V(0)
    c = k.fer(k.crosse(Fer(.92*T, H-300, 90).vol(k.q(156, 2), k.q(106, 1.4), -90), -1, k.q(78, 1.2), .5*T, 345), .82*T); c = mir(c); k.dore(k.bague(0, H-300, 3.0, 1.05), k.bague(0, 300, 3.0, 1.05)); return U(k.V(0), c, reflet(c))
def J(k, o): x = k.W-40; o and k.dore(k.bague(x, M, 2.4)); return pied(k, x, -1, r=118, a=375)
def K(k, o):
    T = k.T; x = -k.W; g = k.fer(k.lyre(x+.96*T, M, 1500, 320, 46).pousse(0, M)); g = U(k.V(x), g, reflet(g)); o and k.dore(k.bague(x+.48*T, M, 3.0)); return g
def L(k, o): x = 40-k.W; o and k.dore(k.bague(x, M, 2.4)); return pied(k, x, 1, r=118, a=375)
def M_(k, o):
    T = k.T; w = 1.72*k.W; r = w/2; f = Fer(-w, 0, 90).ay(H-T/2-r).arc(r, -180)
    if o: k.dore(k.bague(0, 430), k.pousse(0, 415, 250, 180)); return mir(f.ay(430).forge(T))
    return mir(k.bille(f.ay(400)))
def N(k, o):
    T, W = k.T, k.W; r = k.q(53, .55)
    def q(a): p = lambda l: Fer(-W, 0, 90).ay(H-T/2-r).arc(r, -a).av(l).arc(r, a); return p(regle(lambda l: p(l).y, T/2+r, 0, 1600))
    a = regle(lambda a: q(a).x, W+4, 130, 179.5); f = q(a).ay(H); o and k.dore(k.bague(2, M, 2.4, a=a-180)); return f.forge(T)
def O(k, o):
    T = k.T; w = 2*k.W+16; g = k.stade(0, M, w, H-T)
    if not o: return g
    k.dore(k.bague(0, H-1.42*T, 1.9, .95), k.bague(0, 1.42*T, 1.9, .95)); return U(g, k.stade(0, M, w-3.7*T, H-5.05*T, k.t))
def P(k, o):
    T, W = k.T, k.W; x = -W; r = k.q(124, .8); f = Fer(x, H-T/2, 0).av(2*W-r).arc(r, -90).ay(M+130).arc(r, -90); k.crosse(f, -1, r, a=365); o and k.dore(k.bague(x+T*.4, M+130-r+.7*T, 2.7)); return U(k.V(x), k.fer(f))
def Q(k, o): return U(O(k, o), k.fer(k.crosse(Fer(0, k.T/2, 0).av(k.q(222, 1.4)), 1, 1.75*k.T, a=380)))
def R(k, o, d=1):
    T, W = k.T, k.W; x = -W; g = P(k, o); r = k.q(92); b = max(0, .65*(T-46)); f = Fer(x+118-b*math.cos(rad(24)), M+130-k.q(124, .8)+2+b*math.sin(rad(24)), -24).av(b).vol(90, 170, -66)
    return U(g, k.fer(k.crosse(f.ay(T/2+r).arc(r, 90), 1, r, a=345)) if d else f.ay(0).forge(T))
def S(k, o):
    T = k.T; r = k.W+6; d = 124; p = lambda l: Fer(0, M, d).av(l).arc(310, 90-d); f = p(regle(lambda l: p(l).x, -r, 0, 900)); f.ay(H-T/2-r).arc(r, -90); k.crosse(f, -1, r); g = k.fer(f)
    if o: pend(k, f, k.q(190, -2)); k.dore(k.bague(0, M, 2.4, a=d-90))
    return U(g, demi_tour(g))
def T_(k, o):
    T = k.T
    if o: y = H-430; f = k.lyre(.94*T, H-96-y, 700, 260, 84, 2.0*T, 330).pousse(0, y); k.dore(k.coquille(0, H-232, 232), k.bague(0, y+14, 3.3)); return U(k.V(0, 0, H-170), mir(k.fer(f, .9*T)))
    r = k.q(92); return U(k.V(0, 0, H-T/2), mir(k.fer(k.crosse(Fer(-1, H-T/2, 0).av(k.q(68, 1.5)), -1, r, a=375))))
def U_(k, o): f = Fer(0, k.T/2, 0).arc(k.W, 90).ay(H).forge(k.T); o and k.dore(k.pousse(0, k.T*.75, 262)); return mir(f)
def V_(k, o):
    T = k.T; x = .30*T; b = 77; p = lambda m: k.crosse(Fer(x, 0, b).av(260).vol(2600, 2600, 90-b).av(m), -1, 1.9*T, a=350); f = p(regle(lambda m: p(m).haut(), H-T/2, 0, 900)); g = U(k.fer(f), trait(x, 0, x-60*math.cos(rad(b)), -60*math.sin(rad(b)), T)); o and k.dore(k.bague(0, 200, 3.2)); return mir(et(g, boite(0, 0, 999, 1200)))
def W_(k, o):
    T = k.T; w = 1.72*k.W; r = w/2; f = Fer(-w, H, -90).ay(T/2+r).arc(r, 180)
    if o: k.dore(k.bague(0, H-430), k.pousse(0, H-415, 250)); return mir(f.ay(H-430).forge(T))
    return mir(k.bille(f.ay(H-400)))
def X(k, o): T = k.T; g = mir(k.fer(k.lyre(.47*T, M, 1500, 320, 40).pousse(0, M))); o and k.dore(k.bague(0, M, 3.2)); return U(g, reflet(g))
def Y(k, o): T = k.T; y = M-40; f = k.lyre(.47*T if o else 0, H-y, 1700, 420, 36).pousse(0, y); o and k.dore(k.bague(0, y, 3.2)); return U(mir(k.fer(f)), k.V(0, 0, y+10))
def Z(k, o):
    T = k.T; a = 68; r = k.q(78, .8); d = lambda l: Fer(0, M, a).av(l).arc(r, 180-a); f = d(regle(lambda l: d(l).haut(), H-T/2, 0, 900)).av(70); k.crosse(f, 1, 2.0*T, a=350); g = k.fer(f); o and k.dore(k.bague(0, M, 2.4, a=a-90)); return U(g, demi_tour(g))
LETTRES = dict(A=A, B=B, C=C, D=D, E=E, F=F, G=G, H=H_, I=I, J=J, K=K, L=L, M=M_, N=N, O=O, P=P, Q=Q, R=R, S=S, T=T_, U=U_, V=V_, W=W_, X=X, Y=Y, Z=Z)
