# La ponctuation, les signes et les accents de Cabine. Même principe : des formes pleines.
from formes import *
from lettres import S, O, Cc, LCH

PT = 86            # rayon d'un point


def point(y=PT):
    return ell(PT, y, PT)


def virgule(y=PT):
    return plus(ell(PT, y, PT), poly([(PT * 2 - 4, y), (PT * 0.5, y - PT - 150), (PT * 0.2, y - PT * 0.5)]))


def deux_points():
    return plus(ell(PT, PT, PT), ell(PT, 480 - PT, PT))


def point_virgule():
    return plus(virgule(), ell(PT, 480 - PT, PT))


def exclam():
    return plus(ell(100, PT, PT), poly([(0, H), (200, H), (140, 230), (60, 230)]))


def question():
    return plus(demi(230, 470, 230, 230, 'h'), demi(250, 470, 210, 170, 'd'), rect(150, 230, 340, 330), poly([(150, 300), (340, 300), (460, 470), (230, 470)]),
                ell(245, PT, PT))


def exclamdown():
    return tourne(exclam(), 100, 240)


def questiondown():
    return tourne(question(), 230, 240)


def points():
    return plus(ell(PT, PT, PT), ell(PT * 3 + 30, PT, PT), ell(PT * 5 + 60, PT, PT))


def point_median():
    return ell(PT, 350, PT)


def puce():
    return ell(120, 350, 120)


def _goutte(x, haut=True):
    return poly([(x, H), (x + 150, H), (x + 40, H - 250)]) if haut else poly([(x + 110, H), (x + 150, H - 250), (x, H - 250)])


def apostrophe(): return _goutte(0)
def guillemet_o(): return _goutte(0, False)
def guillemets_f(): return plus(_goutte(0), _goutte(180))
def guillemets_o(): return plus(_goutte(0, False), _goutte(180, False))
def virgule_basse(): return bouge(_goutte(0), 0, -H + 130)
def guillemets_bas(): return bouge(guillemets_f(), 0, -H + 130)
def droit(): return poly([(0, H), (130, H), (100, H - 250), (30, H - 250)])
def droits(): return plus(droit(), bouge(droit(), 170))


def chevron(x=0, g=True):
    p = poly([(x + 190, 80), (x, 290), (x + 190, 500), (x + 190, 80)])
    return p if g else miroir(p, x + 95)


def chevrons_g(): return plus(chevron(), chevron(220))
def chevrons_d(): return plus(chevron(0, False), chevron(220, False))
def chevron_g(): return chevron()
def chevron_d(): return chevron(0, False)


def trait(l, y=290, e=110):
    return rect(0, y - e / 2, l, y + e / 2)


def tiret(): return trait(260)
def demi_cadratin(): return trait(480)
def cadratin(): return trait(900)
def souligne(): return rect(0, -180, 520, -80)
def barre_oblique(): return poly([(0, -120), (140, -120), (440, H + 80), (300, H + 80)])
def contre_oblique(): return miroir(barre_oblique(), 220)
def barre(): return rect(0, -160, 120, H + 80)
def parenthese_g(): return demi(170, 290, 170, 470, 'g')
def parenthese_d(): return demi(0, 290, 170, 470, 'd')
def crochet_g(): return plus(rect(0, -160, 170, H + 80), rect(170, H - 50, 290, H + 80), rect(170, -160, 290, -30))
def crochet_d(): return miroir(crochet_g(), 145)
def accolade_g(): return plus(rect(70, -160, 240, H + 80), rect(240, H - 50, 330, H + 80), rect(240, -160, 330, -30), poly([(70, 200), (0, 290), (70, 380)]))
def accolade_d(): return miroir(accolade_g(), 165)


def plus_(): return plus(rect(0, 235, 440, 345), rect(165, 70, 275, 510))
def moins_(): return rect(0, 235, 440, 345)
def egal(): return plus(rect(0, 320, 440, 420), rect(0, 160, 440, 260))
def fois():
    a = poly([(0, 130), (80, 60), (440, 440), (360, 510)])
    return plus(a, miroir(a, 220))
