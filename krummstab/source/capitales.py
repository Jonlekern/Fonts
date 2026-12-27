"""Les capitales, chacune en trois tenues.

- nom        : une crosse d'évêque au bout du trait. C'est la capitale courante.
- nom.sob    : la même, sans crosse. Elle suit une autre capitale, dans un mot tout en capitales.
- nom.deb    : une crosse en haut, une en bas, avec des épines sur le dos et un losange entre les deux. Elle ouvre la phrase.
               Les rondes (C E G O Q) n'ont que la crosse du bas : leur courbe prend déjà la place en haut.
"""
import math
import numpy as np
from plume import droit, courbe, suite, tour, cap, Trace, Epine, raide, derive, PLUME, FIL, ANGLE
from minuscules import losange, MAIGRE, R
K, Z = 668.0, 32.0                      # l'axe des pointes du haut et du bas
LARGE = dict(C=1.12, E=1.1, G=1.12, O=1.2, Q=1.2, D=1.1, T=1.16, S=1.04, A=1.06, B=1.04, P=1.06, U=1.08, V=1.08, W=1.05, Y=1.08, N=1.06, X=1.06, Z=1.06, Oslash=1.2, Eth=1.1)
LARGE.update({'C.brise': 1.12, 'E.brise': 1.1, 'G.brise': 1.14})
SANS_CROSSE = ['C', 'E', 'G', 'O', 'Q', 'T', 'Z', 'OE', 'Oslash', 'uni1E9E', 'C.brise', 'E.brise', 'G.brise']      # sans version sobre : elles le sont déjà
# la place du petit losange entre les deux crosses, mesurée pour qu'il garde son air aux trois positions du curseur
LOSANGE = dict(A=(-44, 372), AE=(-40, 372), B=(-62, 378), D=(-60, 378), I=(-46, 386), J=(-70, 330), P=(-76, 328), X=(-52, 372), F=(-94, 370), T=(-114, 342), L=(-68, 348), R=(-68, 348), Z=(-80, 348),
               C=(-124, 378), E=(-124, 378), G=(-124, 378), O=(-124, 386), Q=(-124, 386), OE=(-124, 386))
SANS_DEBUT = ['uni1E9E', 'C.brise', 'E.brise', 'G.brise']


# les épines : la direction où elles poussent (en degrés, la même à toutes les torsions), leur hauteur, leur demi-largeur au pied
EPINES_HAUT = ((-248, 44, 25), (-212, 54, 29), (-176, 54, 29), (-142, 42, 25))
EPINES_BAS = ((-104, 44, 25), (-140, 54, 29), (-176, 54, 29), (-210, 40, 24))
EPINES_S = ((-86, 44, 25), (-130, 42, 25))              # en haut du S (tourné d'un demi-tour) elles restent au-dessus de la lettre qui suit


def epines(arc, a0, a1, plie, q, ou):
    """Les épines sur le dos d'une crosse. arc : l'enroulement au repos, de l'angle a0 à l'angle a1."""
    a = plie(np.array(arc, float), q); t = np.gradient(a, axis=0); t /= np.hypot(*t.T)[:, None]
    n = np.column_stack([-t[:, 1], t[:, 0]]); n *= np.sign(((a - a.mean(0)) * n).sum(1).mean())
    u = np.array([math.cos(math.radians(ANGLE)), math.sin(math.radians(ANGLE))]); w = np.array([-u[1], u[0]])
    s = np.linspace(0, 1, 9)[:, None]; arque = lambda p, c, f: (1-s)**2 * p + 2*s*(1-s) * c + s*s * f
    out = []
    lieu = lambda v, i: np.array([np.interp(i, range(len(v)), v[:, c]) for c in (0, 1)])
    for ang, h, l in ou:
        i = (ang - a0) / (a1 - a0) * (len(a) - 1); m, g = lieu(n, i), lieu(t, i); m, g = m / math.hypot(*m), g / math.hypot(*g)
        bord = lieu(a, i) + u * math.tanh(m @ u / .15) * PLUME / 2 + w * math.tanh(m @ w / .15) * FIL / 2          # le point du bec qui trace le bord à cet endroit
        b = bord - m * 14; p = b + m * (h + 14) - g * l * .95; e = (g * .9 + m * .45) * 3.5                  # la pointe se couche vers le fût, et garde un petit méplat
        out.append(Epine(np.vstack([arque(b - g * l, b - g * l * .42 + m * h * .36, p - e), arque(p + e, b + g * l * .5 + m * h * .74, b + g * l)])))
    return out


def _tenu(P, q):
    """Une crosse qui descend sous la ligne : sous 150 le fût ne se plie plus, la crosse garde sa rondeur."""
    return np.column_stack([P[:, 0] + q * derive(np.maximum(P[:, 1], 150.0)), P[:, 1]])


