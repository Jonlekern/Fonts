# Les lettres et les chiffres de Cabine. Chaque fonction rend la silhouette de la lettre, posée à gauche sur x = 0.
# Le principe : la lettre est pleine, son vide est réduit à un cheveu blanc.
import math
from formes import *

FUT = 245           # la largeur d'un fût, mesurée sur l'enseigne


def P():
    """Mesuré sur l'enseigne : le fût, et la panse à part, un demi-disque détaché du fût par une bande."""
    return plus(rect(0, 0, FUT, H), demi(FUT + 40, H - 260, 290, 260, 'd'))


def A():
    """Deux entailles sur l'axe : celle du bas sépare les jambes, celle du haut est le contrepoinçon."""
    return moins(poly([(0, 0), (225, H), (375, H), (600, 0)]), cheveu(300, -10, 300, 235), cheveu(300, 325, 300, 520))


def B():
    return moins(plus(rect(0, 0, 230, H), demi(230, 520, 180, 180, 'd'), demi(230, 205, 205, 205, 'd')),
                 cheveu(115, 520, 270, 520), cheveu(115, 205, 290, 205))


def Cc():
    return moins(ell(310, 350, 310, 360), cheveu(300, 350, 640, 350))


def D():
    return moins(plus(rect(0, 0, 160, H), demi(160, 350, 340, 350, 'd')), cheveu(185, 150, 185, 550))


def E():
    return moins(rect(0, 0, 400, H), cheveu(170, 470, 410, 470), cheveu(170, 230, 410, 230))


def Ff():
    """La barre du milieu s'élargit un peu vers la droite."""
    return plus(rect(0, 0, F, H), rect(F, 540, 400, H), poly([(F, 335), (390, 305), (390, 430), (F, 400)]))


def G():
    return moins(ell(310, 350, 310, 360), cheveu(300, 350, 640, 350), cheveu(309, 350, 309, 170))


def Hh():
    """Mesuré sur l'enseigne : deux blocs séparés par une bande ; la barre est un petit tenon qui sort du bloc de gauche."""
    return plus(rect(0, 0, FUT, H), rect(FUT + 58, 0, 2 * FUT + 58, H), rect(FUT, 353, FUT + 29, 469))


def I():
    return rect(0, 0, F, H)


def J():
    return moins(plus(rect(190, 200, 390, H), demi(195, 200, 195, 200, 'b')), cheveu(190, 210, 190, 110))


def Kk():
    return plus(rect(0, 0, F, H), poly([(190, 250), (190, 470), (370, H), (560, H)]), poly([(200, 380), (330, 440), (580, 0), (400, 0)]))


def L():
    return plus(rect(0, 0, F, H), rect(F, 0, 400, 160))


def M():
    return moins(rect(0, 0, 660, H), cheveu(330, 330, 330, H + 10), cheveu(215, -10, 215, 300), cheveu(445, -10, 445, 300))


def N():
    return moins(rect(0, 0, 500, H), cheveu(180, -10, 180, 400), cheveu(320, 300, 320, H + 10))


def O():
    """Mesuré sur l'enseigne : un vrai cercle, fendu en son milieu par une bande verticale."""
    return moins(ell(358, 350, 358, 358), rect(358 - 25, -20, 358 + 25, H + 20))


def Q():
    return moins(plus(ell(320, 350, 320, 360), poly([(360, 150), (480, 150), (660, -70), (540, -70)])), cheveu(250, -20, 250, H + 20))


def R():
    return moins(plus(rect(0, 0, F, H), rect(F, 300, 235, H), demi(235, 500, 200, 200, 'd'), poly([(F, 330), (350, 330), (490, 0), (310, 0)])),
                 cheveu(110, 400, 250, 400), cheveu(F + 9, -10, F + 9, 290))


def S(w=560, h=H):
    """Mesuré sur l'enseigne : un 8 tranché en biais. Deux disques l'un sur l'autre, le petit en haut, le gros en bas ;
    une bande en diagonale les sépare : le disque du haut garde ce qui est au-dessus, celui du bas ce qui est en dessous."""
    a = math.radians(38.4); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux; G_ = 3000; g = 50
    mx = 300; my = 0.792 * mx + 168.4 - g / 2 / ux                 # un point de l'axe de la bande
    def cote(sg):
        px, py = mx + sg * nx * g / 2, my + sg * ny * g / 2
        p0 = (px - ux * G_, py - uy * G_); p1 = (px + ux * G_, py + uy * G_)
        return poly([p0, p1, (p1[0] + sg * nx * G_, p1[1] + sg * ny * G_), (p0[0] + sg * nx * G_, p0[1] + sg * ny * G_)])
    haut = dans(ell(322, H + 4 - 224, 224), cote(1))
    bas = dans(ell(280, 266, 270), cote(-1))
    return bouge(plus(haut, bas), 0, 0, w / 560, h / H)


