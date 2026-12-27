"""La ponctuation, les signes et les accents, avec la même plume."""
import math
from plume import droit, courbe, suite, tour, Trace, raide, reduit
from minuscules import losange, MAIGRE, H, B, RG, RP, E
import minuscules, capitales
K, Z = capitales.K, capitales.Z
MOYEN = (84.0, 15.0, 40.0)
PLAT = (62.0, 22.0, 0.0)               # la plume à plat, pour les signes de calcul en biais
DEBOUT = (62.0, 22.0, 90.0)
YM, YB = 640.0, -90.0                   # à quelle hauteur un accent suit la torsion : au-dessus, au-dessous


def los(x, y, d=24, p=None, yc=None): return Trace(losange(x, y, d), p, raide(y if yc is None else yc))
def tourne(l, cx, cy): return [Trace([(2*cx - x, 2*cy - y) for x, y in t.pts], t.plume, t.plie) for t in l]
def pose(l, dx, dy, yc=None): return [Trace([(x + dx, y + dy) for x, y in t.pts], t.plume, raide(yc) if yc is not None else t.plie) for t in l]
def petit(l, k, x0, y0, plume, yc=None): return [Trace(t.pts, plume, reduit(k, x0, y0, yc)) for t in l]


def marques(q):
    """Les accents, dessinés pour une minuscule centrée en 0. Les noms sont ceux des signes combinants."""
    M = {}
    h = lambda pts, p: Trace(pts, p, raide(YM))
    b = lambda pts, p: Trace(pts, p, raide(YB))
    M['gravecomb'] = [h([(-40, 694), (32, 596)], (74, 15, 40))]
    M['acutecomb'] = [h([(40, 694), (-32, 596)], (74, 15, -40))]
    M['uni0302'] = [h(droit([(-76, 592), (0, 684), (76, 592)]), (64, 18, 40))]
    M['uni030C'] = [h(droit([(-76, 690), (0, 598), (76, 690)]), (64, 18, 40))]
    M['tildecomb'] = [h(courbe([(-92, 612), (-34, 676), (34, 612), (92, 676)], 52, 52), (74, 15, 40))]
    M['uni0304'] = [h([(-70, 634), (70, 634)], (76, 15, 40))]
    M['uni0306'] = [h(courbe([(-70, 690), (0, 604), (70, 690)], -76, 76), (62, 18, 40))]
    M['uni0307'] = [los(0, 640, 30, (100, 15, 40), YM)]
    M['uni0308'] = [los(-74, 636, 20, (78, 15, 40), YM), los(74, 636, 20, (78, 15, 40), YM)]
    M['uni030A'] = [h(droit([(0, 576), (-54, 640), (0, 704), (54, 640), (0, 576)]), (42, 14, 40))]
    M['uni030B'] = pose(M['acutecomb'], -58, 0, YM) + pose(M['acutecomb'], 58, 0, YM)
    M['uni0312'] = [h(droit([(26, 562), (-18, 604), (26, 706)]), (74, 15, 40))]                      # la virgule retournée, sur le g letton
    M['uni0326'] = [b(droit([(-22, -84), (18, -120), (-28, -216)]), (74, 15, 40))]
    M['uni0327'] = [b(droit([(4, -20), (-6, -74), (42, -116), (-40, -178)]), (66, 15, 40))]
    M['uni0328'] = [b(courbe([(16, 10), (-26, -76), (22, -136), (82, -118)], -120, 28), (62, 15, 40))]
    M['uni0364'] = [Trace([(x * .42 - 40, y * .42 + 554) for x, y in t.pts], (52, 11, 40), raide(YM)) for t in minuscules.lettres(q)['e'][0]]      # le petit e : le tréma allemand d'origine
    M['caron.alt'] = [h(droit([(-22, 706), (20, 668), (-22, 566)]), (74, 15, 40))]
    return M


