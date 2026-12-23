# Les lettres et les chiffres de Cabine. Chaque fonction rend la silhouette de la lettre, posée à gauche sur x = 0.
# Le principe, mesuré sur l'enseigne : une lettre est faite de deux ou trois pièces pleines (bloc, disque, demi-disque,
# triangle), séparées par une bande blanche. Il n'y a pas de vide intérieur.
import math
from formes import *

FUT = F             # la largeur d'un fût
R = 358             # le rayon d'un rond : un vrai cercle, un peu plus haut que les capitales
G_ = 4000


def bande_v(x, y0=-G_, y1=G_, e=C):
    return rect(x - e / 2, y0, x + e / 2, y1)


def bande_h(y, x0=-G_, x1=G_, e=C):
    return rect(x0, y - e / 2, x1, y + e / 2)


def bande(x0, y0, x1, y1, e=C):
    """Une bande droite, prolongée loin au-delà de ses deux points."""
    d = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / d, (y1 - y0) / d
    return cheveu(x0 - ux * G_, y0 - uy * G_, x1 + ux * G_, y1 + uy * G_, e)


def rond():
    return ell(R, H / 2, R, R)


def peigne(x0, x1, court=40):
    """Un bloc à trois dents vers la droite (E) : deux fentes, la dent du milieu un peu plus courte."""
    d = (H - 2 * C) / 3
    return moins(rect(0, 0, x1, H), rect(x0, d, G_, d + C), rect(x0, 2 * d + C, G_, 2 * d + 2 * C), rect(x1 - court, d + C, G_, 2 * d + C))


# --- les cinq lettres de l'enseigne, mesurées

def P():
    """Le fût, et la panse à part : un demi-disque détaché du fût."""
    return plus(rect(0, 0, FUT, H), demi(FUT + 40, H - 260, 290, 260, 'd'))


def Hh():
    """Deux blocs séparés par une bande ; la barre est un petit tenon qui sort du bloc de gauche."""
    return plus(rect(0, 0, FUT, H), rect(FUT + 58, 0, 2 * FUT + 58, H), rect(FUT, 353, FUT + 29, 469))


def O():
    """Un vrai cercle, fendu en son milieu."""
    return moins(rond(), bande_v(R, e=50))


def T():
    """Une barre aux coins du bas arrondis, et le fût dessous, détaché."""
    w, yb, r = 520, H - 235, 40
    barre = plus(rect(0, yb + r, w, H), rect(r, yb, w - r, H), ell(r, yb + r, r), ell(w - r, yb + r, r))
    return plus(barre, rect(139, 0, 381, yb - 28))


def S(w=560, h=H):
    """Un 8 tranché en biais : deux disques l'un sur l'autre, le petit en haut, le gros en bas, séparés par une bande."""
    a = math.radians(38.4); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux; g = 50
    mx = 300; my = 0.792 * mx + 168.4 - g / 2 / ux
    def cote(sg):
        px, py = mx + sg * nx * g / 2, my + sg * ny * g / 2
        p0 = (px - ux * G_, py - uy * G_); p1 = (px + ux * G_, py + uy * G_)
        return poly([p0, p1, (p1[0] + sg * nx * G_, p1[1] + sg * ny * G_), (p0[0] + sg * nx * G_, p0[1] + sg * ny * G_)])
    haut = dans(ell(322, H + 4 - 224, 224), cote(1))
    bas = dans(ell(280, 266, 270), cote(-1))
    return bouge(plus(haut, bas), 0, 0, w / 560, h / H)


# --- le reste de l'alphabet, sur la même règle

def A():
    """Comme le H : deux moitiés séparées par une bande, et un tenon pour la barre."""
    w = 660; t = poly([(0, 0), (250, H), (w - 250, H), (w, 0)])
    return plus(moins(t, bande_v(w / 2, e=50)), rect(w / 2 - 25, 150, w / 2 + 4, 266))


def B():
    """Le fût, et deux demi-disques détachés, l'un sur l'autre."""
    h = (H - C) / 2
    return plus(rect(0, 0, FUT, H), demi(FUT + 40, H - h / 2, 250, h / 2, 'd'), demi(FUT + 40, h / 2, 285, h / 2, 'd'))


def Cc():
    """Le O, avec une bouche à droite."""
    return moins(O(), rect(R, 235, G_, 465))


