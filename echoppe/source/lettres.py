"""Les lettres d'Échoppe : une gothique de tôle découpée. Aucune courbe, un seul trait, tous les bouts coupés en biais.

Chaque lettre est une liste de morceaux, réunis en une seule forme par union(). Unités : 1000 par cadratin.
"""
from shapely.geometry import Polygon
from shapely.affinity import translate, rotate, scale
from shapely.ops import unary_union

S, T = 114.0, 112.0                       # l'épaisseur des fûts, celle des traits couchés
X, H, D = 640.0, 748.0, -124.0            # hauteur des minuscules, des hautes, profondeur des descentes
K = .222                                  # la pente du toit et du sol : tout descend vers la droite
R = .42                                   # la pente d'un sommet en biseau
C = .42                                   # l'inclinaison d'une coupe
G, GC = 104.0, 118.0                      # le creux des minuscules, celui des capitales
W, W2, WC = 334.0, 2 * S + 104, 2 * S + 118
QW, QH = 58.0, 104.0                      # l'angle coupé en bas à droite
PIED = 78.0                               # de combien un pied dépasse son fût


def P(*p): return Polygon(p)
def union(*a): return unary_union([p.buffer(0) for p in a])
def toit(x, y=X): return y - K * (x - S)
def boite(x0, x1, y0, y1): return P((x0, y0), (x1, y0), (x1, y1), (x0, y1))
def fut(x, y0, y1, s=S): return boite(x, x + s, y0, y1)
def biais(x, y1, y0=110.0, s=S): return P((x, y0), (x + s, y0), (x + s, y1), (x, y1 - R * s))
def pointe(x, y0, y1, s=S): return P((x, y0), (x + s, y0 + R * s), (x + s, y1), (x, y1))


def sol(x0, xe, y=0.0):
    """Le pied : il file à droite en descendant et finit par une coupe."""
    b = lambda x: y + K * (xe - x)
    return P((x0, b(x0)), (xe, y), (xe + C * T, b(xe + C * T) + T), (x0, b(x0) + T))


def bout(x1): return x1 + PIED - C * T                           # où finit le pied d'un fût dont le bord droit est x1


def fanion(x0, y=X, s=S):
    """L'attaque en pointe des r, n, m, i, p, P, N, R."""
    return P((x0 - 34, y - 92), (x0 + .36 * s, y), (x0 + s, y - .62 * s), (x0 + s, y - 280), (x0, y - 280), (x0, y - T - 6))


def pan(x0, x1, y=X):
    """Le deuxième pan du toit, après l'encoche."""
    e = y - K * (x1 - x0 - 24)
    return P((x0 - 8, y - .62 * S), (x0 + 24, y), (x1, e), (x1, e - T - 8), (x0, y - T - 2))


def pique(x0, y=X, y0=110.0):
    """Le fût de droite des v, w, y : une pointe vers la gauche."""
    return P((x0 - 40, y - 66), (x0 + .36 * S, y), (x0 + S, y - .55 * S), (x0 + S, y0), (x0, y0), (x0, y - T))


def arc(xe, y=X, bas=110.0):
    """Le dos et la coiffe des c, C, E : l'angle coupé, puis un drapeau."""
    e = y - K * (xe - S)
    return P((0, y - S), (S, y), (xe, e), (xe - C * T * .9, e - T), (S, y - T - 4), (S, bas), (0, bas))


def dehors(w=W, y=X): return P((0, y - S), (S, y), (w, toit(w, y)), (w, QH), (w - QW, 0), (0, K * (w - QW)))
def creux(w=W, y=X, x0=S): return P((x0, toit(x0, y) - T), (w - S, toit(w - S, y) - T), (w - S, K * (S - QW) + T), (x0, K * (w - QW - x0) + T))


CRAN = 64.0                               # le petit cran entre la panse et le pied des a, d, u (il est sur l'enseigne)
def assise(w, xg=0.0):
    """Le dessous d'une panse qui porte un pied, de droite à gauche : la coupe du pied, le cran, le bas de la panse."""
    xf = bout(w); b = lambda x: K * (xf - x); xb = w - CRAN; h = b(xb) / (1 + K * C)
    return [(w, b(w) + T), (xf + C * T, b(xf + C * T) + T), (xf, 0), (xb + C * h, h), (xb, 0), (xg, K * (xb - xg))]
