"""La ponctuation, les signes, les lettres en plus et les accents : le même ruban, la même pente, la même fente, à toutes les graisses."""
import math
from formes import *
from lettres import alphabet, H, O_, P

DESSOUS = (0x326, 0x327, 0x328)
TAN = math.tan(rad(P))


def dessin(T):
    """tout le jeu pour un ruban d'épaisseur T : (LETTRES, CHIFFRES, SIGNES, ACCENTS, caron_alt, outils)"""
    L, CHIFFRES, K = alphabet(T); PETITS = alphabet(min(1.22*T+5, 136))[1]
    h, G, r, HAUT, BAS, GRAND = K['h'], K['G'], K['r'], K['HAUT'], K['BAS'], K['GRAND']
    hampe, tr, ruban, bras, crosse, bout, descend, pli = (K[k] for k in 'hampe tr ruban bras crosse bout descend pli'.split())
    t = T/100; m = t*(1+.25*max(0, 1-t))          # les signes maigrissent un peu moins vite que les lettres
    S = 42*m                                      # la demi-épaisseur des signes
    D = 8+.54*T                                   # le rayon du point
    J = .8*G                                      # la fente des signes
    def haut(g): return et(g, boite(-900, 0, 2000, H))
    def double(g, y=350): """la moitié du haut, et son reflet"""; return U(g, bouge(g, 0, 2*y, 1, -1))
    def suite(*g, e=52):
        """à la file, avec e de blanc entre les encres"""
        o = g[0]
        for x in g[1:]: o = U(o, bouge(x, o.bounds[2]+e-x.bounds[0]))
        return o

    # ------------------------------------------------------------ la ponctuation
    def point(x=0, y=D-4, d=D): return disque(x+d, y, d)
    def griffe(x, y, l=196, e=44*m): """un bout de ruban penché à 60 degrés, son haut en (x, y)"""; return trait(x, y, x-l*math.cos(rad(60)), y-l*math.sin(rad(60)), e)
    def virgule(): return griffe(118, 2*D-16)
    def points(bas): return U(bas, disque((bas.bounds[0]+bas.bounds[2])/2+(0 if bas.bounds[1] > -20 else 8), 392+D, D))
    def exclam(): return U(boite(0, 134+D, 2*h, H), point(h-D))
    def question(): q = max(62, h+14); b = crosse(r+h).ax(214).to(140, P-180).av(10).to(q, 90-P); x = b.x; return U(ruban(b.ay(134+D)), point(x-D))
    def renverse(g): b = g.bounds; return demi_tour(g, (b[0]+b[2])/2, H/2)
    def apo(): return griffe(128, H-22*t, 176, 42*m)
    def apo_o(): return miroir(apo())
    def bas_(): return griffe(128, 2*D-16, 176, 42*m)
    def droit(): return boite(0, 450, 88*m, H)
    def chevron(): v, w, e = 196, 196/math.tan(rad(60)), 2*S/math.sin(rad(60)); return double(poly((0, 350), (w, 350+v), (w+e, 350+v), (e, 350)))
    def chevrons(): return U(chevron(), bouge(chevron(), 2*S/math.sin(rad(60))+80))
    def barre_h(l, y=350, e=S, x=0): return boite(x, y-e, x+l, y+e)
    def oblique(x0, x1, y0, y1, e): k = (x1-x0)/(y1-y0); return et(trait(x0-90*k, y0-90, x1+90*k, y1+90, e), boite(-900, y0, 2000, y1))
    def barre(): return oblique(50, 388, -110, 810, S)
    def paren(): R, a = 640, 48; g = Ruban(0, 0, 270-a).to(R, 2*a).plein(S); b = g.bounds; return bouge(g, -b[0], 350-(b[1]+b[3])/2)
    def crochet(): return U(boite(0, -130, 2*S, 830), boite(0, 830-2*S, 196, 830), boite(0, -130, 196, -130+2*S))
    def accolade(): return double(Ruban(250, 830-S, 180).ax(214).to(78, 90).ay(428).to(78, -90).ax(0).plein(S))
    def plus_(): return U(barre_h(460), boite(230-S, 120, 230+S, 580))
    def egal(): return U(barre_h(460, 350+48+S), barre_h(460, 350-48-S))
    def fois(): k = 230*math.sqrt(.5)+18; return U(trait(230-k, 350-k, 230+k, 350+k, S), trait(230-k, 350+k, 230+k, 350-k, S))
    def divise(): v = S+min(D, 58)+58; return U(barre_h(460), disque(230, 350+v, min(D, 58)), disque(230, 350-v, min(D, 58)))
    def infer(): e = 2.33*S; p = (250-e/2)/460; return poly((0, 350+e/2), (460, 600), (460, 600-e), (460-(250-e)/p, 350), (460, 100+e), (460, 100), (0, 350-e/2))
    def asterisque(): q = lambda a: trait(166-166*math.cos(rad(a)), 534-166*math.sin(rad(a)), 166+166*math.cos(rad(a)), 534+166*math.sin(rad(a)), 36*m); return U(*[q(a) for a in (30, 90, 150)])
    def diese():
        """tissé : un coup dessus, un coup dessous"""
        e, k = 40*m, 76/H; v = lambda x, w=0: poly((x-e-w, 0), (x-e-w+k*H, H), (x+e+w+k*H, H), (x+e+w, 0)); hz = lambda x, y: boite(x, y-e, x+600, y+e); bande = lambda y, w: boite(-300, y-e-w, 1200, y+e+w)
        y0, y1 = 232, 468; a, b = moins(v(130), bande(y0, J)), moins(v(366), bande(y1, J))
        return U(a, b, moins(hz(0, y0), et(v(366, J), bande(y0, 1))), moins(hz(32, y1), et(v(130, J), bande(y1, 1))))
    def petit(n, y=0, k=.58): return bouge(PETITS[n](), 0, y, k, k)
    def rond_(x, y, R=84, ht=328, e=38*m): return Ruban(x+R+38, y+ht-e, 180).to(R+38-e, 90).ay(y+38+R).to(R+38-e, 180).ay(y+ht-38-R).to(R+38-e, 90).plein(e)
    def pourcent(): return U(rond_(0, 372), oblique(192, 488, 0, H, 36*m), rond_(436, 0))
    def pourmille(): return U(pourcent(), rond_(736, 0))
    def degre(): return anneau(128, H-128, 128-37*m, 37*m)
    def fraction(a, b):
        p = petit(a, 294); w = p.bounds[2]; q = petit(b); return U(p, oblique(w-52, w+248, 0, H, 32*m), bouge(q, w+(168 if b == 4 else 196)-q.bounds[0]))
    def cadre(): return anneau(370, 350, 370-31*m, 31*m)
    def copyright_(): R, a = 148, 46; return U(cadre(), Ruban(370+R*math.cos(rad(a)), 350+R*math.sin(rad(a)), a+90).to(R, 360-2*a).plein(34*m))
    def registered():
        e, x, y0, y1 = 34*m, 286, 176, 528; b = Ruban(x, y1-e, 0).ax(396).to(74, -180); y = b.y
        return U(cadre(), boite(x-e, y0, x+e, y1), b.ax(x).plein(e), Ruban(350, y, -P).to(92, P-90).ay(y0).plein(e))
    def trademark():
        e, y0, w = 33*m, 390, 126; m_ = Ruban(0, y0, 90).ay(H-e-52).to(52, -90).ax(2*w-52).to(52, -90).ay(y0).plein(e)
        return suite(U(boite(0, H-2*e, 236, H), boite(118-e, y0, 118+e, H)), U(m_, boite(w-e, y0, w+e, H-e)), e=61)
    def ord_o(): return anneau(136, H-136, 136-36*m, 36*m)
    def ord_a(): return U(ord_o(), boite(272-72*m, H-272, 272, H))
    def numero(): return suite(L['N'](), U(ord_o(), boite(0, 336-36*m, 272, 336+36*m)), e=66)
    def dague(): return U(boite(160-S, -110, 160+S, H), barre_h(320, 498))
    def ddague(): return U(dague(), barre_h(320, 92))
    def esper():
        """un seul ruban : il se croise deux fois, une fois dessus, une fois dessous"""
        x, R, R2 = 208, 112, 152; b = descend(Ruban(x, HAUT+O_, 0).to(R, -140).ici('c'), BAS-O_+R2*(1+math.cos(rad(40))), 40).ici('f').to(R2, 140).ax(x+44).to(150, 60).av(96)
        a = Ruban(x+1, HAUT+O_, 180).av(1).to(R, 132).ici('c').ay(-90); dessous = et(a.fente(h+G, 'c'), boite(x+70, -90, 900, 330))
        return U(moins(ruban(b), dessous), moins(et(ruban(a), boite(-900, 0, 2000, 900)), b.fente(h+G, 'c', 'f')))
    def arobase():
        """un seul ruban : il part de la hampe, fait la boucle, repasse devant la hampe et file en grand cercle"""
        x, y, e = 398, 350, 38*m; R = 398-e; q, a, xs, y1 = 98, 116, 486, 474; b = Ruban(xs, y1, 180).ax(388).to(q, 150).ici('c'); b.ax(x+R-1.5*a).to(a, 120).ici('f').ay(y).to(R, 286)
        return U(b.plein(e), moins(boite(xs-e, 240, xs+e, y1+e), b.fente(e+J, 'c', 'f'), poly((xs-200, 300), (xs-200, -200), (900, -200), (900, 0))))
    def euro():
        c, e, x = L['C'](), 38*m, 404-114*max(0, t-.72); y0, y1 = 350-46-e-J, 350+46+e+J; f = lambda y: boite(-90, y-e-J, 330, y+e+J); return U(moins(c, f(y0), f(y1)), boite(-72, y0-e, x-28, y0+e), boite(-72, y1-e, x, y1+e))
    def dollar(): g = L['S'](); b = g.bounds; x = (b[0]+b[2])/2; return U(g, boite(x-S, HAUT, x+S, 808), boite(x-S, -108, x+S, BAS))
    def livre():
        u = max(0, t-.72); q = max(62, h+12); y1 = BAS+pli(r)+16+q*math.cos(rad(P)); b = Ruban(0, 0, P).av(36).to(r, 180-P).cale(352+70*u, HAUT).ax(146+h+118).to(118, 90).ay(y1).to(q, P-90); b = descend(b, BAS+pli(r)).to(r, 180-P); g = ruban(b.ax(b.x+236).to(r, 90).av(26)); y = 404-40*u
        return U(moins(g, boite(120, y-S-J, 146+2*h+9, y+S+J)), barre_h(310-40*u, y, S, 40))
    def yen():
        y, e = L['Y'](), 37*m; b = et(y, boite(-90, 0, 900, 40)).bounds; x = (b[0]+b[2])/2; y0 = max(158-e-J, 50+e+J); y1 = y0+2*e+2*J; f = lambda v: boite(x-190, v-e-J, x+190, v+e+J)
        return U(moins(y, f(y1), f(y0)), boite(x-190, y1-e, x+190, y1+e), boite(x-190, y0-e, x+190, y0+e))
    def cent(): R, a = 172, 46; return U(Ruban(216+R*math.cos(rad(a)), 350+R*math.sin(rad(a)), a+90).to(R, 360-2*a).plein(44*m), boite(216-S, 350+R, 216+S, 646), boite(216-S, 54, 216+S, 350-R))
    def pied_mouche(): R, e = 220, 40*m; return U(et(disque(R, H-R, R), boite(-9, 0, R+1, 900)), boite(R, H-2*R, 342, H), boite(342-e, -110, 342+e, H), boite(490-e, -110, 490+e, H), boite(300, H-2*e, 490+e, H))
    def section():
        """deux S pris l'un dans l'autre : la panse de l'un s'arrête dans la pente de l'autre"""
        e, R, x = 41*m, 135, 177; b = descend(Ruban(0, 0, P).av(18).to(max(64, e+14), 180-P).cale(x+66, 830-e).ax(x).to(R, 180-P), 204+pli(R)); i = b.l[-1]; b.to(R, P-180).ax(-90)
        p = lambda q: (2*x-q[0], 700-q[1]); (x0, y0), (x1, y1) = p(i[2]), p(i[1]); k = (y1-y0)/(x1-x0); f = lambda u: (u, y0+k*(u-x0))       # la pente de l'autre S
        g = et(b.plein(e), poly(f(-900), (-900, 2000), (2000, 2000), f(2000))); return U(g, demi_tour(g, x, 350))
    def circ(): return bouge(accent_circ(), 158, 512)
    def tilde_(): g = bouge(accent_tilde(), 0, 0, 1.3, 1.3); b = g.bounds; return bouge(g, -b[0], 350-(b[1]+b[3])/2)

    # ------------------------------------------------------------ les lettres en plus
    def AE():
        d, k = 296, (276+50-h)/650; e = bouge(L['E'](), d); g = tr(h+4-65*k, -65, h+4+715*k, 715); y = 170
        return haut(U(et(g, boite(-90, -9, d+46+h, 900)), e, tr(h+4+y*k, y, d+46+h, y)))
    def OE(): x = GRAND+h; d = x-50; return U(bouge(L['E'](), d), ruban(Ruban(d+46+h, HAUT, 180).ax(x).to(GRAND, 180).ax(d+46+h)))
    def Dbar(): X = 96+h; return U(bras(X, 350, X+194, hampe(X), -30), ruban(Ruban(X-h, BAS, 0).ax(X+76).to(GRAND, 180).ax(X-h)))
    def Hbar(): X = 96+h; return U(bras(X, 610-h, X+198, hampe(X), -10), ruban(Ruban(X, 570-3*h-G-.5*max(0, 100-T), 0).ax(X+138+.5*(T-100)).to(156, -90).ay(0)))
    def Lbar(): x, y, q = 146+h, 452+max(0, 1.4*(T-100)), 138; c, s = math.cos(rad(P)), math.sin(rad(P)); l = lambda e: trait(x-q*c, y-q*s, x+q*c, y+q*s, e); return U(moins(L['L'](), l(h+G)), l(h))
    def Obar(): R, a, q = H/2+O_, rad(57), 452; l = lambda e: trait(R-q*math.cos(a), 350-q*math.sin(a), R+q*math.cos(a), 350+q*math.sin(a), e); return U(moins(anneau(R, 350, R-h, h), l(h+G)), l(h))
    def Thorn(): y0, R = 606-h, 134; return U(moins(hampe(h), boite(-9, y0-2*R-h-G, 2*h+9, y0-2*R+h+G)), ruban(Ruban(0, y0, 0).ax(176+h).to(R, -180).ax(0)))
    def Eszett():
        """le haut plié comme un Z, la panse part du pli, tout contre la hampe"""
        b = Ruban(0, HAUT, 0).ax(262+h).to(r, P-180); x = 2*h+G; y = b.y-(b.x-x)*TAN-.3*h; R = (y-BAS)/2; pliure = U(boite(x, y-h+1, 900, HAUT-h+1), boite(h+150, HAUT-h-1, 900, 900))
        return U(ruban(Ruban(h, 0, 90).ay(HAUT-150).to(150, -90).ax(262+h)), et(ruban(b.ax(x-90)), pliure), et(ruban(Ruban(x-90, y, 0).ax(250+h).to(R, -180).ax(x)), boite(x, -9, 900, 900)))
    PLUS = {'Æ': AE, 'Œ': OE, 'Ð': Dbar, 'Đ': Dbar, 'Ħ': Hbar, 'Ł': Lbar, 'Ø': Obar, 'Þ': Thorn, 'ẞ': Eszett}

    # ------------------------------------------------------------ les accents : le milieu en x = 0, le bas en y = 0 (ceux du dessous pendent)
    def accent_aigu(x=0, l=180, e=40*m): return trait(x-l/4, e/2, x+l/4, e/2+l*math.sin(rad(60)), e)
    def accent_grave(): return bouge(accent_aigu(), sx=-1)
    def accent_circ(): e = 38*m; g = et(trait(-122, .85*e, 60, .85*e+182*math.tan(rad(41)), e), boite(-400, -90, .5, 500)); return U(g, bouge(g, sx=-1))
    def accent_caron(): g = accent_circ(); return bouge(g, 0, g.bounds[3], 1, -1)
    def accent_tilde(): a, R = 54, 66; g = Ruban(0, 0, a).to(R, -2*a).to(R, 2*a).plein(min(36*m, 39)); b = g.bounds; return bouge(g, -(b[0]+b[2])/2, 14-b[1])
    def accent_trema(): d = .92*D; return U(disque(-d-29, d+8, d), disque(d+29, d+8, d))
    def accent_point(): return disque(0, D+6, D)
    def accent_rond(): e = min(32*m, 33); return anneau(0, 96, 96-e, e)
    def accent_macron(): return boite(-140, 72-38*m, 140, 72+38*m)
    def accent_breve(): return Ruban(-92, 158, -90).av(30).to(92, 180).av(30).plein(36*m)
    def accent_double(): e = 36*m; x = e/math.sin(rad(60))+34; return U(accent_aigu(-x, 172, e), accent_aigu(x, 172, e))
    def sous_ligne(g): return et(g, boite(-500, -500, 500, 4))
    def cedille(): e = 33*m; q = max(46, e+15); y = -50-e; return sous_ligne(U(boite(-10-e, y-e, -10+e, 40), Ruban(-10-e, y, 0).ax(20).to(q, -180).ax(-66).plein(e)))
    def ogonek(): return sous_ligne(Ruban(0, 0, -118).av(140).to(76, 118).av(26).cale(66, -166).plein(34*m))
    def virgule_b(): return griffe(36, -72, 150, 36*m)
    def caron_alt(): return griffe(0, H-22*t, 176, 40*m)
    ACCENTS = {0x300: accent_grave, 0x301: accent_aigu, 0x302: accent_circ, 0x303: accent_tilde, 0x304: accent_macron, 0x306: accent_breve, 0x307: accent_point, 0x308: accent_trema, 0x30A: accent_rond, 0x30B: accent_double, 0x30C: accent_caron,
               0x326: virgule_b, 0x327: cedille, 0x328: ogonek}

    SIGNES = {'.': point, ',': virgule, ':': lambda: points(point()), ';': lambda: points(virgule()), '!': exclam, '?': question, '¡': lambda: renverse(exclam()), '¿': lambda: renverse(question()),
              '…': lambda: suite(point(), point(), point(), e=112), '·': lambda: point(0, 350), '•': lambda: point(0, 350, 2*D), '’': apo, '‘': apo_o, '”': lambda: suite(apo(), apo(), e=.1), '“': lambda: suite(apo_o(), apo_o(), e=.1), '‚': bas_, '„': lambda: suite(bas_(), bas_(), e=.1),
              "'": droit, '"': lambda: suite(droit(), droit(), e=60), '‹': chevron, '«': chevrons, '›': lambda: miroir(chevron()), '»': lambda: miroir(chevrons()),
              '-': lambda: barre_h(260), '–': lambda: barre_h(480), '—': lambda: barre_h(840), '_': lambda: boite(0, -170, 560, -170+2*S), '/': barre, '\\': lambda: miroir(barre()), '|': lambda: boite(0, -170, 2*S, 850),
              '(': paren, ')': lambda: miroir(paren()), '[': crochet, ']': lambda: miroir(crochet()), '{': accolade, '}': lambda: miroir(accolade()), '+': plus_, '−': lambda: barre_h(460), '=': egal, '×': fois, '÷': divise, '<': infer, '>': lambda: miroir(infer()),
              '*': asterisque, '#': diese, '%': pourcent, '‰': pourmille, '°': degre, '&': esper, '@': arobase, '€': euro, '$': dollar, '£': livre, '¥': yen, '¢': cent, '¶': pied_mouche, '§': section, '©': copyright_, '®': registered, '™': trademark, 'ª': ord_a, 'º': ord_o,
              '†': dague, '‡': ddague, '№': numero, '^': circ, '~': tilde_, '¹': lambda: petit(1, 294), '²': lambda: petit(2, 294), '³': lambda: petit(3, 294), '¼': lambda: fraction(1, 4), '½': lambda: fraction(1, 2), '¾': lambda: fraction(3, 4)}
    return {**L, **PLUS}, CHIFFRES, SIGNES, ACCENTS, caron_alt, K
