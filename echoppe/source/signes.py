"""La ponctuation, les signes et les accents : la même tôle, les mêmes coupes."""
import math
from shapely.geometry import Polygon, LineString
from shapely.affinity import translate, rotate, scale
from lettres import P, union, boite, trav, S, H, X, T, K, R, C, D

M = 78.0                                  # l'épaisseur des signes
def bande(pts, e=M, bout=2): return LineString(pts).buffer(e / 2, cap_style=bout, join_style=2, mitre_limit=6)
def tr(g, x, y=0.0): return translate(g, x, y)
def tour(g, x, y): return rotate(g, 180, origin=(x, y))
def pt(x=0.0, y=0.0): return P((x, y + 26), (x + 80, y), (x + 118, y + 90), (x + 38, y + 116))                 # le point de l'enseigne
def petit(g, k, x, y, gras=0.0, kx=None):
    """Une lettre réduite, remise à l'épaisseur voulue."""
    b = g.bounds; q = scale(translate(g, -b[0], 0), kx or k, k, origin=(0, 0)); return translate(q.buffer(gras, join_style=2, mitre_limit=5) if gras else q, x + gras, y + gras)


def marques():
    """Les accents, dessinés au-dessus d'une minuscule, centrés en 0."""
    A = {}
    A['gravecomb'] = P((-96, 838), (-2, 838), (62, 700), (-4, 700))
    A['acutecomb'] = P((96, 838), (2, 838), (-62, 700), (4, 700))
    A['uni0302'] = P((-122, 698), (-40, 828), (36, 828), (118, 698), (44, 698), (-2, 768), (-48, 698))
    A['uni030C'] = P((-122, 828), (-40, 698), (36, 698), (118, 828), (44, 828), (-2, 758), (-48, 828))
    A['tildecomb'] = P((-124, 708), (-92, 804), (-44, 822), (34, 776), (58, 822), (124, 822), (92, 726), (44, 708), (-34, 754), (-58, 708))
    A['uni0304'] = P((-124, 720), (92, 720), (122, 794), (-94, 794))
    A['uni0306'] = P((-116, 828), (-94, 730), (-44, 698), (40, 698), (92, 730), (116, 828), (48, 828), (34, 778), (18, 768), (-22, 768), (-36, 778), (-48, 828))
    pet = lambda x, y=0.0: P((x - 58, 706 + y), (x + 22, 684 + y), (x + 58, 772 + y), (x - 22, 794 + y))
    A['uni0307'] = pet(0)
    d = lambda x: P((x - 46, 710), (x + 20, 692), (x + 46, 768), (x - 20, 786))
    A['uni0308'] = union(d(-70), d(70))
    A['uni030A'] = P((-84, 742), (-34, 690), (34, 690), (84, 742), (84, 806), (34, 858), (-34, 858), (-84, 806)).difference(P((-34, 758), (-14, 738), (14, 738), (34, 758), (34, 790), (14, 810), (-14, 810), (-34, 790)))
    a = P((74, 838), (-4, 838), (-58, 700), (0, 700)); A['uni030B'] = union(tr(a, -66), tr(a, 72))
    v = P((-46, -58), (34, -78), (52, -112), (-6, -230), (-58, -216), (-28, -146), (-62, -134))
    A['uni0326'] = v; A['uni0312'] = tr(tour(v, 0, -144), 0, 916)
    A['uni0327'] = P((-26, 30), (34, 20), (26, -52), (70, -82), (56, -160), (-22, -206), (-78, -188), (-62, -132), (-14, -146), (0, -120), (-40, -96))
    A['uni0328'] = P((-10, 40), (56, 30), (10, -78), (28, -112), (84, -100), (100, -154), (6, -188), (-62, -148), (-70, -84))
    A['caron.alt'] = P((-20, 760), (54, 760), (22, 598), (-34, 598))
    return A