def dessus(w, x): return K * (w - CRAN - x) + T                  # le fond du creux, au-dessus de cette assise


def barre(y=484.0): return P((-62, y), (S, y), (S + 50, y + 104), (S, y + 104), (0, y + 128))
def trav(x0, x1, y0, h=84.0): return P((x0, y0), (x1, y0), (x1 + C * h, y0 + h), (x0 + C * h, y0 + h))      # une barre droite, coupée aux deux bouts


def biffe(w, h, t=64.0, e=60.0):
    """La barre des ø, Ø : son bord gauche part exactement de l'angle du bas."""
    yc = K * (w - QW); b = (w + t - e) * (-64 - yc) / (h + 48 - yc)
    return P((b, -64), (b + e, -64), (w + t, h + 48), (w + t - e, h + 48))


def minuscules():
    L = {}
    sg = S + G
    L['a'] = P((0, X - S), (S, X), (W2, toit(W2)), *assise(W2)).difference(P((S, X - T), (sg, toit(sg) - T), (sg, dessus(W2, sg)), (S, dessus(W2, S))))
    w = 326.0; hb = X - 14; bq = 98.0
    L['b'] = union(biais(0, H), P((0, 42), (w - bq, 0), (w, QH), (w, hb - 26), (w - S, hb), (S - 4, hb - 96), (0, hb - 200))).difference(
        P((S, 484), (S + 64, 524), (w - S, 514), (w - S, K * (S - QW) + T), (S, K * (w - QW - S) + T)))
    L['c'] = union(arc(280), sol(0, 230))
    L['d'] = P((0, X - S), (S, X), (sg, toit(sg)), (sg, H + 8 - R * S), (W2, H + 8), *assise(W2)).difference(P((S, X - T), (sg, toit(sg) - T), (sg, dessus(W2, sg)), (S, dessus(W2, S))))
    L['e'] = union(P((0, X - S), (S, X), (W, toit(W)), (W, 268), (S, 192), (S, 100), (0, 100)), sol(0, W - 66)).difference(P((S, X - T), (W - S, toit(W - S) - T), (W - S, 278), (S, 236)))
    L['f'] = union(P((0, X + 6), (S * .95, H - 8), (S * .95 + 186, H - 62), (S * .95 + 128, H - 152), (S, H - 120), (S, 300), (0, 300)), pointe(0, D + 6, 360), barre())
    bas = lambda x: K * (W2 - S * .5 - x)
    trou = P((S, X - T), (sg, toit(sg) - T), (sg, bas(sg) + T), (S, bas(S) + T))
    L['g'] = P((0, X - S), (S, X), (W2, toit(W2)), (W2, D + 80), (W2 - 40, D), (sg - 44, D + 34), (sg + 4, bas(sg + 4)), (0, bas(0))).difference(trou)
    L['q'] = P((0, X - S), (S, X), (W2, toit(W2)), (W2, D + R * S), (sg, D), (sg, bas(sg)), (0, bas(0))).difference(trou)
    L['h'] = union(biais(0, H, 0), P((S - 4, X - 88), (S + 40, X - 8), (W2, X - 8 - K * (W2 - S - 40)), (W2, 110), (sg, 110), (sg, X - T - 24), (S - 4, X - T - 8)), sol(sg, bout(W2)))
    L['dotlessi'] = union(fanion(0), fut(0, 110, X - T), sol(0, bout(S)))
    POINT = P((8, 706), (88, 684), (124, 772), (44, 794))
    L['i'] = union(L['dotlessi'], POINT)
    L['uni0237'] = union(fanion(0), P((0, X - T), (S, X - T), (S, -14), (S - 60, D), (-126, D + 40), (-86, D + 138), (0, D + 122)))
    L['j'] = union(L['uni0237'], POINT)
    ax, aw = sg - 20, S * .9
    L['k'] = union(biais(0, H, 0), P((S - 4, X - T - 34), (S + 40, X - 8), (ax + aw + 34, X - 10 - K * (ax + aw - S)), (ax + aw, X - 96 - K * (ax + aw - S)), (ax + aw, 404), (ax + aw - 44, 346), (ax + aw + 6, 288),
                                    (ax + aw + 6, 110), (ax + 6, 110), (ax + 6, 262), (S - 4, 248), (S - 4, 352), (ax, 372), (ax, X - T - 40), (S - 4, X - T - 62)), sol(ax + 6, bout(ax + 6 + aw)))
    L['l'] = union(biais(0, H), sol(0, 176))
    w3 = 3 * S + 2 * G
    L['m'] = union(fanion(0), fut(0, 0, X - T), pan(S, W2), fut(sg, 0, X - T - 20), P((W2 - 30, X - T), (W2 - 30, toit(W2 - 30) - 6), (W2, toit(W2) + 4), (W2 + 30, X - T)), pan(W2 - 4.5, w3), fut(W2 + G, 110, X - T - 20), sol(W2 + G, bout(w3)))
    L['n'] = union(fanion(0), fut(0, 0, X - T), pan(S, W2), fut(sg, 110, X - T - 10), sol(sg, bout(W2)))
    L['o'] = dehors().difference(creux())
    L['p'] = union(fanion(0), pointe(0, D - 6, X - T), pan(S, W2), P((-50, 66), (sg + 4, 0), (W2, 58), (W2, X - T - 10), (sg, X - T - 10), (sg, T + 2), (S, T + 14), (0, 176)))
    L['r'] = union(fanion(0), pan(S, W), fut(0, 110, X - T), P((W - S, X - T), (W, X - T), (W, 212 + R * S), (W - S, 212)), sol(0, W - 82))
    ed, eb = lambda x: 281 - .2 * (x - S), lambda x: 253 - .19 * x                     # l'épine du s, dessus et dessous
    pb = lambda x, w: K * (w - QW - x)
    L['s'] = union(P((0, X - S), (S, X), (W, toit(W)), (W, toit(W) - T), (W - S, toit(W - S) - T), (S, X - T), (S, ed(S)), (W, ed(W)), (W, QH), (W - QW, 0), (0, pb(0, W)), (C * T, pb(C * T, W) + T), (W - S, pb(W - S, W) + T), (W - S, eb(W - S)), (0, eb(0))),
                   P((W - S, X - T - 10), (W, X - T - 10), (W, 306 + R * S), (W - S, 306)))
    L['t'] = union(P((0, 110), (S, 110), (S, 716), (0, 672)), barre(), sol(0, bout(S)))
    L['u'] = P((-34, X - 74), (6, X - 6), (S, X - 22), (S, dessus(W2, S)), (sg, dessus(W2, sg)), (sg, X - .7 * S), (W2, X), *assise(W2), (0, X - T))
    L['v'] = union(fanion(0), P((0, X - T), (S, X - T), (S, K * (W2 - QW - S) + T), (sg, K * (S - QW) + T), (W2, T), (W2, QH), (W2 - QW, 0), (0, K * (W2 - QW))), pique(sg))
    b1 = lambda x: K * (w3 - 40 - x)
    L['w'] = union(fanion(0), fut(0, 100, X - T), P((0, K * (W2 + 6)), (W2 + 6, 0), (W2 + 6, 140), (sg, dessus(W2, sg)), (S, dessus(W2, S)), (0, 240)), pique(sg, y0=60),
                   pique(W2 + G, y0=60), P((W2 - 4, b1(W2 - 4)), (w3 - 40, 0), (w3, 60), (w3, 140), (W2 + G, b1(W2 + G) + T), (W2 - 4, b1(W2 - 4) + T)))
    xx = W2 + 20; d1, d2 = S + 12, S + 4
    L['x'] = union(P((0, X), (d1, X - K * d1), (xx, 0), (xx - d1, K * d1)), P((xx - d2, X - R * S), (xx, X), (d2, R * S), (0, 0)))
    L['y'] = union(fanion(0), fut(0, 100, X - T), P((0, bas(0)), (sg + 2, bas(sg + 2)), (sg + 2, bas(sg + 2) + T), (S, bas(S) + T), (0, 240)), pique(sg, y0=-10), P((sg, 40), (W2, 40), (W2, -10), (W2 - 60, D), (S - 20, D + 46), (S + 18, D + 130), (sg, D + 110)))
    L['z'] = P((0, X - 104), (38, X), (276, X - K * 238), (128, 356), (284, 262), (284, -20), (244, D), (0, D + 44), (40, D + 142), (170, D + 118), (170, 232), (20, 318), (148, X - T - 22))
    zw = 296.0; L['z.ss04'] = P((-2, X - T), (44, X), (zw, X), (zw, X - 92), (150, T + 34), (zw + 22, T - 6), (zw - 22, 0), (0, 66), (0, 178), (34, 170), (zw - S - 26, X - T))      # le z des latins
    # ------------------------------ les autres
    ep = lambda n, x: translate(L[n], x, 0)
    L['longs'] = union(P((0, X + 6), (S * .95, H + 2), (S + 110, H - 24), (S + 64, H - 122), (S, H - 108), (S, 300), (0, 300)), pointe(0, D + 6, 360))
    wz = 352.0
    L['germandbls'] = union(pointe(0, D + 6, 360), P((0, 300), (0, X + 6), (S * .95, H + 2), (wz - 14, H - 48), (wz - 14, 470), (wz - 76, 404), (wz, 330), (wz, 92), (wz - 62, 0), (S + 34, 34), (S + 76, 136), (wz - S, 116),
                                                       (wz - S, 282), (wz - S - 62, 348), (wz - S - 62, 424), (wz - 14 - S, 470), (wz - 14 - S, H - T - 26), (S, H - 110), (S, 300)))
    panse = P((0, X - S), (S, X), (W2, toit(W2)), (W2, 90), (sg, 60), (sg, 24), (0, 24 + K * sg)).difference(P((S, X - T), (sg, toit(sg) - T), (sg, K * (W2 - sg) + T), (S, K * (W2 - S) + T)))
    L['ae'] = union(panse, ep('e', sg))
    L['oe'] = union(P((0, X - S), (S, X), (W2, toit(W2)), (W2, 90), (sg + 18, 0), (0, K * (sg + 18))).difference(P((S, X - T), (sg, toit(sg) - T), (sg, T + 4), (S, K * (sg - S) + T + 4))), ep('e', sg))
    L['oslash'] = union(L['o'], biffe(W, X))
    L['eth'] = union(P((0, 430), (S, 544), (W, 495), (W, QH), (W - QW, 0), (0, K * (W - QW))).difference(P((S, 432), (W - S, 408), (W - S, K * (S - QW) + T), (S, K * (W - QW - S) + T))),
                     P((W, 440), (W, 566), (140, 798), (58, 762), (W - S, 540), (W - S, 440)), P((66, 572), (310, 674), (342, 748), (98, 646)))
    L['thorn'] = union(biais(0, H, D + 60), pointe(0, D - 6, 0), P((S - 4, X - 88), (S + 40, X - 8), (W2, X - 8 - K * (W2 - S - 40)), (W2, 58), (sg + 4, 0), (S - 4, 26), (S - 4, T + 24), (sg, T + 2), (sg, X - T - 24), (S - 4, X - T - 8)))
    L['lslash'] = union(L['l'], P((-74, 306), (160, 408), (196, 494), (-38, 392)))
    L['dcroat'] = union(L['d'], P((sg, 600), (W2, 600), (W2, H + 46), (sg, H + 46 - R * S)), trav(sg - 54, W2 + 34, 660, 54))
    L['hbar'] = union(L['h'], P((0, 600), (S, 600), (S, H + 46), (0, H + 46 - R * S)), trav(-62, S + 54, 662, 54))
    return L