def lettres(q, tenue='crosse'):
    sobre, deb = tenue == 'sobre', tenue == 'debut'
    L = {}; arcs = []                    # arcs : chaque crosse dessinée, pour y planter les épines
    g, tors = 30 * q, q
    P = lambda *t: [droit(x) for x in t]
    bout = lambda p, h, s: (p[0] + 30 * s * math.cos(h), p[1] + 30 * s * math.sin(h))

    def haute(cx, cy=560, r=112, r0=70, a1=-262):
        """La spirale du haut, du bourgeon vers la lettre. La torsion l'enroule."""
        t = tour(cx - g, cy - g * .9, -20 + 46 * q, a1, r0 - 6 * q, r + g); arcs.append((t[::-1], a1, -20 + 46 * q, EPINES_HAUT))
        return suite([bout(t[0], math.radians(cap(t, False)), -1)], t)

    def trompe(x, y=548):
        """La crosse du haut passe par-dessus et descend dans le fût d'axe x."""
        if sobre: return droit([(x - 78, 690), (x, 604), (x, y)])
        t = haute(x - 226)
        return suite(t, courbe([t[-1], (x, y)], cap(t), -90))

    def crosse(p, dep, cx, cy, r=112, r0=70, vif=True):
        """La crosse du bas : l'arc part du fût, passe dessous, remonte, s'enroule, et finit sur son bourgeon. vif : la torsion l'enroule et la gonfle."""
        g, q = (30 * vif * tors, vif * tors)
        if sobre: return suite(courbe([p, (p[0] - 18, 250 + (cy - 142) * .6), (p[0] - 96, 58 + (cy - 142) * .9)], dep, 222), [(p[0] - 128, 84 + (cy - 142) * .9)])
        t = tour(cx - g, cy + g * .9, -82, -306 - 22 * q, r + g, r0 - 6 * q); arcs.append((t, -82, -306 - 22 * q, EPINES_BAS))
        return suite(courbe([p, t[0]], dep, cap(t, False)), t, [bout(t[-1], math.radians(cap(t)), 1)])

    def entree(p0, p1, *reste, cx=None):
        """Le trait d'attaque d'une capitale : une pointe fine, ou au début d'une phrase la crosse du haut."""
        if not deb: return droit([p0, p1, *reste])
        t = haute(p0[0] - 116 if cx is None else cx, 550, a1=-258)
        return suite(t, courbe([t[-1], (p1[0] - 100, 652), p1[:2]], cap(t), 24), droit([p1, *reste]))

    def toit(x0, x1, y=600):
        w = x1 - x0
        if not deb: return courbe([(x0, y - 34), (x0 + w*.24, y + 58), (x0 + w*.64, y + 6), (x1, y + 92)], 66, 58)
        t = haute(x0 - 98, 556, a1=-255)
        return suite(t, courbe([t[-1], (x0 + w*.24, y + 56), (x0 + w*.64, y + 6), (x1, y + 92)], cap(t), 58))

    def fut(x):
        """Le premier fût des lettres à trompe : une pointe en bas, ou au début d'une phrase la crosse du bas."""
        if not deb: return suite(trompe(x), droit([(x, 548), (x, 0)]))
        return suite(trompe(x), droit([(x, 548), (x, 420)]), crosse((x, 420), -91, x - 196, 116))

    sous = lambda x, cx=-104, cy=112: [crosse((x, Z), 196, cx, cy, 104, 66)] if deb else []       # la crosse qui passe sous une lettre ronde
    los = lambda x, y, d=26: droit(losange(x, y, d))
    lune = lambda x=30, xh=290, xb=250: courbe([(xh, K), (x, 380), (x, 300), (xb, Z)], 198, -18)          # le grand croissant
    double = lambda x=186, h=548, b=186: courbe([(x + 40, h), (x, 390), (x, 310), (x + 40, b)], -116, -62)     # son double, dedans
    vague = lambda: courbe([(474, 690), (402, 604), (330, 640), (232, K), (28, 350), (240, Z), (450, 168)], 232, 46)          # la vague qui entre dans la lettre
    pend = lambda b=170: courbe([(306, 634), (290, 540), (176, 410), (186, 270), (296, b)], -104, -24)
    hf = 606

    tenu = lambda p: Trace(p, None, _tenu)

    L['A'] = [suite(entree((30, 566), (190, K), (392, 540, 90), (392, 92, 190), (456, 20), cx=-112)), crosse((198, K - 40), -98, -56, 142)] + P([(200 if sobre else 166, 306), (384, 306)]), 392
    L['B'] = [entree((-34, 566), (130, K), (350, 566, 80), (350, 440, 60), (240, 370))] + P([(120, 370), (240, 370), (390, 262, 90), (390, 130, 90), (246, Z), (140, 92)]) + [crosse((112, 626), -90, -84, 142)], 390
    L['C'] = [vague(), pend()] + sous(240), 450
    L['D'] = [entree((-34, 566), (130, K), (446, 490, 170), (446, 216, 170), (246, Z), (140, 92)), crosse((112, 626), -90, -84, 142), los(286, 350)], 450
    L['E'] = [vague(), pend(168), droit([(186, 352), (330, 352), (404, 414)])] + sous(240), 450
    L['F'] = [toit(-60, 350), tenu(crosse((130, hf), -90, -72, 40)), courbe([(-10, 316), (90, 356), (200, 340), (310, 396)], 40, 36)], 300
    L['G'] = [suite(courbe([(474, 690), (402, 604), (330, 640), (232, K), (28, 350), (250, Z)], 232, -4), droit([(250, Z), (440, 146, R), (440, 372), (322, 372)])), pend(196)] + sous(240), 450
    L['H'] = [fut(84), courbe([(470, 704), (400, 630), (372, 500), (380, 210), (250, -156)], 214, 226), droit([(98, 340), (228, 434), (366, 338)])], 372
    L['I'] = [toit(-70, 330), crosse((140, hf), -90, -60, 142)], 200
    L['J'] = [toit(-70, 330), tenu(crosse((140, hf), -90, -72, -46))], 200
    L['K'] = [fut(84)] + P([(98, 346), (320, 600), (424, 520)], [(202, 440), (376, 256, 90), (376, 92, 190), (440, 20)]), 380
    L['L'] = [suite(trompe(104), droit([(104, 548), (104, 72 if deb else 100)])), courbe([(-34, 60), (60, 92), (230, 40), (414, 156)], 48, 58) if not deb else courbe([(104, 76), (230, 40), (414, 156)], -14, 58)] + ([crosse((130, 72), 176, -120, 122, 104, 66)] if deb else []), 380
    L['M'] = [fut(84)] + P([(98, 552), (206, K), (316, 560, R), (316, 0)], [(330, 552), (438, K), (548, 560, R), (548, 92, 190), (612, 20)]), 548
    L['N'] = [fut(84)] + P([(98, 542), (236, K), (392, 548, R), (392, 92, 190), (456, 20)]), 392
    L['O'] = [suite(droit([(290, K), (446, 520, 170), (446, 216, 170), (250, Z)]), lune()[::-1]), double()] + sous(240, -108), 446
    L['P'] = [entree((-34, 566), (130, K), (396, 548, 100), (396, 396, 100), (250, 296), (136, 346)), tenu(crosse((112, 626), -90, -84, 40))], 390
    L['Q'] = [L['O'][0][0], double(b=214), courbe([(226, 170), (330, 60), (424, -60), (530, -10)], -10, 62)] + sous(240, -108), 446
    L['R'] = [fut(104)] + P([(118, 540), (240, K), (386, 560, 60), (386, 446, 60), (240, 346), (110, 346)], [(236, 350), (386, 232, 90), (386, 92, 190), (450, 20)]), 386
    dos = [(262, K), (44, 548, 130), (44, 436, 90), (400, 270, 90), (400, 130, 130), (236, Z)]
    if deb:                                                         # le S est une crosse des deux côtés
        b = crosse((236, Z), 200, -20, 142)
        h = crosse((236, Z), 200, 64, 142, 90, 58, vif=False)        # celle du haut est plus petite et ne gonfle pas : la lettre suivante peut s'approcher
        arcs[-1] = ([(498 - x, 700 - y) for x, y in arcs[-1][0]], *arcs[-1][1:3], EPINES_S)
        L['S'] = [suite([(498 - x, 700 - y) for x, y in h[::-1]], droit(dos), b), los(254, 534, 22)], 430
    else: L['S'] = [suite(droit([(414, 572), *dos]), crosse((236, Z), 200, -20, 142) if not sobre else droit([(236, Z), (30, 140)])), los(222, 512)], 400
    L['T'] = [toit(-40, 450, 604), suite(courbe([(160, 626) if deb else (166, 640), (30, 380), (30, 300), (250, Z)], 206, -18), droit([(250, Z), (440, 156)])), droit([(248, hf - 28), (248, 214)])] + sous(240, -112), 420
    L['U'] = [suite(trompe(84), droit([(84, 548), (84, 120, 90), (220, Z), (376, 142)]))] + P([(316, 706), (388, 606), (388, 92, 190), (452, 20)]) + sous(214), 392
    L['V'] = [suite(trompe(84), droit([(84, 548), (84, 120, 90), (226, Z), (410, 170, 150), (410, 530, 90), (254, K), (100, 548)]))] + sous(220), 410
    L['W'] = [suite(trompe(84), droit([(84, 548), (84, 120, 90), (204, Z), (324, 126)]))] + P([(256, 706), (336, 606), (336, 120, 90), (462, Z), (626, 160, 150), (626, 530, 90), (490, K), (352, 556)]) + sous(198), 636
    if deb: t = haute(-116, 556, a1=-250); att = suite(t, courbe([t[-1], (80, K), (210, 360), (330, 40), (436, 132)], cap(t), 56))
    else: att = courbe([(-20, 566), (80, K), (210, 360), (330, 40), (436, 132)], 60, 56)
    L['X'] = [att] + ([suite(droit([(396, 704), (150, 260)]), crosse((150, 260), -120, -50, 132, 100, 64))] if not sobre else P([(396, 704), (20, 26)])) + P([(80, 352), (346, 352)]), 400
    L['Y'] = [suite(trompe(84), droit([(84, 548), (84, 120, 90), (226, Z), (390, 144)])), suite(droit([(100, 548), (254, K), (404, 540, 90), (404, 300)]), courbe([(404, 300), (380, 40), (214, -176)], -90))] + sous(220), 400
    L['Z'] = [toit(-30, 380, 580), Trace([(330, 634), (64, 66)], (92, 15, 8)), courbe([(40, 62), (130, 78), (260, 34), (410, 150)], 36, 62), droit([(76, 352), (338, 352)])] + ([crosse((140, 70), 190, -110, 122, 104, 66)] if deb else []), 390
    # les lettres en plus
    fin = lambda a, b: Trace([a, b], MAIGRE)
    pied_a = crosse((290, K - 40), -100, -56, 142) if not sobre else suite(courbe([(290, K - 40), (228, 300), (70, 60)], -100, 222), [(30, 92)])
    L['AE'] = [entree((60, 556), (300, K), (460, 578), (610, 676), cx=-104), pied_a, droit([(392, 600), (392, 110, 60), (466, Z), (640, 142)])] + P([(190, 306), (496, 306), (562, 364)]), 636
    L['OE'] = [suite(droit([(560, 676), (424, 590), (300, K)]), lune(xh=300), droit([(250, Z), (336, 110)])), droit([(346, 640), (346, 110, 60), (420, Z), (590, 142)]), double(x=178)] + P([(346, 352), (450, 352), (516, 410)]) + sous(240), 590
    L['Oslash'] = [*L['O'][0], fin((-10, -40), (486, 740))], 446
    L['Eth'] = [*L['D'][0][:2], fin((-20, 352), (226, 352))], 450
    L['Thorn'] = [fut(84)] + P([(96, 470), (236, 552), (394, 440, 90), (394, 310, 90), (246, 176), (96, 250)]), 390
    L['Lslash'] = [*L['L'][0], fin((-10, 270), (232, 420))], 380
    L['Hbar'] = [*L['H'][0], fin((-6, 520), (470, 520))], 372
    L['uni1E9E'] = P([(198, 428), (346, 552, 60), (346, 590, 40), (214, K), (60, 540, 120), (60, 0)], [(206, 420), (386, 276, 90), (386, 130, 90), (260, Z), (196, 80)]), 376
    # les formes de manuscrit : la lettre brisée, son double dedans
    L['C.brise'] = [suite(droit([(440, 566), (290, K)]), lune(), droit([(250, Z), (446, 160)])), double()], 440
    L['E.brise'] = L['C.brise'][0] + P([(190, 352), (330, 352), (396, 410)]), 440
    L['G.brise'] = [suite(droit([(440, 566), (290, K)]), lune(), droit([(250, Z), (440, 146, R), (440, 372), (310, 372)])), double()], 440
    for n in SANS_CROSSE if sobre else SANS_DEBUT if deb else []: L.pop(n)
    out = {}; arcs = list({tuple(a[0][30]): a for a in arcs}.items())          # plusieurs lettres partagent la même crosse : une seule fois chacune
    for n, (ts, w) in L.items():
        f = LARGE.get(n, 1.0)          # les rondes sont larges : on étire le squelette, jamais le trait
        out[n] = [Trace([(x * f, y) for x, y in t.pts], t.plume, t.plie) if isinstance(t, Trace) else Trace([(p[0] * f, p[1]) for p in t]) for t in ts], w * f
        if deb:
            for t, neuf in zip(ts, list(out[n][0])):
                la = {tuple(p) for p in (t.pts if isinstance(t, Trace) else t)}
                for coeur, (arc, a0, a1, ou) in arcs:
                    if coeur in la: out[n][0].extend(epines([(x * f, y) for x, y in arc], a0, a1, neuf.plie, q, ou))
        if deb and n not in ('S', 'Eth', 'Lslash', 'Hbar', 'Oslash'): out[n][0].append(Trace(losange(*LOSANGE.get(n, (-84, 350)), 17), MAIGRE, raide(LOSANGE.get(n, (0, 350))[1])))
    return out
