"""Les outils détachés à gauche des capitales : deux par lettre, cinquante-deux en tout.

Tous suivent le bord gauche de leur lettre à blanc constant (BLANC), et gardent leur silhouette d'outil : burin, compas,
bougie, clé… Le bord droit d'une pièce droite est en B, son bord gauche en A.
"""
import math
from shapely.geometry import Polygon, LineString
from shapely.affinity import translate, scale
from lettres import P, union, boite, S, H, T, K, R, C, GC, WC, D

BLANC, LAME = 19.0, 46.0                 # le papier entre la lettre et son outil ; l'épaisseur d'une lame
B, A = -BLANC, -BLANC - LAME
FENTE = 12.0                             # le plus petit blanc à l'intérieur d'un outil


def los(x, y, a=26.0, b=36.0): return P((x - a, y), (x, y + b), (x + a, y), (x, y - b))
def octo(x, y, r, k=.42):
    c = r * k; return P((x - r, y - c), (x - r, y + c), (x - c, y + r), (x + c, y + r), (x + r, y + c), (x + r, y - c), (x + c, y - r), (x - c, y - r))
def bande(pts, e): return LineString(pts).buffer(e / 2, cap_style=2, join_style=2, mitre_limit=6)
def moins(g, *a): return g.difference(union(*a))
def miroir(g, x): return scale(g, -1, 1, origin=(x, 0))
def halo(L, e=BLANC): return L.buffer(e, join_style=2, mitre_limit=8)
def garde(g, L, mini=400):
    """Ce qui reste d'un outil quand la lettre garde son blanc."""
    d = g.difference(halo(L)); return union(*[q for q in getattr(d, 'geoms', [d]) if q.area > mini])


# ------------------------------------------------ les outils des lettres de LAFLEURSTUDIO, validés sur l'essai
def burin(): return P((B, 560), (A, 640), (A, 444), (-106, 402), (-106, 340), (A, 268), (A, 17), (150, -31), (170, 12), (B, 54))
def crochet(): return P((A, 196), (-42, 256), (B, 170), (B, 712.6), (150, 783.6), (210, 884), (96, 811), (A, 743))
def compas(): return moins(P((76, 802), (A, 661), (A, 512), (-104, 456), (A, 400), (A, 300), (-80, 24), (-76, -18), (-54, 40), (-48, 322), (-42, 356), (-36, 322), (-35, 120), (-26, 64), (B, 120), (B, 642), (100, 761)), los(-60, 456, 17, 25))
def eclair(L):
    f = Polygon(L['F'].exterior); m = dict(join_style=2, mitre_limit=8)
    return f.buffer(BLANC + LAME, **m).difference(f.buffer(BLANC, **m)).intersection(P((-400, 96), (190, 150), (160, 300), (120, 420), (120, 600), (60, 690), (-10, 760), (-400, 640)))
def rateau(): return union(P((A, 64), (B, 18), (B, 642), (48, 709), (24, 750), (A, 661)), *[P((A + 1, y + 34), (-118, y + 2), (-130, y - 44), (A + 1, y - 30)) for y in (590, 396, 202)])
def bougie():
    m = -68; f = moins(P((m - 4, 612), (m + 30, 520), (m + 16, 472), (m - 16, 472), (m - 30, 520)), los(m, 512, 11, 26))
    return union(f, P((m - 24, 414), (m - 4, 432), (m + 24, 452), (m + 24, 104), (m - 24, 104)), boite(m - 6, m + 6, 430, 474), P((-136, 112), (-122, 62), (-28, 62), (B, 112)), P((-102, 66), (-44, 66), (-54, 24), (-92, 24)))
def sablier():
    g, d = -121, B; m = (g + d) / 2; v = P((g + 6, 528), (d - 2, 528), (m + 10, 318), (d - 2, 108), (g + 6, 108), (m - 10, 318))
    v = moins(v, P((m - 26, 142), (m + 26, 142), (m, 232)), P((m - 26, 494), (m + 26, 494), (m + 20, 470), (m - 20, 470)))      # le sable est en bas
    return union(v, P((g - 12, 524), (d, 524), (d, 590), (-60, 578), (g - 2, 566)), P((g - 2, 60), (d, 44), (d, 112), (g - 12, 112)))
def cle():
    a = moins(P((B, 560), (-74, 606), (-130, 548), (-130, 496), (-74, 438), (B, 484)), P((-44, 544), (-74, 570), (-102, 538), (-102, 506), (-74, 474), (-44, 500)))
    return union(a, P((-54, 466), (B, 484), (B, 8), (-54, 46)), *[P((-53, y), (-112, y - 13), (-112, y + 31), (-53, y + 44)) for y in (74, 146)])