def divise(): return plus(rect(0, 235, 440, 345), ell(220, 470, 70), ell(220, 110, 70))
def inferieur(): return poly([(440, 60), (0, 290), (440, 520), (440, 400), (230, 290), (440, 180)])
def superieur(): return miroir(inferieur(), 220)


def asterisque():
    import math
    out = None
    for k in range(3):
        a = math.radians(90 + 60 * k); ux, uy = math.cos(a) * 150, math.sin(a) * 150
        b = cheveu(150 - ux, 550 - uy, 150 + ux, 550 + uy, 70)
        out = b if out is None else plus(out, b)
    return out


def diese():
    return plus(poly([(90, 0), (190, 0), (250, H), (150, H)]), poly([(310, 0), (410, 0), (470, H), (370, H)]), rect(0, 180, 540, 270), rect(20, 430, 560, 520))


def pourcent():
    return plus(ell(130, 550, 130, 150), ell(610, 150, 130, 150), poly([(180, -20), (290, -20), (560, H + 20), (450, H + 20)]))


def degre():
    return moins(ell(110, 580, 110, 120), cheveu(110, 440, 110, 720, 12))


def esperluette():
    return moins(plus(ell(230, 520, 190, 180), ell(250, 215, 250, 225), poly([(330, 330), (430, 380), (620, 0), (480, 0)]), rect(420, 300, 620, 380)),
                 cheveu(160, 520, 300, 520), cheveu(150, 215, 340, 215))


def arobase():
    """Un disque plein. Un cheveu en anneau détache le a du tour ; il s'ouvre à droite, là où le a rejoint le tour.
    Un cheveu court fait l'œil du a, un autre coupe le bout du tour, en bas à droite."""
    import math
    cx, cy, r = 360, 350, 224
    anneau = moins(ell(cx, cy, r + C / 2, r + C / 2), ell(cx, cy, r - C / 2, r - C / 2))
    a0, a1 = math.radians(-58), math.radians(8)
    ouverture = poly([(cx, cy), (cx + 900 * math.cos(a0), cy + 900 * math.sin(a0)), (cx + 900, cy - 400), (cx + 900 * math.cos(a1), cy + 900 * math.sin(a1))])
    px, py = math.sin(a0) * C / 2, -math.cos(a0) * C / 2          # le bout se cale sur le bord de l'anneau
    bout = cheveu(cx + (r - C / 2) * math.cos(a0) + px, cy + (r - C / 2) * math.sin(a0) + py, cx + 400 * math.cos(a0) + px, cy + 400 * math.sin(a0) + py)
    return moins(ell(cx, cy, 360, 360), moins(anneau, ouverture), bout, cheveu(cx - 100, cy, cx + 70, cy))


def euro():
    return moins(plus(Cc(), rect(-60, 400, 330, 470), rect(-60, 230, 330, 300)), cheveu(300, 350, 640, 350))


def dollar():
    return plus(S(), rect(250, -90, 330, 30), rect(250, H - 30, 330, H + 90))


def sterling():
    return plus(rect(120, 0, 320, 520), demi(320, 520, 200, 180, 'h'), rect(30, 0, 520, 150), rect(40, 300, 420, 380))


def yen():
    from lettres import Y
    return plus(Y(), rect(60, 210, 520, 280), rect(60, 80, 520, 150))


def cent():
    return plus(bouge(Cc(), 0, 80, 0.72, 0.72), rect(180, -20, 260, 100), rect(180, 560, 260, 680))


def paragraphe():
    return moins(plus(demi(230, 470, 230, 230, 'g'), rect(230, -160, 520, H)), cheveu(380, -170, 380, H - 60))


def section():
    return plus(bouge(S(400, 400), 0, 300), bouge(S(400, 400), 0, -60))


def copyright_():
    return plus(moins(ell(400, 350, 400, 400), ell(400, 350, 335, 335)), bouge(Cc(), 190, 140, 0.6, 0.6))


