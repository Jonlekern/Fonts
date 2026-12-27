"""La ponctuation, les signes, les lettres en plus et les accents. Gras = fendu ; maigre = une lame évasée."""
import math
from formes import *
import capitales as C, chiffres as N
from chiffres import coupe


def point(x=0, y=74, r=92): return moins(ov(x, y-r, x+2*r, y+r), boite(x+r-F/2, y-r-9, x+r+F/2, y+r+9))
def virgule(): return U(moins(ov(0, -18, 184, 166), boite(78, -40, 106, 200)), poly((106, 40), (184, 74), ch((184, 74), ((184, -30), (130, -110), (52, -152))), (28, -116), ch((28, -116), ((74, -86), (100, -46), (106, 0)))))
def exclam(): return U(poly((0, 700), (134, 700), (134, 236), (84, 236), ar((84, 236), (0, 700), 14)), poly((162, 700), (296, 700), ar((296, 700), (212, 236), -14), (162, 236)), point(56))
def question():
    g = poly(ch((0, 656), ((66, 698), (144, 717), (220, 717)), ((390, 717), (504, 650), (504, 530)), ((504, 410), (356, 380), (356, 236))), (140, 236), ch((140, 236), ((140, 400), (268, 450), (268, 548)), ((268, 596), (236, 624), (178, 624)), ((118, 624), (58, 586), (0, 516))))
    return U(coupe(g, ch((250, 752), ((334, 716), (388, 640), (388, 540)), ((388, 420), (248, 390), (248, 216)))), point(156))
def tiret(): return U(poly((0, 246), ch((0, 246), ((60, 262), (90, 268), (130, 268)), ((170, 268), (200, 262), (260, 246))), (260, 376), ch((260, 376), ((200, 360), (170, 354), (130, 354)), ((90, 354), (60, 360), (0, 376)))))

def lame(x0, y0, x1, y1, bout_=100, taille=64):
    """une lame maigre, évasée aux deux bouts, dans n'importe quel sens"""
    l = math.hypot(x1-x0, y1-y0); ux, uy = (x1-x0)/l, (y1-y0)/l; a, w = bout_/2, (bout_-taille)/2
    q = lambda u, v: (x0+ux*u-uy*v, y0+uy*u+ux*v); m = lambda s: Suite([q(*s[0])]+[tuple(q(*p) for p in c) for c in s[1:]])
    haut = ch((0, a), ((l*.18, a-w*.74), (l*.25, a-w), (l*.5, a-w)), ((l*.75, a-w), (l*.82, a-w*.74), (l, a))); return poly(m(haut), m(Suite([(p[0], -p[1]) for p in [haut[-1][2]]]+[tuple((p[0], -p[1]) for p in c) for c in inv(haut)[1:]])))
def penche(x0, x1, y0, y1, b=100, t=70):
    """une lame oblique aux bouts coupés à plat"""
    return poly(ar((x0-b/2, y0), (x1-b/2, y1), (b-t)/2), ar((x1+b/2, y1), (x0+b/2, y0), -(b-t)/2))
def deux_points(): return U(point(), point(0, 392))
def point_virgule(): return U(virgule(), point(0, 392))
def points(): return U(point(), point(262), point(524))
def median(): return point(0, 350)
def puce(): return point(0, 350, 142)
def tiret_(l, y=350, e=130, t=86): return lame(0, y, l, y, e, t)
def renverse(g):
    a, b, c, d = g.bounds; return tourne(g, (a+c)/2, 350)