def pied_s(): return translate(P((-10.7, 192.9), (-93.7, 18.2), (100, -24.8), (120, 17.9), (-27.5, 50.6), (24.1, 159)), -.5, -.8)
def rivet(): return union(P((76, 802), (A, 661), (A, 430), (B, 384), (B, 642), (100, 761)), P((-46, 336), (-20, 292), (-46, 248), (-72, 292)), pied_s())
def equerre(): return moins(P((12.5, 708), (-28.7, 611), (124, 611), (124, 40), (78, 96), (78, 565), (-98, 565), (-19.8, 750)), *[boite(60, 78 + (24 if i % 2 == 0 else 13), 150 + 44 * i, 162 + 44 * i) for i in range(9)])
def lime():
    e = -77; return moins(P((e, 124), (-54, 96), (-54, 30), (-38, -8), (B, 24), (B, 560), (e, 606)), *[P((e - 9, y - 6), (-36, y + 36), (-36, y + 53), (e - 9, y + 13)) for y in (150 + i * 58 for i in range(7))])
def scie():
    p = [(B, 14), (B, 560), (-50, 590)]
    for i in range(9): y = 560 - i * 54; p += [(-50, y), (-84, y - 48.6)]
    return P(*p, (-50, 560 - 9 * 54), (-50, 40))
def lune(L, n='O'):
    f = Polygon(L[n].exterior).buffer(BLANC, join_style=2, mitre_limit=8)
    return translate(f, -52, 0).difference(f).intersection(boite(-400, 100, -100, 900))


# ------------------------------------------------ les autres
def poincon(y0=30, y1=596): return P((B, y1), (-84, y1 + 16), (-96, y1 - 24), (-70, y1 - 58), (-70, y0 + 150), (-46, y0), (-34, y0), (B, y0 + 60))
def triboulet(y0=40, y1=580): return moins(P((B, y1), (-38, y1 + 16), (-104, y0 + 70), (-104, y0 + 26), (B, y0)), *[P((-140, y - 4), (-38, y + 14), (-38, y + 14 + FENTE), (-140, y - 4 + FENTE)) for y in (150, 226, 302, 378)])
def archet(y0=70, y1=640):
    m = (y0 + y1) / 2
    return moins(P((B, y1), (-60, y1 + 12), (-130, m + 130), (-130, m - 130), (-60, y0 - 12), (B, y0)), P((-37, y1 - 40), (-52, y1 - 36), (-98, m + 116), (-98, m - 116), (-52, y0 + 36), (-37, y0 + 40)))
def tournevis(y0=20, y1=640):
    m = moins(P((B, y1), (-76, y1 + 14), (-102, y1 - 22), (-102, y1 - 206), (-80, y1 - 236), (B, y1 - 236)), boite(-80, -80 + FENTE, y1 - 186, y1 - 44), boite(-52, -52 + FENTE, y1 - 186, y1 - 44))
    return union(m, boite(-52, B, y0 + 90, y1 - 230), P((-52, y0 + 96), (-78, y0 + 40), (-78, y0), (B, y0), (B, y0 + 96)))
def brucelles(y0=10, y1=560):
    return moins(P((B, y0), (B, y1), (-46, y1 + 40), (-76, y1), (-104, 330), (-100, 230), (-46, y0 - 16)), P((-39, y1 - 64), (-57, y1 - 64), (-81, 326), (-78, 238), (-51, y0 + 98), (-39, y0 + 98)))
def peigne(y0=52, y1=600):
    n = int((y1 - y0 - 18) / 32); g = [P((-48, y0 + 14), (B, y0), (B, y1), (-48, y1 + 14))]
    for i in range(n + 1):
        y = y0 + 14 + i * (y1 - y0 - 18) / n; l = 62 - abs(i - n / 2) / (n / 2) * 38; g.append(boite(-48 - l, -46, y, y + 18))
    return union(*g)
def plomb(L):
    """Le fil à plomb du F : il pend sous le bout de la barre, à côté du fût ; une lame suit le haut."""
    f = halo(L['F'], BLANC + 40).difference(halo(L['F'])).intersection(P((-60, 470), (110, 440), (110, 600), (60, 690), (-10, 760), (-400, 660), (-400, 530)))
    return union(P((18, 268), (18, 176), (39, 176), (39, 268)), moins(P((6, 184), (51, 184), (72, 138), (28.5, 36), (-15, 138)), los(28.5, 134, 15, 22)), f)