def croix(q):
    """Les croix gothiques, à la place des croix du clavier emoji. Toujours en miroir : jamais de bras crochus, jamais de croix de fer."""
    C = {}
    t = lambda pts, p=None: Trace(pts, p)
    fleuron = lambda x, y, dx, dy: [los(x + dx * 46, y + dy * 42, 24, (92, 15, 40), y), los(x + dy * 55, y + dx * 50, 24, (92, 15, 40), y), los(x - dy * 55, y - dx * 50, 24, (92, 15, 40), y)]      # trois losanges au bout du bras
    C['dagger'] = [t([(0, 680), (0, -130)], MOYEN), t([(-124, 470), (124, 470)], MOYEN)]
    C['daggerdbl'] = [t([(0, 680), (0, -130)], MOYEN), t([(-124, 490), (124, 490)], MOYEN), t([(-124, 90), (124, 90)], MOYEN)]
    C['uni271D'] = [t([(0, 662), (0, 32)]), t([(-178, 452), (178, 452)])]                                                              # la croix latine, taillée à la plume
    C['uni2670'] = [t([(0, 610), (0, 92)], MOYEN), t([(-150, 392), (150, 392)], MOYEN)] + fleuron(0, 600, 0, 1) + fleuron(0, 100, 0, -1) + fleuron(-156, 392, -1, 0) + fleuron(156, 392, 1, 0)      # la croix fleuronnée
    C['uni271F'] = C['uni271D'] + [los(x, y, 16, (72, 15, 40)) for x, y in ((-150, 600), (150, 600), (-150, 304), (150, 304))]          # la croix aux quatre losanges
    C['uni271E'] = [t(droit([(-56, 668), (56, 668), (56, 508), (196, 508), (196, 396), (56, 396), (56, 28), (-56, 28), (-56, 396), (-196, 396), (-196, 508), (-56, 508), (-56, 668)]), (44, 18, 40))]         # la croix au trait
    C['uni2626'] = [t([(0, 690), (0, -10)]), t([(-84, 590), (84, 590)], MOYEN), t([(-176, 444), (176, 444)]), t([(-120, 214), (120, 100)], MOYEN)]                   # la croix orthodoxe
    C['uni2628'] = [t([(0, 690), (0, -10)]), t([(-116, 566), (116, 566)], MOYEN), t([(-184, 392), (184, 392)])]                       # la croix de Lorraine
    C['uni2629'] = [t([(0, 562), (0, 62)], MOYEN), t([(-250, 312), (250, 312)], MOYEN), t([(-104, 562), (104, 562)], MOYEN), t([(-104, 62), (104, 62)], MOYEN), t([(-250, 408), (-250, 216)], MOYEN), t([(250, 408), (250, 216)], MOYEN)] + [
        los(x, y, 16, (72, 15, 40)) for x in (-136, 136) for y in (428, 196)]                                                             # la croix de Jérusalem
    pts = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    C['uni271A'] = [Trace([(-176, 312), (176, 312)], (40, 156, 0), raide(312)), Trace([(0, 488), (0, 136)], (156, 40, 0), raide(312))]                                   # la croix suisse
    anc = lambda dx, dy: [Trace([(0, 312), (dx * 210, 312 + dy * 210)], MOYEN)] + [Trace([(x * dy * s + y * dx, 312 + y * dy - x * dx * s) for x, y in courbe([(0, 200), (58, 246), (98, 196)], 36, -96)], (50, 18, 40)) for s in (1, -1)]
    C['uni2722'] = [x for d in pts for x in anc(*d)]                                                                                     # la croix ancrée
    return C