def T():
    """Mesuré sur l'enseigne : deux pièces. Une barre aux coins du bas arrondis, et le fût dessous, détaché."""
    w, yb, r = 520, H - 235, 40
    barre = plus(rect(0, yb + r, w, H), rect(r, yb, w - r, H), ell(r, yb + r, r), ell(w - r, yb + r, r))
    return plus(barre, rect(139, 0, 381, yb - 28))


def U():
    return moins(plus(rect(0, 240, 480, H), demi(240, 240, 240, 250, 'b')), cheveu(240, 250, 240, H + 10))


def V():
    return moins(poly([(0, H), (225, 0), (375, 0), (600, H)]), cheveu(300, 330, 300, H + 10))


def W():
    return moins(poly([(0, H), (150, 0), (690, 0), (840, H)]), cheveu(290, 370, 290, H + 10), cheveu(550, 370, 550, H + 10), cheveu(420, -10, 420, 330))


def X():
    a = poly([(0, 0), (190, 0), (580, H), (390, H)])
    return plus(a, miroir(a, 290))


def Y():
    return moins(poly([(0, H), (580, H), (390, 320), (390, 0), (190, 0), (190, 320)]), cheveu(290, 410, 290, H + 10))


def Z():
    return poly([(0, H), (520, H), (520, 545), (250, 155), (520, 155), (520, 0), (0, 0), (0, 155), (270, 545), (0, 545)])


# --- les lettres en plus

def AE():
    return moins(poly([(0, 0), (270, H), (760, H), (760, 0)]), cheveu(330, -10, 330, 235), cheveu(330, 325, 330, 520),
                 cheveu(530, 470, 770, 470), cheveu(530, 230, 770, 230))


def OE():
    return moins(plus(demi(320, 350, 320, 360, 'g'), rect(320, 0, 760, H)), cheveu(250, -20, 250, H + 20),
                 cheveu(530, 470, 770, 470), cheveu(530, 230, 770, 230))


def Oslash():
    return plus(O(), poly([(40, -60), (110, -60), (600, H + 60), (530, H + 60)]))


def Eth():
    return plus(D(), rect(-70, 310, 100, 390))


def Lslash():
    return plus(L(), poly([(-70, 250), (-70, 340), (290, 480), (290, 390)]))


def Thorn():
    return moins(plus(rect(0, 0, F, H), demi(F, 350, 210, 210, 'd')), cheveu(110, 350, 260, 350))


def Germandbls():
    return moins(B(), rect(-10, -10, 115, 100))


def Hbar():
    return plus(Hh(), rect(-50, 520, 500, 580))


# --- les chiffres : tous dans la même largeur

LCH = 520


def zero():
    return moins(ell(LCH / 2, 350, 245, 360), cheveu(LCH / 2, 170, LCH / 2, 530))


def un():
    return plus(rect(200, 0, 400, H), poly([(200, H), (200, 520), (60, 470), (60, 570)]))


def deux():
    return moins(plus(demi(260, 450, 255, 260, 'h'), poly([(250, 450), (515, 450), (265, 150), (0, 150)]), rect(0, 0, 520, 150)),
                 cheveu(140, 530, 300, 530))


def trois():
    return plus(rect(40, 560, 240, H), demi(240, 520, 180, 180, 'd'), rect(40, 0, 240, 150), demi(240, 205, 215, 205, 'd'), rect(130, 300, 240, 420))


def quatre():
    return moins(plus(poly([(0, 300), (250, H), (300, H), (300, 300)]), rect(0, 170, 520, 300), rect(290, 0, 480, H)), cheveu(225, 340, 225, 560))


def cinq():
    return plus(rect(60, 560, 490, H), rect(60, 400, 250, H), demi(250, 215, 235, 215, 'd'), rect(40, 0, 250, 140))


def six():
    return moins(plus(ell(LCH / 2, 245, 250, 255), poly([(12, 300), (270, H), (470, H), (250, 420)])), cheveu(170, 245, 350, 245))


def sept():
    return plus(rect(0, 550, 520, H), poly([(290, 550), (520, 550), (290, 0), (80, 0)]))


def huit():
    return moins(plus(ell(260, 520, 205, 190), ell(260, 215, 255, 225)), cheveu(180, 520, 340, 520), cheveu(160, 215, 360, 215))


def neuf():
    return tourne(six(), LCH / 2, H / 2)


LETTRES = {'A': A, 'B': B, 'C': Cc, 'D': D, 'E': E, 'F': Ff, 'G': G, 'H': Hh, 'I': I, 'J': J, 'K': Kk, 'L': L, 'M': M, 'N': N,
           'O': O, 'P': P, 'Q': Q, 'R': R, 'S': S, 'T': T, 'U': U, 'V': V, 'W': W, 'X': X, 'Y': Y, 'Z': Z,
           'Æ': AE, 'Œ': OE, 'Ø': Oslash, 'Ð': Eth, 'Đ': Eth, 'Ł': Lslash, 'Þ': Thorn, 'ẞ': Germandbls, 'Ħ': Hbar}
CHIFFRES = {'0': zero, '1': un, '2': deux, '3': trois, '4': quatre, '5': cinq, '6': six, '7': sept, '8': huit, '9': neuf}