def vis(y0=30, y1=642):
    p = [(B, y0 + 20), (B, y1), (-46, y1 + 8), (-46, y1 - 24), (-46 - FENTE - 2, y1 - 24), (-46 - FENTE - 2, y1 + 12), (-112, y1 - 8), (-112, y1 - 40), (-76, y1 - 78)]
    y = y1 - 96
    while y > y0 + 80: p += [(-54, y), (-92, y - 20), (-92, y - 30)]; y -= 50
    return P(*p, (-54, y), (-54, y0 + 50), (-34, y0 - 10))
def ressort(y0=30, y1=634):
    n = 9; h = (y1 - y0 - 76) / n; p = [(-30, y1), (-30, y1 - 38)] + [((-98 if i % 2 else -34), y1 - 38 - h * (i + .5)) for i in range(n)] + [(-30, y0 + 38), (-30, y0)]
    return bande(p, 22).intersection(boite(-200, B, -100, 900))
def echelle(y0=20, y1=650): return union(P((-38, y0 + 8), (B, y0), (B, y1 + 8), (-38, y1)), P((-110, y0 + 32), (-91, y0 + 24), (-91, y1 - 16), (-110, y1 - 24)), *[boite(-100, -30, y, y + 19) for y in (y0 + 60 + i * 78 for i in range(int((y1 - y0 - 80) / 78) + 1))])
def cremaillere(y0=30, y1=650):
    p = [(B, y0), (B, y1 + 10), (-56, y1 - 6)]; n = round((y1 - y0) / 62); h = (y1 - y0 - 60) / n
    for i in range(n): y = y1 - 24 - i * h; p += [(-56, y), (-94, y - 6), (-94, y - h * .5 - 4), (-56, y - h * .5 + 2)]
    return P(*p, (-56, y0 + 18))
def aiguille(y0=10, y1=590):
    x = -62; return moins(union(P((x - 9, y0 + 60), (x + 9, y0 + 60), (x + 9, y1 - 60), (x, y1 + 30), (x - 9, y1 - 60)), los(x, 420, 43, 74), P((x - 9, y0 + 100), (x - 24, y0 + 60), (x - 24, y0), (x + 24, y0), (x + 24, y0 + 60), (x + 9, y0 + 100))), los(x, 420, 22, 40))
def chaine():
    """La chaîne du J : cinq maillons, pendus sous la barre, dans le creux de la lettre."""
    x = 172; p = 93; return moins(union(*[los(x, 510 - i * p, 43, 58) for i in range(5)], boite(x - 10, x + 10, 556, 597)), *[los(x, 510 - i * p, 22, 30) for i in range(5)])
def balancier():
    """Le balancier du J : une tige, une lentille."""
    x = 157; return moins(union(boite(x - 10, x + 10, 190, 597), octo(x, 166, 58), P((x - 30, 597), (x + 30, 597), (x + 20, 566), (x - 20, 566)), P((x - 10, 112), (x + 10, 112), (x, 62))), octo(x, 166, 30))
def tenaille(y0=20, y1=690):
    x = -72; m = 398
    d = P((x + 7, y1 - 6), (x + 7, y1 - 58), (x + 27, y1 - 96), (x + 27, y1 - 190), (x - 4, m + 30), (x - 4, m - 30), (x + 10, m - 36), (x + 30, y0 + 10), (x + 53, y0), (x + 40, m - 10), (x + 30, m + 32), (x + 53, y1 - 200), (x + 53, y1 - 84))
    return moins(union(d, miroir(d, x)), los(x, m, 13, 18))
def fleche(y0=20, y1=700):
    x = -66; g = [P((x - 11, y0 + 24), (x + 11, y0 + 24), (x + 11, y1 - 90), (x - 11, y1 - 90)), P((x, y1), (x + 47, y1 - 126), (x + 11, y1 - 104), (x + 11, y1 - 90), (x - 11, y1 - 90), (x - 11, y1 - 104), (x - 47, y1 - 126))]
    for i in range(4):
        y = y0 + i * 42; a = P((x + 1, y + 44), (x + 47, y + 22), (x + 47, y), (x + 1, y + 20)); g += [a, miroir(a, x)]
    return union(*g)