def apo(x=0): return bouge(virgule(), x, 700-.88*166, .88, .88)
def apo_o(x=0): a = apo(); b = a.bounds; return bouge(tourne(a, (b[0]+b[2])/2, (b[1]+b[3])/2), x)
def droit(x=0): return poly((x, 700), ar((x, 700), (x+26, 440), 6), (x+92, 440), ar((x+92, 440), (x+118, 700), -6))
def chevron(x=0): return poly((x, 350), ar((x, 350), (x+150, 590), -4), (x+262, 590), ar((x+262, 590), (x+116, 350), -4), ar((x+116, 350), (x+262, 110), -4), (x+150, 110), ar((x+150, 110), (x, 350), -4))
def miroir(g): b = g.bounds; return bouge(g, b[0]+b[2], sx=-1)
def paren(): return moins(ov(0, -150, 620, 850), ov(118, -210, 800, 910))
def crochet(): return U(poly((0, 830), ar((0, 830), (0, -130), 18), (118, -130), ar((118, -130), (118, 830), -14)), poly(bout((90, 768), (250, 744)), (250, 830), (90, 830)), poly((90, -130), (250, -130), (250, -44), inv(bout((90, -68), (250, -44)))))
def accolade():
    g = ch((292, 850), ((150, 838), (88, 770), (88, 650)), ((88, 520), (110, 396), (0, 350))); d = ch((206, 350), ((206, 440), (196, 520), (196, 622)), ((196, 700), (226, 744), (292, 764)))
    h = poly(g, d); return U(h, bouge(h, 0, 700, 1, -1))
def plus_(): return U(lame(0, 350, 480, 350, 112, 80), lame(240, 110, 240, 590, 112, 80))
def moins_(): return lame(0, 350, 480, 350, 112, 80)
def egal(): return U(lame(0, 450, 480, 450, 104, 74), lame(0, 250, 480, 250, 104, 74))
def fois(): a = 170; return U(lame(240-a, 350-a, 240+a, 350+a, 112, 80), lame(240-a, 350+a, 240+a, 350-a, 112, 80))
def divise(): return U(moins_(), point(240-74, 550, 74), point(240-74, 150, 74))
def infer(): return poly((0, 350), ar((0, 350), (480, 610), 0), (480, 488), (214, 350), (480, 212), (480, 90))
def asterisque(): return U(*[lame(170-150*math.cos(math.radians(a)), 550-150*math.sin(math.radians(a)), 170+150*math.cos(math.radians(a)), 550+150*math.sin(math.radians(a)), 92, 40) for a in (30, 90, 150)])
def diese(): return U(penche(150, 250, 0, 700, 100, 72), penche(390, 490, 0, 700, 100, 72), lame(0, 235, 610, 235, 92, 70), lame(30, 465, 640, 465, 92, 70))
def petit(n, x=0, y=0, k=.6): return bouge(N.CHIFFRES[n](), x, y, k, k)
def barre_f(x): return penche(x, x+300, 0, 700, 84, 58)
def pourcent(): return U(petit(0, 0, 334, .52), barre_f(300), petit(0, 474, 0, .52))
def pourmille(): return U(pourcent(), petit(0, 474+366, 0, .52))
def degre(): return moins(ov(0, 440, 270, 712), ov(82, 510, 188, 642), boite(121, 400, 149, 760))
def fraction(a, b, la=0): p = petit(a); w = p.bounds; q = petit(b); v = q.bounds; x = w[2]-w[0]; return U(bouge(p, -w[0], 280), bouge(barre_f(0), x+40), bouge(q, x+300-v[0]+(20 if b == 4 else 0)))
def esper():
    g = bouge(N.n3(), 634, sx=-1); return U(g, poly((430, 326), (818, 326), (818, 408), (430, 408)), poly((664, 560), ar((664, 560), (664, 150), 14), (792, 150), ar((792, 150), (792, 560), -14)))
def arobase():
    a = moins(ov(0, -120, 1000, 820), ov(76, -46, 924, 746), poly((560, 330), (1100, 330), (1100, -200), (560, -200)))
    o = moins(ov(246, 118, 584, 582), ov(346, 186, 484, 514)); l = et(moins(ov(164, 122, 660, 578), ov(218, 90, 612, 610)), boite(0, 0, 415, 700))
    j = poly((716, 582), (620, 582), ch((620, 582), ((632, 480), (636, 380), (636, 262)), ((636, 160), (684, 108), (768, 108)), ((908, 108), (1000, 210), (1000, 350))), (924, 350), ch((924, 350), ((924, 246), (872, 186), (800, 186)), ((754, 186), (730, 214), (730, 268)), ((730, 380), (722, 480), (716, 582))))
    return U(a, moins(o, boite(598, 0, 900, 700)), l, j)
