"""Les formes : rien que des rectangles. Une diagonale est un escalier.
Une forme est une liste de rectangles (x0, y0, x1, y1) ; le pied de la lettre est à 0, sa tête à H."""
from shapely.geometry import box
from shapely.ops import unary_union
H, S, T = 800, 104, 96              # hauteur, fût, barre
FORMES = {}                         # nom : (largeur, rectangles)


def lettre(k, h=H):
    """une capitale de hauteur h ; moins haute (pour loger un accent), ses barres maigrissent un peu"""
    T = 96 if h > 700 else 84 if h > 620 else 80; m = h/2-T/2; r = lambda *a: list(a)
    if k == 'A': w = 430; b = .375*h; return w, r((0, 0, S, h), (w-S, 0, w, h), (0, h-T, w, h), (0, b, w, b+T))
    if k == 'B': w = 430; u = w-34; return w, r((0, 0, S, h), (0, h-T, u-44, h), (0, m, u-44, m+T), (0, 0, w-44, T), (u-S, m+T/2+14, u, h-44), (w-S, 44, w, m+T/2-14), (S, m, w-S+20, m+T))
    if k == 'C': w = 420; t = .09*h; return w, r((0, 0, S, h), (0, h-T, w, h), (0, 0, w, T), (w-S, h-T-t, w, h), (w-S, 0, w, T+t))
    if k == 'D': w = 430; return w, r((0, 0, S, h), (0, h-T, w-80, h), (0, 0, w-80, T), (w-S, 80, w, h-80), (w-130, 40, w-38, 140), (w-130, h-140, w-38, h-40))
    if k == 'E': w = 400; return w, r((0, 0, S, h), (0, h-T, w, h), (0, 0, w, T), (0, m, 290, m+T))
    if k == 'F': w = 400; b = .4625*h; return w, r((0, 0, S, h), (0, h-T, w, h), (0, b, 330, b+T))
    if k == 'G': w = 430; t = .09*h; b = .5*h; return w, r((0, 0, S, h), (0, h-T, w, h), (0, 0, w, T), (w-S, h-T-t, w, h), (w-S, 0, w, b), (w-S-76, b-T, w, b))
    if k == 'H': w = 430; return w, r((0, 0, S, h), (w-S, 0, w, h), (0, m, w, m+T))
    if k == 'I': return S, r((0, 0, S, h))
    if k == 'J': w = 400; return w, r((w-S, 0, w, h), (0, 0, w, T), (0, 0, S, .36*h))
    if k == 'K':
        w = 410; a = .135*h; return w, r((0, 0, S, h), (S-4, m, 206, m+T), (178, m-a, 304, m+T+a), (w-S-20, m+T+a-T, w, h), (w-S-20, 0, w, m-a+T))
    if k == 'L': return 400, r((0, 0, S, h), (0, 0, 400, T))
    if k == 'M': w = 540; c = w/2; e = .09*h; g = .17*h; return w, r((0, 0, S, h), (w-S, 0, w, h), (S-4, h-e-g, S+92, h-e), (w-S-92, h-e-g, w-S+4, h-e), (S+64, h-2*e-g, w-S-64, h-2*e), (c-S/2, .36*h, c+S/2, h-2*e-20))
    if k == 'W': w, f = lettre('M', h); return w, [(a, h-d, c, h-b) for a, b, c, d in f]
    if k == 'N': w = 460; t = h-.1*h; q = .336*h; return w, r((0, 0, S, h), (w-S, 0, w, h), (S-4, t-q, S+94, t), (S+78, h/2-q/2, w-S-78, h/2+q/2), (w-S-94, h-t, w-S+4, h-t+q))
    if k == 'O': w = 430; return w, r((0, 0, S, h), (w-S, 0, w, h), (0, 0, w, T), (0, h-T, w, h))
    if k == 'P': w = 420; b = .4*h; return w, r((0, 0, S, h), (0, h-T, w, h), (0, b, w, b+T), (w-S, b, w, h))
    if k == 'Q': w, f = lettre('O', h); return w, f+r((w-S-72, -60, w-S+32, .22*h))
    if k == 'R': w = 430; b = .4125*h; c = .22*h; return w, r((0, 0, S, h), (0, h-T, w-36, h), (w-36-S, b, w-36, h), (0, b, w-36, b+T), (w-S-62, c, w-62, b+4), (w-S, 0, w, c+T-24))
    if k == 'S': w = 420; return w, r((0, 0, w, T), (0, m, w, m+T), (0, h-T, w, h), (0, m, S, h), (w-S, 0, w, m+T))
    if k == 'T': w = 430; return w, r((0, h-T, w, h), (w/2-S/2, 0, w/2+S/2, h))
    if k == 'U': w = 430; return w, r((0, 0, S, h), (w-S, 0, w, h), (0, 0, w, T))
    if k == 'V': w = 430; a, b = .42*h, .17*h; return w, r((0, a, S, h), (w-S, a, w, h), (56, b, 56+S, a+70), (w-56-S, b, w-56, a+70), (124, 0, w-124, b+70))
    if k == 'X': w = 430; a = .73*h; c = h/2; return w, r(*[z for y0, y1, y2, y3 in ((a, h, c+34, a+56), (0, h-a, h-a-56, c-34)) for z in ((0, y0, S, y1), (w-S, y0, w, y1), (54, y2, 54+S, y3), (w-54-S, y2, w-54, y3))], (128, c-84, w-128, c+84))
    if k == 'Y': w = 430; a = .46*h; return w, r((0, a, S, h), (w-S, a, w, h), (0, a, w, a+T), (w/2-S/2, 0, w/2+S/2, a+4))
    if k == 'Z': w = 420; return w, r((0, 0, w, T), (0, h-T, w, h), (308, .62*h, w, h), (206, .44*h, 318, .73*h), (102, .27*h, 214, .55*h), (0, 0, 112, .38*h))
    if k == 'Æ': w = 620; return w, r((0, 0, S, h), (0, h-T, w, h), (262, 0, 262+S, h), (0, m, w-90, m+T), (262, 0, w, T))
    if k == 'Œ': w = 640; return w, r((0, 0, S, h), (0, h-T, w, h), (0, 0, w, T), (282, 0, 282+S, h), (282, m, w-90, m+T))
    if k == 'Ø': w, f = lettre('O', h); return w, f+r((-48, -48, 60, 60), (w-60, h-60, w+48, h+48), (S-8, T-8, S+78, .40*h), (S+56, .32*h, w-S-56, .68*h), (w-S-78, .60*h, w-S+8, h-T+8))
    if k == 'Đ': w, f = lettre('D', h); return w, f+r((-56, m, 216, m+T))
    if k == 'Þ': w = 410; a, b = .22*h, .78*h; return w, r((0, 0, S, h), (0, b-T, w, b), (0, a, w, a+T), (w-S, a, w, b))
    if k == 'Ħ': w, f = lettre('H', h); return w, f+r((-52, .73*h, w+52, .73*h+74))
    if k == 'Ł': w, f = lettre('L', h); return w, f+r((-56, .40*h, 40, .40*h+84), (60, .40*h+44, 196, .40*h+128))
    if k == 'ẞ': w = 430; b = .45*h; return w, r((0, 0, S, h), (0, h-T, w-50, h), (w-50-S, b+30, w-50, h), (S+74, b, w, b+T), (w-S, 0, w, b+T), (S+66, 0, w, T))
    raise KeyError(k)