def ancre(y0=0, y1=588):
    x = -80; d = P((x - 1, y0), (x + 34, y0 + 32), (x + 56, y0 + 88), (x + 61, y0 + 150), (x + 36, y0 + 118), (x + 30, y0 + 78), (x + 11, y0 + 56), (x + 11, y1 - 96), (x - 1, y1 - 96))
    return moins(union(d, miroir(d, x), octo(x, y1 - 58, 44), P((x - 50, y1 - 150), (x + 50, y1 - 150), (x + 58, y1 - 128), (x - 42, y1 - 128))), octo(x, y1 - 58, 22))
def fraise(y0=20, y1=600):
    return moins(union(P((B, y1), (-60, y1 - 4), (-88, y1 - 60), (-88, y1 - 150), (-60, y1 - 206), (B, y1 - 212)), P((-52, y0 + 22), (B, y0), (B, y1 - 200), (-52, y1 - 200))),
                 *[P((-120, y), (-38, y + 40), (-38, y + 40 + FENTE + 2), (-120, y + FENTE + 2)) for y in (y1 - 208, y1 - 168, y1 - 128, y1 - 88)])
def niveau(y0=40, y1=590):
    return moins(P((-84, y0 + 14), (B, y0), (B, y1), (-84, y1 + 14)), boite(-64, -39, 236, 292), boite(-64, -39, 308, 344), boite(-64, -39, 360, 416), octo(-51.5, 510, 16), octo(-51.5, 122, 16))
def ciseau(y0=20, y1=596):
    return union(P((B, y1), (-60, y1 + 18), (-84, y1 - 14), (-84, y1 - 170), (-66, y1 - 200), (B, y1 - 200)), P((-54, y1 - 200 - FENTE), (B, y1 - 200 - FENTE), (B, y0 + 40), (-100, y0), (-100, y0 + 118), (-54, y0 + 190)))
def loupe(y0=26):
    x = -82; return union(moins(union(octo(x, 520, 63), P((-60, 470), (B, 500), (B, 286), (-60, 286))), octo(x, 520, 38)), P((-68, 286 - FENTE), (B, 286 - FENTE), (B, y0), (-68, y0 + 26)))
def bigorne():
    return P((B, 560), (-86, 560), (-158, 580), (-96, 506), (-66, 482), (-56, 420), (-56, 330), (-98, 276), (-98, 214), (-76, 214), (-60, 236), (-40, 236), (B, 212))
def chalumeau(y0=200, y1=590):
    return union(P((-46, y1 + 14), (B, y1), (B, y0 + 88), (-74, y0 + 30), (-92, y0 + 49), (-46, y0 + 98)), P((-100, 470), (-100, 432), (-76, 402), (-44, 402), (-44, 500), (-76, 500)), P((-112, y0 + 40), (-88, y0 - 2), (-116, y0 - 34), (-140, y0 - 14)))
def soleil(y=330):
    g = [P((B, y + 80), (-62, y + 58), (-80, y + 24), (-80, y - 24), (-62, y - 58), (B, y - 80))]
    for a in (102, 129, 154, 180, 206, 231, 258):
        r = math.radians(a); u, v = math.cos(r), math.sin(r); e = 1.3 if a in (102, 258) else 1.12 if a in (129, 231) else 1.0
        q = lambda d, w: (B + 4 + u * d - v * w, y + v * d * e + u * w); g.append(P(q(94, -15), q(94, 15), q(152, 6), q(152, -6)))
    return union(*g).intersection(boite(-300, B, -100, 900))
def cadran(y0=70, y1=600):
    n = 15; h = (y1 - y0) / (n - 1); return union(*[P((B - (72 if i % 7 == 0 else 32), y0 + i * h), (B, y0 + i * h - 6), (B, y0 + i * h + 12), (B - (72 if i % 7 == 0 else 32), y0 + i * h + 18)) for i in range(n)])
def rochet(y=330):
    """La roue à rochet : une demi-roue aux dents penchées, son cliquet au-dessus, son ressort dessous."""
    p = [(B, y + 118)]; n = 6
    for i in range(n):
        a0, a1 = math.radians(98 + i * 28), math.radians(98 + (i + 1) * 28 - 5); q = lambda a, r: (min(B, B + math.cos(a) * r), y + math.sin(a) * r * 1.16); p += [q(a0, 106), q(a1, 74)]
    r = moins(P(*p, (B, y - 100)), los(-54, y, 19, 27))
    return union(r, P((B, 598), (-62, 614), (-92, 566), (-70, 476), (-46, 494), (-56, 552), (B, 542)), P((B, 206), (-46, 196), (-62, 60), (-40, 16), (B, 44)))