def signes(L):
    """Les signes : nom -> forme. L : les lettres et les chiffres."""
    G = {}
    G['period'] = pt()
    virg = P((0, 26), (80, 0), (118, 90), (38, 116)).union(P((16, 40), (118, 90), (62, -112), (-14, -92), (22, -12)).buffer(0)).buffer(0)
    virg = P((38, 116), (118, 90), (46, -116), (-28, -94), (20, 14), (0, 26))
    G['comma'] = virg
    G['colon'] = union(pt(), pt(0, 372)); G['semicolon'] = union(virg, pt(0, 372))
    G['ellipsis'] = union(*[pt(i * 206) for i in range(3)])
    G['periodcentered'] = pt(0, 262)
    G['bullet'] = P((0, 296), (52, 230), (154, 206), (218, 262), (218, 362), (166, 428), (64, 452), (0, 396))
    pique = P((0, H - 92), (42, H), (S + 8, H - 70), (S - 14, 232), (30, 206), (10, 232))
    G['exclam'] = union(pique, pt(4)); G['exclamdown'] = tour(G['exclam'], 61, 312)
    G['question'] = union(P((0, H - 114), (16, H - 34), (S + 4, H), (316, H - 44), (316, 452), (212, 344), (212, 250), (98, 202), (98, 388), (204, 498), (204, H - T - 26), (S * .9, H - T - 14)), pt(98)); G['questiondown'] = tour(G['question'], 158, 312)
    G['hyphen'] = P((0, 250), (170, 250), (208, 340), (38, 340))
    G['endash'] = P((0, 250), (330, 250), (368, 340), (38, 340)); G['emdash'] = P((0, 250), (640, 250), (678, 340), (38, 340))
    G['underscore'] = P((0, -156), (470, -156), (500, -84), (30, -84))
    q = P((0, H), (104, H), (82, 520), (18, 498)); G['quotesingle'] = q; G['quotedbl'] = union(q, tr(q, 150))
    haut = tr(virg, 0, 632); G['quoteright'] = haut; G['quoteleft'] = tour(haut, 45, 632); G['quotesinglbase'] = virg
    G['quotedblright'] = union(haut, tr(haut, 156)); G['quotedblleft'] = union(G['quoteleft'], tr(G['quoteleft'], 156)); G['quotedblbase'] = union(virg, tr(virg, 156))
    ch = P((0, 318), (120, 494), (196, 460), (106, 318), (196, 176), (120, 142)); G['guilsinglleft'] = ch; G['guilsinglright'] = tour(ch, 98, 318)
    G['guillemotleft'] = union(ch, tr(ch, 160)); G['guillemotright'] = tour(G['guillemotleft'], 178, 318)
    par = P((0, 560), (0, 80), (112, -132), (208, -132), (100, 96), (100, 544), (208, 792), (112, 792)); G['parenleft'] = par; G['parenright'] = tour(par, 104, 330)
    cro = P((0, -132), (178, -132), (212, -48), (98, -48), (98, 706), (212, 706), (178, 792), (0, 792)); G['bracketleft'] = cro; G['bracketright'] = tour(cro, 106, 330)
    acc = P((70, -52), (128, -132), (214, -132), (246, -48), (166, -30), (166, 236), (108, 330), (166, 424), (166, 690), (246, 708), (214, 792), (128, 792), (70, 712), (70, 420), (0, 350), (0, 310), (70, 240)); G['braceleft'] = acc; G['braceright'] = tour(acc, 123, 330)
    G['slash'] = P((0, -124), (92, -90), (352, 792), (260, 758)); G['backslash'] = scale(G['slash'], -1, 1, origin=(176, 0))
    G['bar'] = P((0, -176), (84, -140), (84, 860), (0, 824))
    b = P((-32, 0), (32, 0), (44, 150), (-6, 176), (-44, 150)); G['asterisk'] = tr(union(*[rotate(b, a, origin=(0, 0)) for a in (0, 72, 144, 216, 288)], P((-40, -30), (40, -30), (40, 40), (-40, 40))), 170, 570)
    # les signes de calcul
    G['minus'] = trav(0, 330, 290, M); G['plus'] = union(G['minus'], P((143, 148), (221, 181), (221, 510), (143, 477)))
    G['equal'] = union(trav(0, 330, 196, M), trav(0, 330, 384, M))
    x1 = P((0, 170), (56, 116), (340, 488), (284, 542)); G['multiply'] = union(x1, scale(x1, -1, 1, origin=(170, 0)))
    pd = lambda x, y: P((x - 50, y - 26), (x + 16, y - 46), (x + 50, y + 26), (x - 16, y + 46)); G['divide'] = union(G['minus'], pd(181, 510), pd(181, 148))
    moins = P((0, 292), (0, 366), (330, 560), (330, 460), (112, 329), (330, 198), (330, 98)); G['less'] = moins; G['greater'] = tour(moins, 165, 329)
    G['asciicircum'] = P((0, 444), (132, H), (222, H), (354, 444), (258, 444), (177, 640), (96, 444))
    G['asciitilde'] = P((0, 230), (46, 366), (116, 394), (250, 318), (290, 394), (384, 394), (338, 258), (268, 230), (134, 306), (94, 230))
    G['degree'] = P((0, 560), (64, 500), (160, 500), (224, 560), (224, 688), (160, H), (64, H), (0, 688)).difference(P((74, 592), (94, 574), (130, 574), (150, 592), (150, 656), (130, 674), (94, 674), (74, 656)))
    # les signes à lettres
    f = 60.0
    G['numbersign'] = union(P((60, 0), (136, 30), (236, H), (160, H - 30)), P((228, 0), (304, 30), (404, H), (328, H - 30)), trav(0, 400, 206, f + 6), trav(38, 438, 458, f + 6))
    G['at'] = at()
    G['ampersand'] = esperluette()
    o = petit(L['o'], .5, 0, 0, 12); G['percent'] = union(tr(o, 0, H - 348), tr(o, 330, 0), P((96, -30), (178, 0), (420, H + 30), (338, H)))
    G['uni2030'] = union(tr(o, 0, H - 348), tr(o, 330, 0), tr(o, 560, 0), P((96, -30), (178, 0), (420, H + 30), (338, H)))
    s = L['S']; G['dollar'] = union(s, P((138, H - 60), (214, H - 80), (214, 868), (138, 836)), P((138, -112), (214, -80), (214, 90), (138, 100)))
    c = L['c']; G['cent'] = union(c, P((130, X - 80), (206, X - 90), (206, 760), (130, 728)), P((130, -112), (206, -80), (206, 100), (130, 110)))
    cc = tr(L['C'], 60); G['Euro'] = union(cc, trav(-20, 300, 404, 66), trav(-20, 276, 280, 66))
    G['sterling'] = union(P((70, 90), (184, 90), (184, 636), (292, 612), (332, 715), (184, H), (70, 636)), trav(-14, 268, 320, 78), P((-16, 66), (284, 0), (332, 106), (32, 172)))
    y = 330.0; G['yen'] = union(P((0, H - 40), (96, H), (194, 470), (296, H), (392, H - 40), (252, 372), (252, 0), (138, 0), (138, 372)), trav(6, 344, 286, 58), trav(6, 344, 164, 58))
    G['section'] = para()
    G['paragraph'] = P((188, -124), (188, 330), (90, 330), (0, 412), (0, 650), (98, H), (452, H), (424, 680), (396, 680), (396, -84), (322, -124), (322, 680), (262, 680), (262, -84))
    rond = P((0, 210), (150, 40), (470, 0), (620, 130), (620, 540), (470, 708), (150, 748), (0, 620)); an = rond.difference(rond.buffer(-58, join_style=2))
    G['copyright'] = union(an, petit(L['C'], .5, 212, 178, 8)); G['registered'] = union(an, petit(L['R'], .47, 196, 190, 8))
    G['trademark'] = union(petit(L['T'], .46, 0, 404, 9), petit(L['M'], .46, 226, 404, 9))
    G['ordfeminine'] = petit(L['a'], .54, 0, 396, 9); G['ordmasculine'] = petit(L['o'], .54, 0, 396, 9)
    for n, c in (('uni00B9', 'one'), ('uni00B2', 'two'), ('uni00B3', 'three')): G[n] = petit(L[c], .5, 0, 366, 14)
    bas = lambda c: petit(L[c], .5, 0, 0, 9 if c == 'four' else 14, .66 if c == 'four' else None); fr = P((0, -30), (78, 0), (330, H + 30), (252, H))
    for n, a, z in (('onequarter', 'uni00B9', 'four'), ('onehalf', 'uni00B9', 'two'), ('threequarters', 'uni00B3', 'four')):
        g = G[a]; w = g.bounds[2] - g.bounds[0]; G[n] = union(tr(g, -g.bounds[0]), tr(fr, w - 80), tr(bas(z), w + 170))
    G['uni2116'] = union(L['N'], tr(petit(L['o'], .56, 0, 300, 12), 452), tr(trav(0, 178, 176, 60), 452))
    G['dagger'] = union(P((150, -124), (240, -86), (240, H), (150, H - 38)), trav(0, 350, 470, M)); G['daggerdbl'] = union(G['dagger'], trav(0, 350, 132, M))
    return G