# ---------- chiffres : tous dans la même boîte
def chiffre(k, h=H):
    w = 400; m = h/2-T/2; r = lambda *a: list(a); base = dict(zip('OSZ', 'OSZ'))
    if k == '0': return w, r((0, 0, S, h), (w-S, 0, w, h), (0, 0, w, T), (0, h-T, w, h), (w/2-34, h/2-84, w/2+34, h/2+84))
    if k == '1': return w, r((w/2-S/2, 0, w/2+S/2, h), (62, h-70-T, w/2, h-70), (50, 0, w-50, T))
    if k == '2': return w, r((0, h-T, w, h), (w-S, m, w, h), (0, m, w, m+T), (0, 0, S, m+T), (0, 0, w, T), (0, h-T-60, S, h))
    if k == '3': return w, r((w-S, 0, w, h), (0, h-T, w, h), (0, 0, w, T), (96, m, w, m+T))
    if k == '4': b = .3*h; return w, r((0, b, S, h), (0, b, w, b+T), (w-S-30, 0, w-30, h))
    if k == '5': b = .44*h; return w, r((0, h-T, w-20, h), (0, b, S, h), (0, b, w-70, b+T), (w-S, 74, w, b+T-74+10), (0, 0, w-70, T), (w-124, 38, w-34, 128), (w-124, b+T-128, w-34, b+T-38), (0, 0, S, T+50))
    if k == '6': return w, r((0, 0, S, h), (0, h-T, w-20, h), (0, 0, w, T), (0, m, w, m+T), (w-S, 0, w, m+T))
    if k == '7': return w, r((0, h-T, w, h), (w-S, .5*h, w, h), (w-S-88, .24*h, w-88, .5*h+76), (w-S-168, 0, w-168, .24*h+76), (0, h-T-60, S, h))
    if k == '8': i = 34; return w, r((i, m, i+S, h), (w-i-S, m, w-i, h), (i, h-T, w-i, h), (0, 0, S, m+T-22), (w-S, 0, w, m+T-22), (0, 0, w, T), (0, m-22, w, m+T-22))
    if k == '9': _, f = chiffre('6', h); return w, [(w-c, h-d, w-a, h-b) for a, b, c, d in f]