def spiral():
    p = [(-28, 206), (-28, 640)]; x0, x1, y0, y1 = -124, -28, 372, 640; pas = 29
    c = [(-28.5, 560), (-28.5, 372)]
    q = [(-28.5, 250), (-28.5, 634), (-126, 634 - 22), (-126, 380), (-58, 366), (-58, 584), (-96, 575), (-96, 420), (-88, 418)]
    return union(bande(q, 19).intersection(boite(-300, B, 200, 700)), pied_s())
def trebuchet():
    """La balance du T : le plateau pend sous la barre, à gauche du fût."""
    x = 52; return union(P((x - 72, 592), (x + 72, 592), (x + 72, 573), (x - 72, 573)), P((x - 10, 580), (x + 10, 580), (x + 10, 520), (x - 10, 520)), moins(P((x - 10, 548), (x + 10, 548), (x + 72, 250), (x + 44, 190), (x - 44, 190), (x - 72, 250)), P((x, 480), (x + 44, 266), (x - 44, 266))))
def echoppe():
    """L'outil qui donne son nom à la police : un manche en poire, une virole, une lame plate."""
    return union(P((B, 590), (-52, 614), (-84, 580), (-96, 504), (-84, 432), (-58, 392), (B, 392)), P((-64, 380), (B, 380), (B, 350), (-64, 350)), P((-48, 338), (B, 338), (B, 20), (-90, 64), (-90, 104), (-48, 196)))
def pinceau():
    m = -55; return union(P((m - 10, 598), (m + 6, 614), (m + 16, 590), (m + 24, 236), (m - 24, 236)), P((m - 25, 224), (m + 25, 224), (m + 27, 176), (m - 27, 176)), P((m - 28, 164), (m + 28, 164), (m + 36, 112), (m + 10, 46), (m - 22, 4), (m - 20, 48), (m - 36, 112)))
def brunissoir(y0=24, y1=592): return P((B, y0), (B, y1), (-42, y1 + 26), (-60, y1 - 60), (-98, 420), (-98, 340), (-58, 206), (-58, y0 + 60), (-40, y0 + 10))
def serrejoint():
    """Il tient une pierre."""
    c = P((B, 150), (B, 590), (-60, 606), (-140, 582), (-128, 536), (-56, 548), (-56, 196), (-140, 196), (-128, 150))
    return union(c, P((-114, 30), (-88, 30), (-88, 372), (-114, 372)), P((-128, 366), (-74, 366), (-74, 392), (-128, 392)), P((-144, 20), (-58, 38), (-58, 62), (-144, 44)), los(-101, 464, 27, 52))
def ressortplat(L):
    """La lame du X : elle suit les deux jambes et casse au milieu."""
    f = Polygon(L['X'].exterior); m = dict(join_style=2, mitre_limit=8)
    return f.buffer(BLANC + LAME, **m).difference(f.buffer(BLANC, **m)).intersection(P((-300, 120), (0, 120), (140, 260), (140, 480), (-10, 660), (-300, 660)))
def diamants(): return union(los(54, 374, 62, 88), los(2, 236, 28, 40), los(2, 512, 28, 40)).difference(los(54, 374, 27, 39))
def calibre(y0=40, y1=590):
    return moins(union(P((-54, y0 + 20), (B, y0), (B, y1), (-54, y1 + 14)), P((-50, y1 + 13), (-132, y1 - 6), (-132, y1 - 26), (-50, y1 - 62)), P((-50, 420), (-132, 402), (-132, 382), (-50, 338), (-68, 338), (-68, 300), (-50, 300))),
                 *[boite(-80, -38 if i % 2 else -46, y0 + 60 + i * 30, y0 + 60 + i * 30 + FENTE) for i in range(7)])
def cisaille(y0=20, y1=600):
    x = -76; d = P((x - 40, y1), (x - 22, y1 - 40), (x + 22, 330), (x + 30, 200), (x + 8, 200), (x - 4, 320), (x - 46, y1 - 60)); a = moins(P((x + 6, 206), (x + 34, 206), (x + 57, 160), (x + 57, 70), (x + 34, y0), (x + 8, y0 + 30), (x + 8, 160)), P((x + 26, 176), (x + 38, 150), (x + 38, 80), (x + 27, 62)))
    return union(d, miroir(d, x), a, miroir(a, x))