def D():
    """Le fût, et un demi-disque de toute la hauteur."""
    return plus(rect(0, 0, FUT, H), demi(FUT + 40, H / 2, 320, H / 2, 'd'))


def E():
    return peigne(FUT, 500)


def Ff():
    """Le bras du haut tient au fût ; la barre du milieu s'élargit un peu vers la droite."""
    d = (H - 2 * C) / 3
    return plus(rect(0, 0, FUT, H), rect(FUT, 2 * d + 2 * C, 500, H), poly([(FUT, d + C + 50), (450, d + C - 6), (450, 2 * d + C), (FUT, 2 * d + C)]))


def G():
    """Le C, dont la mâchoire du bas remonte en barre."""
    return plus(Cc(), dans(rond(), rect(R + 25, 235, G_, 330)))


def I():
    return rect(0, 0, FUT, H)


def J():
    """Le fût, et le crochet dessous : un demi-disque détaché."""
    r = 262
    return plus(rect(2 * r - FUT, r + C, 2 * r, H), demi(r, r, r, r, 'b'))


def _bras(haut):
    p = poly([(0, C / 2), (0, 210), (118, H / 2), (330, H / 2)])
    return bouge(p, FUT + 40, H / 2) if haut else bouge(p, FUT + 40, H / 2, 1, -1)


def Kk():
    """Le fût, et deux bras détachés, l'un vers le haut, l'autre vers le bas."""
    return plus(rect(0, 0, FUT, H), _bras(True), _bras(False))


def L():
    """Le fût, et le pied à part."""
    return plus(rect(0, 0, FUT, H), rect(FUT + 40, 0, 500, 200))


def M():
    """Deux blocs, et un coin qui descend entre eux."""
    b = 225; l = 250
    return plus(rect(0, 0, b, H), rect(b + 2 * C + l, 0, 2 * b + 2 * C + l, H), poly([(b + C, H), (b + C + l, H), (b + C + l / 2, 250)]))


def N():
    """Un bloc tranché en biais, du haut à gauche au bas à droite."""
    return moins(rect(0, 0, 560, H), bande(190, H, 370, 0, 50))


def Q():
    """Le O, et une queue détachée, en bas à droite."""
    queue = moins(poly([(430, 150), (570, 150), (760, -80), (620, -80)]), ell(R, H / 2, R + C, R + C))
    return plus(O(), queue)


def R_():
    """Le P, et une jambe détachée sous la panse."""
    y = H - 520 - C
    return plus(P(), poly([(FUT + 40, y), (FUT + 190, y), (FUT + 360, 0), (FUT + 40, 0)]))


def U():
    """Deux moitiés, comme le O, mais droites en haut."""
    r = 270
    return moins(plus(rect(0, r, 2 * r, H), demi(r, r, r, r + 4, 'b')), bande_v(r, e=50))


def V():
    """Un triangle sur la pointe, fendu au milieu."""
    w = 660
    return moins(poly([(0, H), (w, H), (w / 2 + 70, 0), (w / 2 - 70, 0)]), bande_v(w / 2, e=50))


def W():
    """Le M à l'envers : deux blocs en biais, et un coin qui monte entre eux."""
    b = 225; l = 250
    return plus(rect(0, 0, b, H), rect(b + 2 * C + l, 0, 2 * b + 2 * C + l, H), poly([(b + C, 0), (b + C + l, 0), (b + C + l / 2, 450)]))


def X():
    """Deux triangles pointe contre pointe."""
    w = 600; y = H / 2
    return plus(poly([(0, H), (w, H), (w / 2 + 60, y + C / 2), (w / 2 - 60, y + C / 2)]), poly([(0, 0), (w, 0), (w / 2 + 60, y - C / 2), (w / 2 - 60, y - C / 2)]))


def Y():
    """Un triangle sur la pointe, et le fût dessous, détaché."""
    w = 620; y = 320
    return plus(poly([(0, H), (w, H), (w / 2 + FUT / 2, y + C), (w / 2 - FUT / 2, y + C)]), rect(w / 2 - FUT / 2, 0, w / 2 + FUT / 2, y))


def Z():
    """Un bloc tranché en biais, du bas à gauche au haut à droite."""
    return moins(rect(0, 0, 540, H), bande(60, 0, 480, H, 50))


# --- les lettres en plus

def AE():
    g = moins(poly([(0, 0), (250, H), (330, H), (330, 0)]), rect(330, -G_, G_, G_))
    return plus(g, rect(330, 150, 330 + 29, 266), bouge(peigne(190, 420), 330 + 50))


