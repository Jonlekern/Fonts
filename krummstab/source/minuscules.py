"""Les minuscules et les chiffres : le squelette au repos. Les fûts ont leur axe en 0 et en E ; la hauteur d'x est 500."""
import math
from plume import droit, courbe, suite, tour, cap, Trace, raide, reduit
E = 184.0                    # d'un fût à l'autre
H, B = 474.0, 26.0           # l'axe des pointes du haut et du bas
R, RG, RP = 62.0, 215.0, 34.0          # l'adouci courant, l'épaule ronde (haut gauche, bas droite), l'épaule cassée (les deux autres)
TETE = [(-58, 486), (0, 420)]
MAIGRE = (58.0, 15.0, 40.0)            # une plume plus étroite, pour les barres et les petits signes


def bas(x): return [(x, 70), (x + 42, 28)]                   # le pied d'un jambage : un losange
def pied(x, y=92, d=64): return [(x, y, 190), (x + d, 20)]     # le pied de sortie file en courbe
def epaule(x): return [(x + 8, 398), (x + 104, H), (x + E, 396, R)]
def losange(x, y, d=33): return [(x - d, y + d * .84), (x + d, y - d * .84)]


def point(x, y, d=33): return Trace(droit(losange(x, y, d)), plie=raide(y))


def fourche(x=0.0, y=590.0):
    """La hampe fourchue des manuscrits : la plume se pose à gauche, puis à droite."""
    return [(x + 12, y + 34), (x + 72, y + 98)]


def hampe(x=0.0, y=590.0): return [(x - 60, y + 104), (x, y + 30)]


def queue(x, y, q, cx=None, cy=-116, r=98, r0=62):
    """La descendante s'enroule en petite crosse sous la ligne ; la torsion la serre un peu plus."""
    cx = x - 134 if cx is None else cx
    t = tour(cx, cy, -78, -240 - 4 * q, r, r0 - 2 * q)
    h = math.radians(cap(t))
    return suite(courbe([(x, y), t[0]], -90, cap(t, False)), t, [(t[-1][0] + 24 * math.cos(h), t[-1][1] + 24 * math.sin(h))])