def euro(): return U(C.C(), lame(-64, 418, 452, 418, 84, 62), lame(-64, 282, 430, 282, 84, 62))
def dollar(): return U(C.S(), poly((236, 690), (228, 812), (362, 812), (354, 690)), poly((236, 10), (228, -112), (362, -112), (354, 10)))
def livre():
    g = poly(ch((534, 660), ((476, 700), (414, 717), (352, 717)), ((190, 717), (104, 640), (104, 500)), ((104, 330), (150, 240), (30, 86))), (30, 0), (566, 0), (566, 128), inv(bout((330, 82), (566, 128))), ch((330, 82), ((350, 200), (326, 340), (326, 548)), ((326, 600), (346, 626), (384, 626)), ((434, 626), (490, 588), (534, 524))))
    return U(coupe(g, ch((330, 760), ((252, 720), (213, 640), (213, 520)), ((213, 330), (240, 170), (190, -20)))), lame(20, 330, 480, 330, 88, 66))
def yen(): return U(C.Y(), lame(96, 246, 632, 246, 82, 60), lame(96, 112, 632, 112, 82, 60))
def cent(): return U(bouge(C.C(), 0, 105, .7, .7), poly((222, 590), (214, 700), (322, 700), (314, 590)), poly((222, 110), (214, 0), (322, 0), (314, 110)))
def pied_mouche(): return U(et(ov(0, 250, 520, 716), boite(0, 0, 260, 800)), boite(259, 250, 260, 700), poly((288, 700), (288, -120), (408, -120), ar((408, -120), (408, 700), -12)), poly((436, 700), (436, -120), ar((562, -120), (562, 700), -16)))
def section():
    o = moins(ov(0, 122, 440, 578), ov(118, 206, 322, 494)); c = poly(ch((408, 668), ((362, 700), (306, 717), (250, 717)), ((130, 717), (44, 652), (44, 556)), ((44, 500), (76, 452), (124, 416))), (214, 470), ch((214, 470), ((180, 496), (164, 524), (164, 556)), ((164, 604), (204, 630), (256, 630)), ((306, 630), (360, 602), (408, 554))))
    c = bouge(c, 0, 78); return U(o, c, tourne(c, 220, 350))
def rond(): return moins(ov(0, -20, 740, 720), ov(66, 46, 674, 654))
def c_maigre(): return C.C(False)
def r_maigre(): return moins(U(poly((165, 700), (165, 0), (290, 0), (290, 700)), C.panse(322, 700, 330, 520, 648, 408, 88, 86)[0], poly((330, 340), (470, 0), (612, 0), (446, 360))), C.panse(322, 700, 330, 520, 648, 408, 88, 86)[1])
def m_plein(): return U(C.M(), poly((133, 700), (167, 700), (457, 0), (423, 0)), boite(784, 0, 814, 700))
def a_plein(): return U(C.A(), poly((318, 700), (353, 700), (658, 0), (623, 0)))
def t_plein(): return U(C.T(), boite(295, 0, 325, 700))
def copyright_(): return U(rond(), bouge(c_maigre(), 141, 134, .62, .62))
def registered(): return U(rond(), bouge(r_maigre(), 137, 140, .6, .6))
def trademark(): return U(bouge(t_plein(), 0, 400, .43, .43), bouge(m_plein(), 306, 400, .43, .43))
def ord_o(): return moins(ov(0, 300, 280, 716), ov(76, 356, 204, 660))
def ord_a(): return bouge(a_plein(), 0, 300, .58, .58)
def dague(): return U(poly((104, 700), ar((104, 700), (128, 470), 8), ar((128, 470), (146, -120), -6), (186, -120), ar((186, -120), (204, 470), 6), ar((204, 470), (228, 700), -8)), lame(0, 500, 332, 500, 112, 74))
def ddague(): return U(poly((104, 700), ar((104, 700), (104, -120), 24), (228, -120), ar((228, -120), (228, 700), -24)), lame(0, 500, 332, 500, 112, 74), lame(0, 90, 332, 90, 112, 74))
def numero(): return U(C.N(), bouge(ord_o(), 760), lame(766, 210, 1034, 210, 84, 62))
def circ(): return bouge(accent_circ(), 200, 520, 1.3, 1.3)
def tilde_(): return bouge(accent_tilde(), 220, 270, 1.45, 1.35)
SIGNES = {'.': point, ',': virgule, ':': deux_points, ';': point_virgule, '!': exclam, '?': question, '¡': lambda: renverse(exclam()), '¿': lambda: renverse(question()), '…': points, '·': median, '•': puce,
          '’': apo, '‘': apo_o, '”': lambda: U(apo(), apo(206)), '“': lambda: U(apo_o(), apo_o(206)), '‚': lambda: bouge(virgule(), 0, 0, .88, .88), '„': lambda: U(bouge(virgule(), 0, 0, .88, .88), bouge(virgule(), 206, 0, .88, .88)), "'": droit, '"': lambda: U(droit(), droit(160)),
          '‹': chevron, '«': lambda: U(chevron(), chevron(196)), '›': lambda: miroir(chevron()), '»': lambda: miroir(U(chevron(), chevron(196))), '-': lambda: tiret_(270), '–': lambda: tiret_(480), '—': lambda: tiret_(840), '_': lambda: boite(0, -170, 560, -94),
          '/': lambda: penche(60, 420, -110, 800, 118, 84), '\\': lambda: miroir(penche(60, 420, -110, 800, 118, 84)), '|': lambda: penche(55, 55, -170, 850, 110, 78), '(': paren, ')': lambda: miroir(paren()), '[': crochet, ']': lambda: miroir(crochet()), '{': accolade, '}': lambda: miroir(accolade()),
          '+': plus_, '−': moins_, '=': egal, '×': fois, '÷': divise, '<': infer, '>': lambda: miroir(infer()), '*': asterisque, '#': diese, '%': pourcent, '‰': pourmille, '°': degre, '&': esper, '@': arobase, '€': euro, '$': dollar, '£': livre, '¥': yen, '¢': cent, '¶': pied_mouche, '§': section,
          '©': copyright_, '®': registered, '™': trademark, 'ª': ord_a, 'º': ord_o, '†': dague, '‡': ddague, '№': numero, '^': circ, '~': tilde_, '¹': lambda: petit(1, 0, 280), '²': lambda: petit(2, 0, 280), '³': lambda: petit(3, 0, 280), '¼': lambda: fraction(1, 4), '½': lambda: fraction(1, 2), '¾': lambda: fraction(3, 4)}