# ---------- accents, autour de x = 0 : ceux du haut partent de y = 0, ceux du bas pendent sous y = 0
ACCENTS = {
    'acute': [(-74, 0, 12, 82), (-14, 60, 86, 140)], 'grave': [(-12, 0, 74, 82), (-86, 60, 14, 140)],
    'circumflex': [(-124, 0, -34, 78), (-62, 58, 62, 140), (34, 0, 124, 78)], 'caron': [(-124, 62, -34, 140), (-62, 0, 62, 82), (34, 62, 124, 140)],
    'dieresis': [(-128, 24, -36, 116), (36, 24, 128, 116)], 'dotaccent': [(-48, 22, 48, 118)], 'macron': [(-132, 34, 132, 106)],
    'tilde': [(-146, 0, -80, 100), (-112, 58, 16, 132), (-16, 0, 112, 74), (80, 32, 146, 132)],
    'ring': [(-76, 0, -28, 140), (28, 0, 76, 140), (-76, 0, 76, 44), (-76, 96, 76, 140)], 'breve': [(-116, 44, -40, 140), (40, 44, 116, 140), (-80, 0, 80, 72)],
    'hungarumlaut': [(-140, 0, -66, 80), (-90, 60, -10, 140), (-6, 0, 68, 80), (44, 60, 124, 140)],
    'cedilla': [(-42, -56, 42, 8), (4, -104, 88, -32), (-72, -144, 52, -80)], 'ogonek': [(-20, -80, 70, 8), (6, -144, 120, -64)], 'commaaccent': [(-34, -92, 54, -24), (-66, -144, 14, -72)]}
SOUS = ('cedilla', 'ogonek', 'commaaccent')
HA, YA, Y0, HB = 600, 652, 150, 650    # avec un accent dessus : la lettre fait 600, l'accent part à 652 ; dessous : la lettre part de 150 et fait 650


def accentuee(k, a):
    if a in SOUS: w, f = lettre(k, HB); x = {'ogonek': w-150 if k != 'I' else w/2-30}.get(a, w/2); return w, [(p, q+Y0, u, v+Y0) for p, q, u, v in f]+[(p+x, q+Y0, u+x, v+Y0) for p, q, u, v in ACCENTS[a]]
    if (k, a) == ('L', 'caron'): w, f = lettre('L'); return w, f+[(250, 660, 346, H), (218, 560, 304, 690)]      # le caron du L se pose à droite, comme en slovaque
    w, f = lettre(k, HA); return w, f+[(p+w/2, q+YA, u+w/2, v+YA) for p, q, u, v in ACCENTS[a]]


def bouge(f, dx=0, dy=0, k=1): return [(a*k+dx, b*k+dy, c*k+dx, d*k+dy) for a, b, c, d in f]
def miroir(f, w): return [(w-c, b, w-a, d) for a, b, c, d in f]
def culbute(f, h=H): return [(a, h-d, c, h-b) for a, b, c, d in f]
def cadre(x0, y0, x1, y1, e, f=None): f = f or e; return [(x0, y0, x0+e, y1), (x1-e, y0, x1, y1), (x0, y0, x1, y0+f), (x0, y1-f, x1, y1)]