def OE():
    return plus(demi(R - 25, H / 2, R, R, 'g'), bouge(peigne(190, 420), R + 25))


def Oslash():
    return plus(O(), dans(bande(120, -60, 600, H + 60, 70), rect(-G_, -70, G_, H + 70)))


def Eth():
    return plus(D(), rect(-80, 305, 110, 395))


def Lslash():
    return plus(L(), dans(bande(-60, 250, 300, 470, 80), rect(-80, 0, FUT + 110, H)))


def Thorn():
    return plus(rect(0, 0, FUT, H), demi(FUT + 40, H / 2, 270, 215, 'd'))


def Germandbls():
    """Comme le B, mais la panse du haut tient au fût."""
    h = (H - C) / 2
    return plus(rect(0, 0, FUT, H), demi(FUT, H - h / 2, 270, h / 2, 'd'), demi(FUT + 40, h / 2, 285, h / 2, 'd'))


def Hbar():
    return plus(Hh(), rect(-60, 540, 2 * FUT + 58 + 60, 610))


# --- les chiffres : tous dans la même largeur

LCH = 540


def zero():
    """Un ovale tranché en biais : on ne le confond pas avec le O."""
    return moins(ell(LCH / 2, H / 2, LCH / 2 - 10, R), bande(LCH / 2 - 110, 0, LCH / 2 + 110, H, 50))


def un():
    return plus(rect(190, 0, 190 + FUT, H), poly([(190 - C, H), (190 - C, 470), (30, 470)]))


def deux():
    """Un dôme et sa pente d'un côté de la bande, le socle de l'autre."""
    return plus(demi(LCH / 2, 430, LCH / 2, 270, 'h'), poly([(LCH / 2 - 10, 430), (LCH, 430), (300, 200 + C), (30, 200 + C)]), rect(0, 0, LCH, 200))


def trois():
    """Deux demi-disques l'un sur l'autre : le B sans son fût."""
    h = (H - C) / 2
    return plus(demi(130, H - h / 2, 370, h / 2, 'd'), demi(110, h / 2, 420, h / 2, 'd'))


def quatre():
    """Un triangle, et le fût à part."""
    x = LCH - FUT
    return plus(poly([(0, 210), (x - C, H), (x - C, 210)]), rect(x, 0, LCH, H))


def cinq():
    """Le drapeau en haut, la panse en bas."""
    y = 372
    return plus(rect(40, 520, 500, H), rect(40, y + C, 290, H), demi(190, y / 2, 340, y / 2, 'd'), rect(30, 0, 190, 160))


def six():
    """Un disque, et une corne détachée qui monte."""
    r = LCH / 2; d = ell(r, r - 4, r, r)
    corne = moins(poly([(0, r), (0, 470), (250, H), (470, H), (300, 520), (r, r)]), ell(r, r - 4, r + C, r + C))
    return plus(d, corne)


def sept():
    """La barre, et la jambe détachée."""
    y = H - 215
    return plus(rect(0, y, LCH, H), poly([(250, y - C), (LCH, y - C), (300, 0), (50, 0)]))


def huit():
    """Deux disques l'un sur l'autre."""
    h = (H - C) / 2
    return plus(ell(LCH / 2, H - h / 2 + 3, 225, h / 2 + 3), ell(LCH / 2, h / 2 - 3, LCH / 2, h / 2 + 3))


def neuf():
    return tourne(six(), LCH / 2, H / 2)


LETTRES = {'A': A, 'B': B, 'C': Cc, 'D': D, 'E': E, 'F': Ff, 'G': G, 'H': Hh, 'I': I, 'J': J, 'K': Kk, 'L': L, 'M': M, 'N': N,
           'O': O, 'P': P, 'Q': Q, 'R': R_, 'S': S, 'T': T, 'U': U, 'V': V, 'W': W, 'X': X, 'Y': Y, 'Z': Z,
           'Æ': AE, 'Œ': OE, 'Ø': Oslash, 'Ð': Eth, 'Đ': Eth, 'Ł': Lslash, 'Þ': Thorn, 'ẞ': Germandbls, 'Ħ': Hbar}
CHIFFRES = {'0': zero, '1': un, '2': deux, '3': trois, '4': quatre, '5': cinq, '6': six, '7': sept, '8': huit, '9': neuf}