def capitales():
    L = {}
    w = WC; sg = S + GC
    bo = bout(w)
    L['A'] = union(P((0, H - S), (S, H), (w, toit(w, H)), (w, 110), (sg, 110), (sg, toit(sg, H) - T), (S, H - T), (S, 0), (0, 0)), P((S - 4, 262), (sg + 4, 262 + R * GC), (sg + 4, 336 + R * GC), (S - 4, 336)), sol(sg, bo))
    a = w - 8
    L['B'] = P((-52, H - 108), (-6, H), (a - QW, H), (a, H - QH), (a, 430), (a - 42, 380), (a + 14, 326), (a + 14, QH), (a + 14 - QW, 0), (0, 0), (0, H - 108)).difference(
        union(P((S, H - T), (a - S, H - T), (a - S, 440), (S, 424)), P((S, 320), (a + 14 - S, 336), (a + 14 - S, T), (S, T))))
    L['C'] = union(arc(w - 10, H), sol(0, w - 54))
    L['D'] = P((-52, H - 108), (-6, H), (w - QW, H), (w, H - QH), (w, QH), (w - QW, 0), (0, 0), (0, H - 108)).difference(boite(S, w - S, T, H - T))
    L['E'] = union(arc(w + 30, H), P((S - 4, 346), (w - 28, 346), (w + 14, 446), (S - 4, 446)), sol(0, w - 24))
    L['F'] = P((36, 652), (142, 748), (524, 662), (464, 560), (166, 630), (206, 396), (344, 396), (280, 287), (242, 287), (308, 0), (246, -122), (14, -72), (66, 32), (176, 12), (120, 287), (0, 287), (48, 396), (86, 396))
    e = toit(w, H)
    L['G'] = P((0, H - S), (S, H), (w, e), (w, e - T - 26), (w - S + 6, e - T - 34), (w - S + 6, toit(w - S + 6, H) - T), (S, H - T), (S, K * (w - QW - S) + T), (w - S, K * (S - QW) + T), (w - S, 366), (S + GC * .3, 356), (S + GC * .3, 452), (w, 482), (w, QH), (w - QW, 0), (0, K * (w - QW)))
    L['H'] = union(biais(0, H, 0), biais(sg, H), P((S - 4, 318), (sg + 4, 318 + R * GC), (sg + 4, 408 + R * GC), (S - 4, 408)), sol(sg, bo))
    L['I'] = union(P((-52, H - 112), (-4, H), (S, H), (S, 110), (0, 110), (0, H - 112)), sol(0, bout(S)))
    L['J'] = P((-2, 616), (50, 734), (348, 734), (348, -26), (294, -124), (24, -74), (70, 34), (234, 2), (234, 616))
    ax, aw = sg - 2, 108.0
    L['K'] = union(biais(0, H, 0), P((ax - 34, H - 92), (ax + .36 * aw, H), (ax + aw, H - .62 * aw), (ax + aw, 440), (ax + aw - 46, 380), (ax + aw + 8, 314), (ax + aw + 8, 110), (ax + 6, 110), (ax + 6, 284), (S - 4, 264), (S - 4, 368), (ax, 390), (ax, H - T - 6)), sol(ax + 6, bout(ax + aw + 8)))
    L['L'] = union(biais(0, H), sol(0, w - 34))
    w3 = 3 * S + 2 * G; g = S + G
    L['M'] = union(fanion(0, H), fut(0, 0, H - T), pan(S, W2, H), fut(g, 0, H - T - 20), P((W2 - 30, H - T), (W2 - 30, toit(W2 - 30, H) - 6), (W2, toit(W2, H) + 4), (W2 + 30, H - T)), pan(W2 - 4.5, w3, H), fut(W2 + G, 110, H - T - 20), sol(W2 + G, bout(w3)))
    L['N'] = union(fanion(0, H), fut(0, 0, H - T), pan(S, w, H), fut(sg, 110, H - T - 10), sol(sg, bo))
    L['O'] = dehors(w, H).difference(creux(w, H))
    L['P'] = union(fanion(0, H), pointe(0, D - 6, H - T), pan(S, w, H), P((-50, 66), (sg + 4, 0), (w, 58), (w, H - T - 10), (sg, H - T - 10), (sg, T + 2), (S, T + 14), (0, 176)))
    L['Q'] = union(L['O'], P((196, 60), (310, 40), (446, 10), (402, -92), (262, -61)))
    L['R'] = union(fanion(0, H), fut(0, 0, H - T), pan(S, w, H), P((sg, H - T - 10), (w, H - T - 10), (w, 424), (w - 44, 364), (w + 6, 304), (w + 6, 110), (sg + 6, 110), (sg + 6, 284), (S - 4, 268), (S - 4, 372), (sg, 390)), sol(sg + 6, bout(w + 6)))
    ed, eb = lambda x: 347 - .2 * (x - S), lambda x: 319 - .19 * x
    pb = lambda x: K * (w - QW - x)
    L['S'] = union(P((0, H - S), (S, H), (w, toit(w, H)), (w, toit(w, H) - T), (S, H - T), (S, ed(S)), (w, ed(w)), (w, QH), (w - QW, 0), (0, pb(0)), (C * T, pb(C * T) + T), (w - S, pb(w - S) + T), (w - S, eb(w - S)), (0, eb(0))),
                   P((w - S, H - T - 10), (w, H - T - 10), (w, 384 + R * S), (w - S, 384)))
    tw = 400.0; tx = (tw - S) / 2
    L['T'] = union(P((0, H - 118), (50, H), (tw, H), (tw - 50, H - 118)), fut(tx, 110, H - 60), sol(tx, bout(tx + S)))
    L['U'] = P((-34, H - 74), (6, H - 6), (S, H - 22), (S, dessus(w, S)), (sg, dessus(w, sg)), (sg, H - .5 * S), (w, H), *assise(w), (0, H - T))
    L['V'] = union(fanion(0, H), P((0, H - T), (S, H - T), (S, K * (w - QW - S) + T), (sg, K * (S - QW) + T), (w, T), (w, QH), (w - QW, 0), (0, K * (w - QW))), pique(sg, H))
    b1 = lambda x: K * (w3 - 40 - x)
    L['W'] = union(fanion(0, H), fut(0, 100, H - T), P((0, K * (W2 + 6)), (W2 + 6, 0), (W2 + 6, 140), (g, dessus(W2, g)), (S, dessus(W2, S)), (0, 240)), pique(g, H, 60),
                   pique(W2 + G, H, 60), P((W2 - 4, b1(W2 - 4)), (w3 - 40, 0), (w3, 60), (w3, 140), (W2 + G, b1(W2 + G) + T), (W2 - 4, b1(W2 - 4) + T)))
    xx = 386.0; d1, d2 = S + 10, S + 4
    L['X'] = union(P((0, H), (d1, H - K * d1), (xx, 0), (xx - d1, K * d1)), P((xx - d2, H - R * S), (xx, H), (d2, R * S), (0, 0)))
    by = lambda x: 262 + K * (sg - x)
    L['Y'] = union(fanion(0, H), P((0, H - T), (S, H - T), (S, by(S) + T), (sg + 2, by(sg + 2) + T), (sg + 2, by(sg + 2)), (0, by(0))), pique(sg, H, 0), P((sg, 40), (w, 40), (w, -26), (w - 54, D), (74, D + 48), (118, D + 150), (sg, D + 126)))
    L['Z'] = union(P((0, H - 118), (50, H), (w + 10, H), (w + 10, H - 96), (164, 130), (34, 130), (34, 90), (220, H - 118)), P((34, 90), (164, 90), (164, 134), (36, 134)), sol(0, w - 20))
    # ------------------------------ les autres
    ep = lambda n, x: translate(L[n], x, 0)
    L['AE'] = union(P((0, H - S), (S, H), (w, toit(w, H)), (w, H - 260), (sg, H - 260), (sg, toit(sg, H) - T), (S, H - T), (S, 0), (0, 0)), P((S - 4, 262), (sg + 4, 262 + R * GC), (sg + 4, 336 + R * GC), (S - 4, 336)), ep('E', sg))
    L['OE'] = union(P((0, H - S), (S, H), (w, toit(w, H)), (w, 90), (sg + 18, 0), (0, K * (sg + 18))).difference(P((S, H - T), (sg, toit(sg, H) - T), (sg, T + 4), (S, K * (sg - S) + T + 4))), ep('E', sg))
    L['Oslash'] = union(L['O'], biffe(w, H))
    L['Eth'] = union(L['D'], trav(-74, S + 66, 330, 88))
    L['Thorn'] = union(biais(0, H, 0), P((S - 4, H - 170), (S + 40, H - 104), (w, H - 104 - K * (w - S - 40)), (w, 224), (w - QW, 130), (S - 4, 184)).difference(P((S, H - 201), (w - S, H - 104 - K * (w - 2 * S - 40) - T + 6), (w - S, 258), (S, 284))))
    L['Lslash'] = union(L['L'], P((-80, 300), (190, 418), (228, 508), (-42, 390)))
    L['Hbar'] = union(L['H'], trav(-66, w + 26, 562, 70))
    wz = w + 20
    L['uni1E9E'] = P((0, 0), (0, H - S), (S, H), (wz - 12, toit(wz, H)), (wz - 12, 468), (wz - 78, 402), (wz, 328), (wz, 92), (wz - 62, 0), (S + 44, 32), (S + 86, 134), (wz - S, 114), (wz - S, 280), (wz - S - 64, 346), (wz - S - 64, 424), (wz - 12 - S, 470), (wz - 12 - S, toit(wz - S, H) - T), (S, H - T), (S, 0))
    return L