def signes():
    G = {}; p = lambda n, w, *r: G.__setitem__(n, (w, list(r)))
    P_ = (0, 0, 112, 112); V = [(24, 0, 136, 112), (0, -60, 84, 34)]; hb = 352
    p('period', 112, P_); p('comma', 136, *V); p('colon', 112, P_, (0, 400, 112, 512)); p('semicolon', 136, *V, (24, 400, 136, 512)); p('ellipsis', 440, *[(x, 0, x+104, 104) for x in (0, 168, 336)])
    p('exclam', S, (0, 220, S, H), (0, 0, S, 112)); q = [(0, H-T, 380, H), (0, H-T-64, S, H), (276, 400, 380, H), (138, 400, 380, 400+T), (138, 216, 242, 440), (138, 0, 242, 112)]; p('question', 380, *q)
    p('exclamdown', S, *culbute(G['exclam'][1])); p('questiondown', 380, *miroir(culbute(q), 380))
    ap = [(0, 672, 132, H), (70, 600, 132, 690), (8, 532, 90, 614)]; av = miroir(culbute(ap, 1332), 132)
    p('quotesingle', 100, (0, 530, 100, H)); p('quotedbl', 276, (0, 530, 100, H), (176, 530, 276, H)); p('quoteright', 132, *ap); p('quoteleft', 132, *av); p('quotedblright', 318, *ap, *bouge(ap, 186)); p('quotedblleft', 318, *av, *bouge(av, 186)); p('quotesinglbase', 132, *bouge(ap, 0, -592)); p('quotedblbase', 318, *bouge(ap, 0, -592), *bouge(ap, 186, -592))
    ch = [(0, 344, 112, 456), (78, 424, 182, 540), (78, 260, 182, 376), (150, 508, 254, 620), (150, 180, 254, 292)]
    p('guilsinglleft', 254, *ch); p('guilsinglright', 254, *miroir(ch, 254)); p('guillemotleft', 480, *ch, *bouge(ch, 226)); p('guillemotright', 480, *miroir(ch+bouge(ch, 226), 480))
    lt = [(0, 344, 130, 456), (96, 414, 246, 526), (96, 274, 246, 386), (212, 484, 380, 596), (212, 204, 380, 316)]; p('less', 380, *lt); p('greater', 380, *miroir(lt, 380))
    pa = [(0, 130, S, H-130), (52, 0, 196, 164), (52, H-164, 196, H)]; p('parenleft', 196, *pa); p('parenright', 196, *miroir(pa, 196))
    br = [(0, 0, S-8, H), (0, 0, 206, 90), (0, H-90, 206, H)]; p('bracketleft', 206, *br); p('bracketright', 206, *miroir(br, 206))
    ac = [(84, 0, 180, H), (84, 0, 256, 90), (84, H-90, 256, H), (0, 346, 120, 454)]; p('braceleft', 256, *ac); p('braceright', 256, *miroir(ac, 256))
    p('bar', 92, (0, -44, 92, H+44)); p('brokenbar', 92, (0, -44, 92, 340), (0, 460, 92, H+44)); sl = [(0, -24, 112, 228), (66, 178, 178, 430), (132, 380, 244, 632), (198, 582, 310, 824)]; p('slash', 310, *sl); p('backslash', 310, *miroir(sl, 310))
    p('hyphen', 230, (0, hb, 230, hb+T)); p('endash', 340, (0, hb, 340, hb+T)); p('emdash', 560, (0, hb, 560, hb+T)); p('underscore', 420, (0, -20, 420, 76)); p('minus', 380, (0, hb, 380, hb+T)); p('plus', 380, (0, hb, 380, hb+T), (142, 210, 238, 590))
    p('multiply', 380, (120, 320, 260, 480), (0, 210, 138, 334), (242, 210, 380, 334), (0, 466, 138, 590), (242, 466, 380, 590)); p('divide', 380, (0, hb, 380, hb+T), (136, 174, 244, 282), (136, 518, 244, 626)); p('equal', 380, (0, 236, 380, 332), (0, 468, 380, 564)); p('plusminus', 380, (0, 430, 380, 520), (145, 300, 235, 650), (0, 130, 380, 220)); p('logicalnot', 380, (0, 400, 380, 496), (284, 240, 380, 496))
    p('asciicircum', 330, *bouge(ACCENTS['circumflex'], 165, 590, 1.3)); p('asciitilde', 380, *bouge(ACCENTS['tilde'], 190, 314, 1.3))
    p('asterisk', 320, (122, 480, 198, H), (0, 602, 320, 678), (18, 498, 94, 574), (226, 498, 302, 574), (18, 706, 94, 782), (226, 706, 302, 782))
    p('numbersign', 460, (84, 40, 176, H-40), (284, 40, 376, H-40), (0, 210, 460, 300), (0, 500, 460, 590))
    p('at', 650, *cadre(0, 0, 650, H, 82, 80), *cadre(196, 250, 454, 560, 78, 74), (376, 210, 454, 560), (376, 210, 650, 284)); G['at'] = (650, [r for r in G['at'][1] if r != (568, 0, 650, H)]+[(568, 210, 650, H)])
    p('ampersand', 480, (0, 0, S, H), (0, H-T, 350, H), (0, 0, 420, T), (0, hb, 480, hb+T), (300, 0, 300+S, 570))
    p('section', 370, *cadre(0, 206, 370, 594, 92, 84), (0, 510, 92, H), (0, H-84, 370, H), (278, H-150, 370, H), (278, 0, 370, 290), (0, 0, 370, 84), (0, 0, 92, 150))
    p('paragraph', 420, (0, 420, 236, H), (0, H-88, 420, H), (150, 0, 242, H), (328, 0, 420, H))
    ro = lambda x, y: cadre(x, y, x+230, y+330, 74, 70); p('percent', 640, *ro(0, 470), *bouge(sl, 165), *ro(410, 0)); p('perthousand', 920, *ro(0, 470), *bouge(sl, 165), *ro(410, 0), *ro(690, 0))
    w, f = lettre('S'); p('dollar', w, *f, (w/2-44, -62, w/2+44, 60), (w/2-44, H-60, w/2+44, H+62)); w, f = lettre('C', 640); p('cent', w, *bouge(f, 0, 80), (w/2-44, 0, w/2+44, 140), (w/2-44, 660, w/2+44, H))
    w, f = lettre('C'); p('Euro', w+64, *bouge(f, 64), (0, 262, 340, 342), (0, 458, 340, 538)); w, f = lettre('Y'); p('yen', w, *f, (40, 90, w-40, 160), (40, 226, w-40, 296))
    p('sterling', 420, (70, 0, 70+S, H), (70, H-T, 420, H), (420-S, H-T-76, 420, H), (0, hb-10, 310, hb+T-10), (0, 0, 420, T))
    p('copyright', 650, *cadre(0, 0, 650, H, 74), *bouge(lettre('C')[1], 219, 198, .505)); p('registered', 650, *cadre(0, 0, 650, H, 74), *bouge(lettre('R')[1], 217, 198, .505))
    p('trademark', 610, *bouge(lettre('T')[1], 0, 384, .52), *bouge(lettre('M')[1], 304, 384, .52)); p('degree', 230, *cadre(0, 550, 230, H, 72, 70)); p('dagger', 300, (102, 0, 198, H), (0, 500, 300, 594)); p('daggerdbl', 300, (102, 0, 198, H), (0, 520, 300, 610), (0, 190, 300, 280)); p('bullet', 230, (0, 285, 230, 515)); p('periodcentered', 112, (0, 344, 112, 456))
    p('ordfeminine', 232, *bouge(lettre('A')[1], 0, 384, .52), (0, 260, 224, 324)); p('ordmasculine', 232, *bouge(lettre('O')[1], 0, 384, .52), (0, 260, 224, 324)); w, f = lettre('U'); p('mu', w, *f, (0, -58, S, 20))
    w, f = lettre('N'); p('numero', w+280, *f, *bouge(lettre('O')[1], w+56, 384, .52), (w+56, 250, w+280, 320))
    noms = ('zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'); pt = lambda c, x, y, k=.52: bouge(chiffre(c)[1], x, y, k)
    for i, n in enumerate(noms): p(n, *[chiffre(str(i))[0]], *chiffre(str(i))[1]); p(n+'superior', 208, *pt(str(i), 0, 384)); p(n+'inferior', 208, *pt(str(i), 0, 0))
    for n, a, b in (('onehalf', '1', '2'), ('onequarter', '1', '4'), ('threequarters', '3', '4')): p(n, 640, *pt(a, 0, 384), *bouge(sl, 165), *pt(b, 432, 0))
    for a, n in (('grave', 'grave'), ('acute', 'acute'), ('dieresis', 'dieresis'), ('circumflex', 'circumflex'), ('caron', 'caron'), ('breve', 'breve'), ('dotaccent', 'dotaccent'), ('ring', 'ring'), ('tilde', 'tilde'), ('hungarumlaut', 'hungarumlaut'), ('macron', 'macron')): x = -min(r[0] for r in ACCENTS[a]); p(n+'.seul', x+max(r[2] for r in ACCENTS[a]), *bouge(ACCENTS[a], x, YA))
    for a in ('cedilla', 'ogonek'): x = -min(r[0] for r in ACCENTS[a]); p(a+'.seul', x+max(r[2] for r in ACCENTS[a]), *bouge(ACCENTS[a], x, 100))
    G['allumee'] = (330, []); G['eteinte'] = (330, [])
    return G


def forme(rects): return unary_union([box(*r) for r in rects]).buffer(0) if rects else box(0, 0, 0, 0).buffer(0)