def registered():
    from lettres import R
    return plus(moins(ell(400, 350, 400, 400), ell(400, 350, 335, 335)), bouge(R(), 255, 140, 0.6, 0.6))


def trademark():
    from lettres import T, M
    return plus(bouge(T(), 0, 420, 0.4, 0.4), bouge(M(), 220, 420, 0.4, 0.4))


SIGNES = {'.': point, ',': virgule, ':': deux_points, ';': point_virgule, '!': exclam, '?': question, '¡': exclamdown, '¿': questiondown,
          '…': points, '·': point_median, '•': puce, '’': apostrophe, '‘': guillemet_o, '”': guillemets_f, '“': guillemets_o,
          '‚': virgule_basse, '„': guillemets_bas, "'": droit, '"': droits, '«': chevrons_g, '»': chevrons_d, '‹': chevron_g, '›': chevron_d,
          '-': tiret, '–': demi_cadratin, '—': cadratin, '_': souligne, '/': barre_oblique, '\\': contre_oblique, '|': barre,
          '(': parenthese_g, ')': parenthese_d, '[': crochet_g, ']': crochet_d, '{': accolade_g, '}': accolade_d,
          '+': plus_, '−': moins_, '=': egal, '×': fois, '÷': divise, '<': inferieur, '>': superieur, '*': asterisque, '#': diese,
          '%': pourcent, '°': degre, '&': esperluette, '@': arobase, '€': euro, '$': dollar, '£': sterling, '¥': yen, '¢': cent,
          '¶': paragraphe, '§': section, '©': copyright_, '®': registered, '™': trademark}

# --- les accents : dessinés autour de x = 0, le bas posé sur y = 0 (ceux du dessous pendent sous y = 0)

def a_grave(): return poly([(-110, 170), (20, 170), (70, 0), (20, 0)])
def a_aigu(): return miroir(a_grave(), 0)
def a_circonflexe(): return poly([(-130, 0), (0, 170), (130, 0), (60, 0), (0, 70), (-60, 0)])
def a_caron(): return bouge(a_circonflexe(), 0, 170, 1, -1)
def a_tilde(): return poly([(-150, 20), (-110, 130), (-30, 150), (50, 90), (90, 90), (110, 150), (150, 150), (110, 30), (30, 10), (-50, 70), (-90, 70), (-110, 20)])
def a_trema(): return plus(ell(-90, 75, 72), ell(90, 75, 72))
def a_point(): return ell(0, 75, 75)
def a_rond(): return moins(ell(0, 90, 90), cheveu(0, -10, 0, 190, 12))
def a_macron(): return rect(-130, 30, 130, 120)
def a_breve(): return demi(0, 150, 130, 140, 'b')
def a_hongrois(): return plus(bouge(a_aigu(), -70), bouge(a_aigu(), 110))
def a_cedille(): return poly([(-50, 10), (50, 10), (50, -80), (90, -80), (90, -190), (-70, -190), (-70, -130), (0, -130), (0, -80), (-50, -80)])
def a_ogonek(): return poly([(-40, 10), (80, 10), (20, -80), (20, -120), (110, -120), (110, -190), (-60, -190), (-60, -80)])
def a_virgule(): return poly([(-55, -60), (65, -60), (10, -230), (-45, -230)])


ACCENTS = {'̀': a_grave, '́': a_aigu, '̂': a_circonflexe, '̌': a_caron, '̃': a_tilde, '̈': a_trema, '̇': a_point, '̊': a_rond,
           '̄': a_macron, '̆': a_breve, '̋': a_hongrois, '̧': a_cedille, '̨': a_ogonek, '̦': a_virgule}
DESSOUS = {'̧', '̨', '̦'}
ESPACANTS = {'`': '̀', '´': '́', 'ˆ': '̂', 'ˇ': '̌', '˜': '̃', '¨': '̈', '˙': '̇', '˚': '̊', '¯': '̄', '˘': '̆', '˝': '̋', '¸': '̧', '˛': '̨'}