def at():
    """L'arobase : un a dans un cadre à pans coupés ; le sol du a file jusqu'au cadre et tourne autour."""
    sol = lambda x: 100 - K * (x - 190)
    cadre = P((0, 560), (134, 704), (650, 640), (760, 520), (760, 96), (640, sol(640)), (190, sol(190)), (190, 440), (276, 526), (480, 480), (480, sol(480) + 82), (618, sol(618) + 82), (680, 134), (680, 490), (614, 564),
              (166, 620), (80, 530), (80, 4), (160, -78), (560, -122), (530, -200), (124, -154), (0, -30))
    return cadre.difference(P((272, 445), (398, 417), (398, sol(398) + 82), (272, sol(272) + 82)))


def esperluette():
    """Le « et » de la gothique : un E à deux pans, un t planté dans son sol."""
    e = P((0, 96), (410, 5), (452, 108), (S, 183), (S, 306), (166, 348), (230, 348), (262, 440), (150, 440), (108, 474), (108, 598), (142, 638), (286, 606), (326, 702), (118, H), (14, 640), (14, 462), (66, 396), (0, 336))
    return union(e, P((296, 90), (400, 90), (400, 500), (296, 456)), P((250, 262), (468, 262), (508, 356), (400, 356), (296, 370)))


def para():
    """Le paragraphe : deux crochets qui s'enlacent autour d'un œil."""
    h = bande([(312, 702), (130, 742), (65, 677), (65, 560), (291, 400), (291, 262), (200, 164)], 80)
    return union(h, tour(h, 178, 330))