def chiffres():
    L = {}
    w = 328.0
    L['zero'] = P((0, H - S * .8), (S * .8, H), (w, H - 44), (w, 92), (w - 60, 0), (0, 40)).difference(P((S, H - T), (w - S, H - T - 12), (w - S, T), (S, T + 14)))
    L['one'] = P((-66, H - 118), (18, H - 40), (S, H), (S, 0), (0, 0), (0, H - T - 16), (-34, H - T - 34))
    L['two'] = P((0, H - 110), (16, H - 34), (S + 4, H), (w, H - 44), (w, 430), (164, 142), (w + 30, 108), (w - 16, 0), (0, 70), (0, 112), (w - S, 462), (w - S, H - T - 26))
    L['three'] = P((0, H - 110), (16, H - 34), (S + 4, H), (w, H - 44), (w, 456), (w - 60, 396), (w + 4, 336), (w + 4, 70), (w - 62, 0), (10, 40), (34, 136), (w - S + 4, 112), (w - S + 4, 286), (w - S - 34, 356), (w - S - 34, 408), (w - S, 440), (w - S, H - T - 26))
    L['four'] = union(P((0, 250), (0, 150), (330, 150), (376, 258), (124, 258), (238, H - 28), (122, H)), P((180, 0), (180 + S, R * S), (180 + S, 588), (180, 540)))
    L['five'] = P((0, H), (w - 14, H), (w - 38, H - 104), (S - 6, H - 104), (S - 6, 502), (w, 446), (w, 74), (w - 100, 0), (16, 40), (40, 138), (w - S, 116), (w - S, 368), (0, 416))
    L['six'] = P((0, H - S), (S, H), (w + 6, toit(w + 6, H)), (w - 36, toit(w + 6, H) - T), (S, H - T - 4), (S, 470), (w, 424), (w, 92), (w - 60, 0), (0, 52)).difference(P((S, 354), (w - S, 330), (w - S, T), (S, T + 16)))
    L['seven'] = P((0, H - 118), (46, H), (w + 4, H), (w + 4, H - 92), (190, 46), (72, 0), (204, H - 118))
    L['eight'] = P((0, H - 80), (w / 2, H), (w, H - 60), (w, 446), (w - 30, 398), (w, 352), (w, 74), (w / 2, 0), (0, 66), (0, 344), (28, 394), (0, 440)).difference(union(P((S, H - T - 14), (w - S, H - T - 26), (w - S, 446), (S, 472)), P((S, 330), (w - S, 318), (w - S, T), (S, T + 14))))
    L['nine'] = translate(rotate(L['six'], 180, origin=(0, 0)), w, H)
    return L


def toutes():
    L = minuscules(); L.update(capitales()); L.update(chiffres())
    return L