def signes(q):
    """Les signes : nom -> tracés."""
    S = {}
    m = minuscules.lettres(q); c = capitales.lettres(q, 'sobre'); g = capitales.lettres(q)
    t = lambda pts, p=MOYEN: Trace(pts, p)
    pt = los(0, 46)
    virg = [Trace(droit([(-26, 66), (20, 26), (-32, -86)]), None, raide(20))]
    S['period'] = [pt]
    S['comma'] = virg
    S['colon'] = [pt, los(0, 380)]
    S['semicolon'] = virg + [los(0, 380)]
    S['ellipsis'] = [los(i * 196, 46) for i in range(3)]
    S['periodcentered'] = [los(0, 250)]
    S['bullet'] = [los(0, 270, 46)]
    S['exclam'] = [Trace(droit([(-40, 706), (6, 656), (2, 246)])), pt]
    S['question'] = [Trace(suite(courbe([(-96, 600), (0, K), (100, 570), (14, 410)], 48, -118), droit([(14, 410), (4, 246)]))), pt]
    S['exclamdown'] = tourne(S['exclam'], 0, 250); S['questiondown'] = tourne(S['question'], 0, 250)
    S['hyphen'] = [t([(-58, y), (58, y + 62)], (56, 18, -28)) for y in (164, 278)]                    # le trait d'union double des gothiques
    S['endash'] = [t([(0, 262), (260, 262)])]
    S['emdash'] = [t([(0, 262), (560, 262)])]
    S['underscore'] = [t([(0, -110), (420, -110)])]
    S['quotesingle'] = [t([(0, 700), (-4, 548)], (96, 15, 40))]
    S['quotedbl'] = pose(S['quotesingle'], -74, 0) + pose(S['quotesingle'], 74, 0)
    haut = pose(virg, 0, 616, 640); bas = virg
    S['quoteright'] = haut; S['quoteleft'] = tourne(haut, 0, 630)
    S['quotesinglbase'] = bas
    deux = lambda l: l + pose(l, 158, 0)
    S['quotedblright'] = deux(haut); S['quotedblleft'] = deux(S['quoteleft']); S['quotedblbase'] = deux(bas)
    ch = [t(droit([(46, 404), (-52, 256), (46, 108)]))]
    S['guilsinglleft'] = ch; S['guilsinglright'] = tourne(ch, 0, 256)
    S['guillemotleft'] = ch + pose(ch, 150, 0); S['guillemotright'] = tourne(S['guillemotleft'], 75, 256)
    S['parenleft'] = [t(courbe([(84, 764), (-36, 306), (84, -152)], -132, -48))]
    S['parenright'] = tourne(S['parenleft'], 0, 306)
    S['bracketleft'] = [t(droit([(100, 744), (0, 744), (0, -132), (100, -132)]))]
    S['bracketright'] = tourne(S['bracketleft'], 0, 306)
    S['braceleft'] = [t(suite(courbe([(120, 764), (34, 660), (44, 430), (-48, 306)], -160, -140), courbe([(-48, 306), (44, 182), (34, -48), (120, -152)], -40, -20)))]
    S['braceright'] = tourne(S['braceleft'], 0, 306)
    S['slash'] = [t([(-60, -110), (170, 730)])]
    S['backslash'] = [t([(-60, 730), (170, -110)], (70, 15, 0))]
    S['bar'] = [t([(0, 780), (0, -180)])]
    S['asterisk'] = [Trace([(-r * math.cos(a), 566 - r * math.sin(a)), (r * math.cos(a), 566 + r * math.sin(a))], (52, 20, 0) if i else (52, 20, 40), raide(566)) for i, (a, r) in enumerate(((math.radians(90), 108), (math.radians(30), 112), (math.radians(150), 112)))]
    f = (62, 18, 40)
    S['numbersign'] = [t([(40, -10), (110, 640)], f), t([(230, -10), (300, 640)], f), t([(-40, 212), (350, 212)], f), t([(-10, 424), (380, 424)], f)]
    S['ampersand'] = [Trace(suite(courbe([(430, 74), (330, 30), (104, 470), (112, 610), (206, K), (278, 560), (190, 420), (32, 250), (30, 130), (150, Z), (300, 110), (392, 330)], 200, 76)), (98, 15, 40))]
    a = petit(m['a.rond'][0], .66, 236, 92, (76, 14, 40), 240)
    S['at'] = a + [Trace(courbe([(500, -76), (290, -130), (20, 40), (-10, 330), (180, 610), (450, 640), (650, 430), (640, 190), (520, 96)], 206, 200), (62, 16, 40))]
    o = lambda x, y, k=.56: petit(m['o'][0], k, x, y, (66, 14, 40), y + 130)
    S['percent'] = o(0, 344) + o(330, 0) + [t([(70, -20), (356, 660)], (58, 16, 40))]
    S['plus'] = [t([(-140, 256), (140, 256)]), t([(0, 410), (0, 102)])]
    S['minus'] = [t([(-140, 256), (140, 256)])]
    S['multiply'] = [t([(-106, 362), (106, 150)], PLAT), t([(-106, 150), (106, 362)], PLAT)]
    S['divide'] = S['minus'] + [los(0, 412, 16, (74, 15, 40)), los(0, 100, 16, (74, 15, 40))]
    S['equal'] = [t([(-140, y), (140, y)]) for y in (326, 186)]
    S['less'] = [t(droit([(130, 398), (-126, 256), (130, 114)]), DEBOUT)]; S['greater'] = tourne(S['less'], 0, 256)
    S['asciicircum'] = [t(droit([(-112, 470), (0, 650), (112, 470)]), PLAT)]
    S['asciitilde'] = [t(courbe([(-150, 214), (-60, 308), (60, 204), (150, 298)], 52, 52))]
    S['degree'] = [Trace(droit([(0, 496), (-72, 580), (0, 664), (72, 580), (0, 496)]), (58, 15, 40), raide(580))]
    dos = [(262, K), (44, 548, 130), (44, 436, 90), (400, 270, 90), (400, 130, 130), (236, Z), (30, 140)]
    S['dollar'] = [Trace(droit([(414, 572), *dos])), t([(236, 790), (236, -92)], (52, 15, 40))]
    S['cent'] = m['c'][0] + [t([(66, -84), (150, 590)], (52, 15, 40))]
    S['sterling'] = [Trace(suite(courbe([(372, 560), (252, K), (138, 540), (136, 400)], 118, -90), droit([(136, 400), (136, 100)]))), Trace(courbe([(-14, 60), (84, 92), (246, 40), (408, 150)], 48, 58)), t([(10, 344), (300, 344)])]
    S['yen'] = [Trace(droit([(-20, 690), (54, 616), (196, 360), (196, 0)])), t([(396, 690), (216, 366)], (92, 15, 8)), t([(50, 262), (350, 262)], f), t([(50, 142), (350, 142)], f)]
    x = 1.08
    S['Euro'] = [Trace([(px * x, y) for px, y in suite(droit([(440, 566), (290, K)]), courbe([(290, K), (30, 380), (30, 300), (250, Z)], 198, -18), droit([(250, Z), (446, 160)]))]), t([(-60, 400), (320, 400)], f), t([(-60, 286), (290, 286)], f)]
    S['section'] = [Trace(droit([(196, 588), (102, K), (4, 590, 50), (4, 524, 50), (196, 372, 50), (196, 300, 50), (128, 236)]), MOYEN), Trace(droit([(76, 446), (4, 384, 50), (4, 310, 50), (196, 158, 50), (196, 92, 50), (96, 16), (-6, 92)]), MOYEN)]
    S['paragraph'] = [Trace(droit([(206, 634), (120, K), (0, 560, 80), (0, 450, 60), (120, 356), (190, 392)])), t([(226, 650), (226, -110)]), t([(374, 650), (374, -110)]), t([(150, 650), (430, 650)], f)]
    rond = lambda: Trace(tour(330, 316, 90, -270, 316, 316, 90), (46, 15, 40), raide(316))
    fixe = lambda l: [Trace(t.plie(t.pts, 0.0), t.plume, raide(316)) for t in l]                 # un cachet : il ne se plie pas
    S['copyright'] = [rond()] + fixe(petit(g['C.brise'][0][:1], .52, 190, 136, (70, 14, 40), 316))
    S['registered'] = [rond()] + fixe(petit(c['R'][0], .5, 208, 140, (66, 14, 40), 316))
    S['trademark'] = petit(g['T'][0][:1] + [Trace([(248, 600), (248, 30)])], .46, 0, 390, (56, 13, 40), 560) + petit(c['M'][0], .46, 300, 390, (56, 13, 40), 560)
    S['ordfeminine'] = petit(m['a.rond'][0], .6, 0, 390, (72, 14, 40), 540)
    S['ordmasculine'] = petit(m['o'][0], .6, 0, 390, (72, 14, 40), 540)
    S.update(croix(q))
    return S