# ---------------------------------------------------------------- les lettres en plus
def AE():
    d = 392; j = moins(poly((0, 0), ar((0, 0), (352, 700), 16), (d+60, 700), (d+60, 164), (190, 164), ar((190, 164), (143, 0), -7)), poly((d+28, 562), (d+28, 245), (228, 245), ar((228, 245), (d+28, 562), 0)))
    return U(moins(j, boite(d+137, -9, 2000, 900)), bouge(C.E(), d))
def OE():
    o = U(moins(ov(*C.OV), ov(258, 54, 508, 612)), et(C.lune(), boite(-20, -60, 381, 760))); e = moins(C.E(), boite(-90, -9, 151, 900)); return U(et(o, boite(-20, -60, 596, 760)), bouge(e, 624-165))
def Dbar(): return U(C.D(), lame(-76, 350, 372, 350, 96, 72))
def Hbar(): return U(C.H_(), lame(-70, 556, 782, 556, 84, 64))
def Lbar(): return U(C.L(), lame(-66, 236, 420, 452, 108, 74))
def Obar():
    b = lambda k: poly(ar((108-k, -72), (556-k, 772), 12), ar((672+k, 772), (224+k, -72), -12)); return U(moins(C.O(), b(34)), b(0))
def Thorn():
    n, o, g, e = C.panse(150, 552, 330, 524, 654, 410, 88, 88); return U(C.lame0(), moins(U(n, poly((165, 700), (165, 0), (294, 0), ar((294, 0), (300, 700), -10))), o), moins(e, g, boite(-9, -9, 330, 720)))
def Eszett():
    o = ch((430, 424), ((560, 412), (632, 330), (632, 212)), ((632, 70), (536, -17), (404, -17)))
    n = poly((165, 0), ch((165, 0), ((165, 170), (165, 340), (165, 470)), ((165, 640), (246, 717), (392, 717)), ((468, 717), (530, 706), (592, 684))), (592, 640), (430, 424), o, ch((404, -17), ((376, -17), (352, -14), (334, -8))), (334, 92), ch((334, 92), ((348, 86), (364, 82), (382, 82)), ((462, 82), (508, 130), (508, 212)), ((508, 300), (446, 346), (330, 346))), (332, 346), (332, 424), (430, 600), ch((430, 600), ((416, 606), (402, 608), (386, 608)), ((318, 608), (290, 566), (290, 476)), ((290, 330), (290, 160), (296, 0))))
    e = poly((420, 424), ch((430, 424), ((640, 420), (758, 330), (758, 206)), ((758, 74), (640, -8), (440, -12))), (420, -12)); l = poly(ch((2, 700), ((20, 590), (26, 470), (26, 350)), ((26, 220), (16, 90), (8, 0))), (137, 0), (137, 700))
    return U(n, l, moins(e, poly((200, 452), (430, 452), paral(o, F), (200, -45))))