def lettres(q):
    """Toutes les minuscules à la torsion q : nom -> (tracés, largeur du squelette)."""
    e = E; L = {}
    T = lambda *t: [Trace(droit(x)) for x in t]
    haut = [(e - 16, 100), (80, B), (0, 96, RP), (0, 380, RG), (104, H), (e, 398, RP), (e, 210)]          # une panse, d'un seul trait, jusqu'au fût de droite
    ferme = lambda x=0: [(x + 80, B), (x, 96, RP), (x, 380, RG), (x + 104, H), (x + e, 402, RP), (x + e, 120, RG), (x + 80, B)]
    panse = lambda x=0: [(x + 14, 402), (x + 104, H), (x + e, 402, RP), (x + e, 120, RG), (x + 80, B), (x + 14, 86)]
    oeil = lambda x=0: [(x + 4, 238), (x + e + 2, 372), (x + 104, H + 2), (x, 380, RG), (x, 96, RP), (x + 82, B), (x + e + 12, 128)]
    trait = lambda a, b, w=MAIGRE: Trace([a, b], w)

    L['a'] = T([(6, 392), (102, H), (e, 402, RP), *pied(e)], [(e - 10, 292), (0, 206, 46), (0, 92, 50), (78, B), (e - 16, 104)]), e
    L['b'] = T(hampe() + [(0, 96, RP), (80, B), (e, 120, RG), (e, 402, RP), (104, H), (14, 402)], fourche()), e
    L['c'] = T([(e + 6, 404), (104, H), (0, 380, RG), (0, 96, RP), (82, B), (e + 12, 128)]), e - 10
    s = tour(-26, 590, 86, 226 + 16 * q, 86, 62)
    L['d'] = T([(e - 6, 330), (112, 464), (0, 374, RG), (0, 96, RP), (80, B), (e, 120, RG), (e, 240)]) + [
        Trace(suite(droit([(e, 230), (e, 330)]), courbe([(e, 330), (120, 560), (-20, 676)], 90, 176), s, [(s[-1][0] + 16, s[-1][1] - 19)]))], e
    L['e'] = T(oeil()), e - 6
    L['f'] = T([(182, 604), (92, 680), (0, 590, 90), (0, -150)], [(-84, 464), (140, 464)]), 110
    L['g'] = [Trace(suite(droit(haut), queue(e, 160, q)))], e
    L['h'] = T(hampe() + bas(0), fourche()) + [Trace(suite(droit([(14, 402), (104, H), (e, 396, R), (e, 250)]), courbe([(e, 250), (e - 6, 70), (84, -140)], -90)))], e
    L['dotlessi'] = T(TETE + pied(0)), 0
    L['i'] = L['dotlessi'][0] + [point(0, 640)], 0
    L['uni0237'] = [Trace(suite(droit(TETE + [(0, 210)]), queue(0, 160, q)))], 0
    L['j'] = L['uni0237'][0] + [point(0, 640)], 0
    L['k'] = T(hampe() + bas(0), fourche(), [(14, 402), (104, H), (e - 8, 408), (20, 278)], [(70, 312), (e - 6, 196, 50), *pied(e - 6)]), e
    L['l'] = T(hampe() + pied(0), fourche()), 0
    L['m'] = T(TETE + bas(0), epaule(0) + bas(e), epaule(e) + pied(2 * e)), 2 * e
    L['n'] = T(TETE + bas(0), epaule(0) + pied(e)), e
    L['o'] = T(ferme()), e
    L['p'] = T(TETE + [(0, -190)], panse()), e
    L['q'] = T([(e - 16, 100), (80, B), (0, 96, RP), (0, 380, RG), (104, H), (e, 398, RP), (e, -190)]), e
    L['r'] = T(TETE + bas(0), [(8, 398), (96, H), (166, 410)]), 120
    L['s'] = T([(e + 2, 396), (100, H), (0, 398, RP), (0, 336, RP), (e, 196, RP), (e, 112, RP), (84, B), (-20, 108)]), e
    L['longs'] = T([(182, 604), (92, 680), (0, 590, 90), (0, -150)], [(-78, 440), (-6, 462)]), 110
    L['t'] = T([(-46, 552), (0, 500), (0, 100, R), (74, B), (140, 82)], [(-60, 464), (126, 464)]), 100
    L['u'] = T(TETE + [(0, 94, RP), (80, B), (e - 16, 100)], [(e - 34, 466), (e, 424), *pied(e)]), e
    L['v'] = T([(-66, 566), (0, 470), (0, 94, RP), (80, B), (e, 120, RG), (e, 402, RP), (104, H), (14, 402)]), e
    L['w'] = T([(-66, 566), (0, 470), (0, 94, RP), (80, B), (e - 16, 100)], [(e - 66, 566), (e, 470), (e, 94, RP), (e + 80, B), (2*e, 120, RG), (2*e, 402, RP), (e + 104, H), (e + 14, 402)]), 2 * e
    L['x'] = [Trace(courbe([(-46, 426), (24, 466), (96, 250), (168, 34), (238, 82)], 44, 46))] + T([(e + 10, H + 14), (-18, B - 14)]) + [trait((-12, 250), (204, 250))], e          # la barre : tordu à fond, le x reste un x
    L['y'] = T([(-66, 566), (0, 470), (0, 94, RP), (80, B), (e - 16, 100)]) + [Trace(suite(droit([(14, 402), (104, H), (e, 396, R), (e, 210)]), queue(e, 160, q)))], e
    L['z'] = [Trace(suite(droit([(-6, 396), (88, H), (e - 8, 404), (62, 284), (e, 196, 60), (e, 130)]), queue(e, 80, q)))], e
    # les lettres en plus
    L['germandbls'] = T([(66, 424), (e + 6, 540, 50), (e + 10, 604, 50), (100, 684), (0, 590, 90), (0, -150)], [(74, 416), (e + 14, 300, 60), (e + 14, 108, RP), (100, B), (44, 72)]), e + 24
    L['ae'] = T([(6, 392), (102, H), (e, 402, RP), (e, 240)], [(e - 10, 292), (0, 206, 46), (0, 92, 50), (78, B), (e - 16, 104)], oeil(e)), 2 * e
    L['oe'] = T([(e - 16, 100)] + ferme()[:-2] + [(e, 240)], oeil(e)), 2 * e
    L['oslash'] = L['o'][0] + [trait((-44, -26), (e + 46, 526))], e
    L['eth'] = L['d'][0] + [trait((58, 510), (216, 604))], e
    L['dcroat'] = L['d'][0] + [trait((122, 556), (262, 556))], e
    # les variantes : les formes courantes des gothiques imprimées (un a d'un seul étage, des hampes courbes), à notre plume
    courbee = lambda x=0: Trace(suite(droit([(x, 380), (x, 560)]), courbe([(x, 560), (x + 22, 650), (x + 104, 712)], 90, 34)))
    L['a.rond'] = T([(e - 16, 100), (80, B), (0, 96, RP), (0, 350, RG), (112, 442), (e, 474), *pied(e)]), e
    L['b.rond'] = [courbee()] + T([(0, 400), (0, 96, RP), (80, B), (e, 120, RG), (e, 402, RP), (104, H), (14, 402)]), e
    L['h.rond'] = [courbee()] + T([(0, 400)] + bas(0)) + [L['h'][0][2]], e
    L['k.rond'] = [courbee()] + T([(0, 400)] + bas(0)) + L['k'][0][2:], e
    L['l.rond'] = [courbee()] + T([(0, 400)] + pied(0)), 0
    L['f.rond'] = [Trace(suite(courbe([(214, 716), (150, 640), (74, 676), (0, 570)], 232, -90), droit([(0, 570), (0, -150)])))] + T([(-84, 464), (140, 464)]), 110
    for k in 'bhkl':                                              # la hampe et le corps d'un seul trait
        c, b = L[k + '.rond'][0][:2]
        L[k + '.rond'] = [Trace(suite([tuple(p) for p in c.pts[::-1]][:-2], [tuple(p) for p in b.pts[1:]]))] + L[k + '.rond'][0][2:], L[k + '.rond'][1]
    L['thorn'] = [Trace(suite([tuple(p) for p in courbee().pts[::-1]][:-2], [(0, 380), (0, -190)]))] + T(panse()), e
    L['lslash'] = L['l.rond'][0] + [trait((-84, 250), (88, 372))], 0
    L['hbar'] = L['h.rond'][0] + [trait((-86, 556), (110, 556))], e
    # les lettres collées : le c et le h (ou le k) partagent leurs pointes
    dec = lambda l, d: [Trace([(x + d, y) for x, y in t.pts], t.plume, t.plie) for t in l]
    ch = 286
    L['c_h'] = T([(ch - 4, 412), (e + 14, 402), (104, H), (0, 380, RG), (0, 96, RP), (82, B), (e - 22, 98)]) + dec(L['h.rond'][0], ch), ch + e
    L['c_k'] = T([(ch - 4, 412), (e + 14, 402), (104, H), (0, 380, RG), (0, 96, RP), (82, B), (e - 22, 98)]) + dec(L['k.rond'][0], ch), ch + e
    # les chiffres : à la hauteur des minuscules, avec leurs hampes et leurs queues
    L['zero'] = T(ferme()), e
    L['one'] = [Trace(suite(droit([(-92, 384), (0, 468), (0, 300)]), courbe([(0, 300), (2, 160), (-22, 0)], -90, -104)))], 0
    L['two'] = [Trace(suite(courbe([(14, 372), (96, H), (186, 380), (112, 214), (-10, 44)], 96, -130), courbe([(-10, 44), (70, 62), (150, 32), (226, 108)], 30, 58)))], e
    L['three'] = [Trace(suite(droit([(-8, 392), (84, H), (166, 404), (58, 288), (116, 244)]), courbe([(116, 244), (196, 100), (92, -130), (-44, -96)], -36, 140)))], e
    L['four'] = T([(136, H + 20), (-26, 104), (226, 104)]) + [Trace(courbe([(140, 292), (142, 40), (116, -176)], -90, -104))], e
    L['five'] = [Trace(suite(droit([(204, H), (32, H), (18, 262)]), courbe([(18, 262), (110, 286), (196, 110), (90, -132), (-46, -96)], 36, 140)))], e
    L['six'] = [Trace(suite(courbe([(190, 706), (52, 560), (0, 330), (0, 230)], 214, -90), droit([(0, 230), (0, 96, RP), (80, B), (e, 120, 130), (e, 270, RP), (100, 344), (14, 280)])))], e
    L['seven'] = [Trace(suite(droit([(-26, 380), (56, H), (206, H)]), courbe([(206, H), (110, 190), (78, -176)], -106, -92)))], e
    L['eight'] = T([(e / 2 + 6, 330), (6, 420, 50), (6, 560, 56), (98, 642), (e - 4, 566, 56), (e - 4, 430, 50), (e / 2 - 6, 340)],
                   [(e / 2, 346), (-4, 250, 56), (-4, 100, RP), (84, B), (e + 6, 120, 110), (e + 6, 256, 56), (e / 2 - 4, 336)]), e
    L['nine'] = [Trace(suite(droit([(e - 16, 192), (84, 128), (0, 196, RP), (0, 380, RG), (104, H), (e, 402, RP), (e, 210)]), queue(e, 160, q)))], e
    return L