def metre(y0=60, y1=596):
    n = 6; h = (y1 - y0) / n; return translate(bande([((-112 if i % 2 else -38), y1 - i * h) for i in range(n + 1)], 30).intersection(boite(-300, 0, y0, y1)), 0, 0)
def escalier(L):
    """L'escalier du Z : il monte le long de la diagonale."""
    p = [(300, 146), (-40, 146)]; n = 5
    for i in range(n): x = -40 + i * 30; y = 146 + i * 86; p += [(x, y), (x, y + 86)]
    return garde(P(*p, (300, 146 + n * 86)).buffer(0), L['Z'], 2000).intersection(P((-100, 100), (150, 100), (260, 640), (-100, 640)))
def foret(y0=0, y1=640):
    g = P((B, y1), (-72, y1 + 14), (-72, y1 - 130), (-86, y1 - 150), (-86, y0 + 70), (-52, y0), (B, y0 + 60))
    return moins(g, *[P((-120, y + 60), (-56, y + 8), (-40, y + 8), (-40, y + 24), (-120, y + 84)) for y in range(int(y0 + 90), int(y1 - 210), 78)], *[P((-10, y + 6), (-32, y + 24), (-32, y + 40), (-10, y + 34)) for y in ()])


NOMS = {'A': ('compas', 'foret'), 'B': ('poinçon', 'triboulet'), 'C': ('archet', 'tournevis'), 'D': ('lime', 'brucelles'), 'E': ('râteau', 'peigne'), 'F': ('éclair', 'fil à plomb'), 'G': ('vis', 'ressort'),
        'H': ('échelle', 'crémaillère'), 'I': ('scie', 'aiguille'), 'J': ('chaîne', 'balancier'), 'K': ('tenaille', 'flèche'), 'L': ('burin', 'crochet'), 'M': ('ancre', 'fraise'), 'N': ('niveau', 'ciseau'),
        'O': ('lune', 'loupe'), 'P': ('bigorne', 'chalumeau'), 'Q': ('soleil', 'cadran'), 'R': ('clé', 'roue à rochet'), 'S': ('rivet', 'spiral'), 'T': ('équerre', 'trébuchet'), 'U': ('bougie', 'sablier'),
        'V': ('échoppe', 'pinceau'), 'W': ('brunissoir', 'serre-joint'), 'X': ('lame de ressort', 'diamants'), 'Y': ('calibre', 'cisaille'), 'Z': ('mètre pliant', 'escalier')}
DE = {'AE': 'A', 'OE': 'O', 'Oslash': 'O', 'Eth': 'D', 'Thorn': 'B', 'Lslash': 'L', 'Hbar': 'H', 'uni1E9E': 'G'}      # les autres capitales empruntent les outils d'une lettre au même bord


def outils(L):
    """Lettre -> (premier outil, second outil). L : les lettres, sans outil."""
    F = {'A': (compas(), foret()), 'B': (poincon(), triboulet()), 'C': (archet(), tournevis()), 'D': (lime(), brucelles()), 'E': (rateau(), peigne()), 'F': (eclair(L), plomb(L)), 'G': (vis(), ressort()), 'H': (echelle(), cremaillere()),
         'I': (scie(), aiguille()), 'J': (chaine(), balancier()), 'K': (tenaille(), fleche()), 'L': (burin(), crochet()), 'M': (ancre(), fraise()), 'N': (niveau(), ciseau()), 'O': (lune(L), loupe()), 'P': (bigorne(), chalumeau()),
         'Q': (soleil(), cadran()), 'R': (cle(), rochet()), 'S': (rivet(), spiral()), 'T': (equerre(), trebuchet()), 'U': (bougie(), sablier()), 'V': (echoppe(), pinceau()), 'W': (brunissoir(), serrejoint()), 'X': (ressortplat(L), diamants()),
         'Y': (calibre(), cisaille()), 'Z': (metre(), escalier(L))}
    for n, l in DE.items(): F[n] = tuple(garde(o, L[n], 1500) for o in F[l])
    # celles qui ont une barre à gauche : des outils plus courts, qui s'arrêtent avant
    F['OE'] = (lune(L, 'OE'), F['OE'][1]); F['Hbar'] = (echelle(20, 530), cremaillere(30, 520)); F['Eth'] = (F['Eth'][0], union(poincon(24, 292), los(-52, 526, 30, 52)))
    for n, i in (('Y', 1), ('Z', 0)):                            # calés sur le blanc, au millième
        o = list(F[n]); o[i] = translate(o[i], L[n].distance(o[i]) - BLANC, 0); F[n] = tuple(o)
    return F