PLUS = {'Æ': AE, 'Œ': OE, 'Ð': Dbar, 'Đ': Dbar, 'Ħ': Hbar, 'Ł': Lbar, 'Ø': Obar, 'Þ': Thorn, 'ẞ': Eszett}


# ---------------------------------------------------------------- les accents : le milieu en x = 0, le bas en y = 0 (ceux du dessous pendent)
def accent_aigu(x=0): return poly((x-70, 0), ar((x-70, 0), (x-22, 168), 5), (x+116, 168), ar((x+116, 168), (x+2, 0), -5))
def accent_grave(x=0): return bouge(accent_aigu(), x, sx=-1)
def accent_circ(): g = poly((-168, 0), ar((-168, 0), (-66, 168), 6), (-14, 168), (-14, 88), (-72, 0)); return U(g, bouge(g, sx=-1))
def accent_caron(): return bouge(accent_circ(), 0, 168, 1, -1)
def accent_tilde(): return poly(ch((-160, 34), ((-140, 120), (-104, 152), (-62, 152)), ((-16, 152), (14, 96), (56, 96)), ((82, 96), (98, 112), (106, 150))), (166, 140), ch((166, 140), ((150, 52), (112, 14), (66, 14)), ((18, 14), (-14, 70), (-54, 70)), ((-80, 70), (-94, 54), (-100, 22))))
def accent_trema(): return U(ov(-158, 14, -26, 146), ov(26, 14, 158, 146))
def accent_point(): return point(-76, 78, 76)
def accent_rond(): return moins(ov(-98, 0, 98, 196), ov(-46, 52, 46, 144))
def accent_macron(): return lame(-150, 78, 150, 78, 100, 70)
def accent_breve(): return moins(ov(-156, 0, 156, 312), ov(-190, 74, 190, 420), boite(-300, 156, 300, 500))
def accent_double(): return U(accent_aigu(-84), accent_aigu(74))
def cedille(): return poly((-44, 14), (36, 14), (28, -44), ch((28, -44), ((86, -48), (118, -80), (118, -126)), ((118, -186), (66, -222), (-6, -222)), ((-44, -222), (-76, -214), (-102, -200))), (-102, -126), ch((-102, -126), ((-76, -142), (-50, -150), (-26, -150)), ((-2, -150), (14, -140), (14, -122)), ((14, -100), (-8, -92), (-40, -92))))
def ogonek(): return poly((-52, 10), (60, 10), ch((60, 10), ((14, -34), (-6, -70), (-6, -102)), ((-6, -130), (10, -144), (36, -144)), ((58, -144), (80, -136), (104, -120))), (104, -196), ch((104, -196), ((72, -214), (38, -222), (4, -222)), ((-66, -222), (-106, -184), (-106, -124)), ((-106, -80), (-86, -34), (-52, 10))))
def virgule_b(): return poly((-54, -58), (72, -58), ar((72, -58), (6, -236), 6), (-66, -236), ar((-66, -236), (-54, -58), 4))
def caron_alt(): return poly((0, 700), (112, 700), ar((112, 700), (50, 490), 4), (-6, 490), ar((-6, 490), (0, 700), 4))
ACCENTS = {0x300: accent_grave, 0x301: accent_aigu, 0x302: accent_circ, 0x303: accent_tilde, 0x304: accent_macron, 0x306: accent_breve, 0x307: accent_point, 0x308: accent_trema, 0x30A: accent_rond, 0x30B: accent_double, 0x30C: accent_caron,
           0x326: virgule_b, 0x327: cedille, 0x328: ogonek}
DESSOUS = (0x326, 0x327, 0x328)
