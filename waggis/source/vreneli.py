#!/usr/bin/env python3
"""4. Vreneli : capitales au pinceau plat, penchées, d'un seul jet.

Le pinceau (W de large, E d'épais) est tenu à ANGLE degrés et glisse le long de traits dessinés à la main, en courbes
de Bézier : pleins en descendant, déliés à plat, bouts taillés par le pinceau. Puis toute la lettre penche de PENTE.

Les coordonnées de la table sont celles du CENTRE du pinceau, avant la pente : capitale de 0 à 100, donc un fût va
de y = 91,5 à y = 8,5 (le pinceau dépasse de 8,7 en haut et en bas, de 12,45 à gauche et à droite).

Un glyphe = une liste de traits. Un trait = une liste de tronçons (2 points : droit ; 3 : courbe simple ; 4 : Bézier),
précédée si besoin d'un réglage :  {'p': 0.6}        pinceau plus petit ;
                                    {'p': (1, 0.4)}   pinceau qui s'amenuise du début à la fin ;
                                    {'p': (.5, 1, .5)} fin, plein au milieu, fin ;
                                    {'a': 5}          pinceau tenu à un autre angle ;
                                    {'e': 1.4}        pinceau moins plat (un petit pinceau est plus rond qu'un grand).

Les petites capitales reprennent les mêmes tracés, resserrés, avec un pinceau presque aussi large : elles sont donc
plus noires, et quelques lettres sont retracées pour elles (table PETITES). Les accents sont dessinés autour de leur
ancre (0, 0), puis calés en hauteur.

  python3 -B vreneli.py        les contrôles : lettres validées intactes, jeu complet, blancs et pleins assez larges
"""
import math
from shapely import affinity
from shapely.geometry import LineString, MultiPoint, Polygon, box
from shapely.ops import unary_union
from geo import H, adoucir, bezier, chaine, longueurs, plume, polygones
from lettres import Structure, CORPS
from baton import ACCENTS


# ---------------------------------------------------------------------- l'arrondi de l'encre
def _compte(g):
    """Le nombre de morceaux et de blancs fermés d'une forme (sans les poussières que laisse parfois le calcul)."""
    ps = [q for q in polygones(g) if q.area > 0.05]
    return len(ps), sum(1 for q in ps for t in q.interiors if Polygon(t).area > 0.05)


def adoucit(g, saillants, rentrants):
    """Arrondit les angles comme de l'encre qui a coulé (geo.adoucir, tel quel : les lettres validées en dépendent au
    centième près), mais sans rien casser : si un trait fin disparaît, si un blanc se bouche ou si deux morceaux se
    soudent, on recommence avec un rayon plus petit."""
    n0 = _compte(g)
    for f in (1.0, 0.8, 0.62, 0.48, 0.36, 0.26, 0.18):
        o = adoucir(g, saillants * f, rentrants * f)
        if _compte(o) == n0:
            return o
    return g


# ---------------------------------------------------------------------- petites fonctions sur les traits
def _regle(trait):
    """Sépare le réglage d'un trait de ses tronçons."""
    if trait and isinstance(trait[0], dict):
        return trait[0], list(trait[1:])
    return {}, list(trait)


def _avec(trait, **regle):
    r, segs = _regle(trait)
    r = dict(r, **regle)
    return ([r] if r else []) + segs


def _change(traits, f):
    """Applique f(x, y) à tous les points."""
    out = []
    for tr in traits:
        r, segs = _regle(tr)
        out.append(([dict(r)] if r else []) + [tuple(f(*p) for p in s) for s in segs])
    return out


def dec(traits, dx=0.0, dy=0.0):
    return _change(traits, lambda x, y: (x + dx, y + dy))


def ech(traits, fx, fy=None, ox=0.0, oy=0.0):
    fy = fx if fy is None else fy
    return _change(traits, lambda x, y: (ox + (x - ox) * fx, oy + (y - oy) * fy))


def tourne(traits, cx, cy):
    """Demi-tour autour d'un point : le pinceau, lui, garde son angle."""
    return _change(traits, lambda x, y: (2 * cx - x, 2 * cy - y))


def fin(traits, f):
    """Les mêmes traits, au pinceau plus petit."""
    out = []
    for tr in traits:
        r, segs = _regle(tr)
        p = r.get('p', 1.0)
        p = tuple(v * f for v in p) if isinstance(p, tuple) else p * f
        out.append([dict(r, p=p)] + segs)
    return out


def moins_plat(traits, e):
    """Les mêmes traits, au pinceau moins plat."""
    return [_avec(tr, e=e) for tr in traits]


def tache(x, y, f=1.0, tire=2.0):
    """Une touche de pinceau : il se pose et glisse à peine. (x, y) : le milieu de la touche."""
    return [{'p': f}, ((x, y + tire / 2.0), (x + 0.4, y - tire / 2.0))]


def point(x, bas, f=1.0, tire=9.0):
    """Un point : le pinceau se pose et descend d'un rien, ce qui donne une touche trapue. bas : là où elle finit."""
    d = tire * f
    return tache(x, bas + d / 2.0 + 8.7 * f, f, d)


def rond(cx, cy, rx, ry, p=None, biais=0.0, e=None):
    """Une boucle fermée, tracée d'un seul geste en partant du haut (un rien de biais pour qu'elle ne soit pas parfaite)."""
    k = 0.5523
    b = biais
    segs = [((cx, cy + ry), (cx - rx * k, cy + ry + b), (cx - rx, cy + ry * k), (cx - rx, cy)),
            ((cx - rx, cy), (cx - rx, cy - ry * k), (cx - rx * k + b, cy - ry), (cx + b, cy - ry)),
            ((cx + b, cy - ry), (cx + rx * k, cy - ry - b), (cx + rx, cy - ry * k), (cx + rx, cy)),
            ((cx + rx, cy), (cx + rx, cy + ry * k), (cx + rx * k, cy + ry), (cx, cy + ry))]
    regle = dict(([('p', p)] if p else []) + ([('e', e)] if e else []))
    return ([regle] if regle else []) + segs


# ---------------------------------------------------------------------- la table des traits
T = {}

# -- les onze lettres de la planche validée (on n'y touche pas)
T['I'] = [[((13.5, 91.5), (13, 64), (12.6, 36), (13, 8.5))]]
T['L'] = [[((13.5, 91.5), (13, 64), (12.6, 36), (13, 12))],
          [((7, 9.5), (26, 8), (44, 8), (61, 11.5))]]
T['F'] = [[((13.5, 90), (13, 64), (12.6, 36), (13, 8.5))],
          [((7, 90.5), (26, 92), (44, 92.5), (62, 90))],
          [((12, 52), (26, 53), (38, 53.5), (51, 52.5))]]
T['E'] = [[((13.5, 90), (13, 64), (12.6, 36), (13, 10))],
          [((7, 90.5), (26, 92), (44, 92.5), (60, 90))],
          [((12, 52), (26, 53), (38, 53.5), (50, 52.5))],
          [((7, 9.5), (26, 8), (44, 8), (63, 11))]]
T['T'] = [[((2, 90), (26, 92), (52, 92.5), (78, 90.5))],
          [((40.5, 90), (40, 64), (39.6, 36), (40, 8.5))]]
T['U'] = [[((13.5, 91.5), (12.5, 50), (10, 7.5), (41, 7.5)), ((41, 7.5), (71, 7.5), (69.5, 50), (69, 91.5))]]
T['D'] = [[((13.5, 90), (13, 64), (12.6, 36), (13, 10))],
          [((6, 90.5), (46, 95), (79, 80), (79, 50)), ((79, 50), (79, 21), (46, 5), (6, 9.5))]]
T['O'] = [[((45, 92), (19, 92), (12.5, 70), (12.5, 50)), ((12.5, 50), (12.5, 29), (20, 7.5), (45, 7.5)),
           ((45, 7.5), (71, 7.5), (77.5, 30), (77.5, 50)), ((77.5, 50), (77.5, 70), (70, 92), (45, 92))]]
T['R'] = [[((13.5, 90), (13, 64), (12.6, 36), (13, 8.5))],
          [((6, 90.5), (40, 95), (68, 88), (68, 72)), ((68, 72), (68, 56), (46, 50), (14, 51))],
          [((38, 51), (48, 36), (60, 20), (72, 8.5))]]
T['A'] = [[((43, 91.5), (33, 63), (22, 35), (11, 8.5))],
          [((41, 91.5), (52, 63), (64, 35), (75, 8.5))],
          [((22, 33), (34, 34), (50, 35), (64, 34))]]
T['S'] = [[((68, 79), (60, 94), (20, 97), (16, 74)), ((16, 74), (12.5, 52), (71, 54), (72, 28)),
           ((72, 28), (73, 3), (28, 1), (11, 19))]]

# -- les autres capitales
A_LARGE = [[((43, 91.5), (32, 63), (20, 35), (8, 8.5))],            # un A aux jambes plus écartées et à la barre basse :
           [((41, 91.5), (53, 63), (66, 35), (78.5, 8.5))],         # pour les petits corps, où le blanc du A se boucherait
           [((20, 24), (34, 25), (51, 25.5), (67, 24.5))]]
T['B'] = [[((13.5, 90), (13.2, 64), (12.6, 36), (13, 10))],
          [((6, 90.5), (36, 94.5), (62, 89), (62, 74)), ((62, 74), (62, 60), (44, 53.5), (16, 54))],
          [((28, 54), (56, 54.5), (71, 46), (71, 32)), ((71, 32), (71, 14), (48, 5.5), (6, 9.5))]]
T['C'] = [[((71, 75), (66, 89), (54, 92.5), (45, 92)), ((45, 92), (20, 92), (12.5, 70), (12.5, 50)),
           ((12.5, 50), (12.5, 29), (21, 7.5), (46, 7.5)), ((46, 7.5), (58, 7.5), (67, 12), (73, 23.5))]]
T['G'] = [[((70, 78), (65, 90), (54, 93), (45, 92)), ((45, 92), (20, 92), (12.5, 70), (12.5, 50)),
           ((12.5, 50), (12.5, 29), (21, 7.5), (45, 7.5)), ((45, 7.5), (55, 7.5), (62, 9), (68, 12.5))],
          [((73.5, 47), (73, 36), (72.6, 24), (72.5, 11.5))],
          [((46, 46), (56, 47), (66, 47), (79, 45.5))]]
T['H'] = [[((13.5, 91.5), (13, 64), (12.5, 36), (13, 8.5))],
          [((68, 91.5), (67.4, 62), (67.2, 34), (67.5, 8.5))],
          [((12, 51), (30, 52.5), (50, 52.5), (68, 51.5))]]
T['J'] = [[((54, 91.5), (54.5, 60), (58, 8), (31, 7.5)), ((31, 7.5), (19, 7.5), (12, 14), (9.5, 27))]]
T['K'] = [[((13.5, 91.5), (13, 64), (12.6, 36), (13, 8.5))],
          [((64, 91.5), (50, 77), (36, 63), (20, 48))],
          [((31, 57), (43, 41), (57, 25), (72, 8.5))]]
T['M'] = [[((13.5, 90.5), (13, 64), (12.4, 36), (12.5, 8.5))],
          [((15, 90), (26, 67), (36, 45), (47.5, 23))],
          [((82, 90), (71, 67), (60, 45), (49.5, 23))],
          [((85, 90.5), (85.5, 64), (85.2, 36), (85.5, 8.5))]]
T['N'] = [[((13.5, 91.5), (13, 64), (12.5, 36), (13, 8.5))],
          [((15, 90), (32, 64), (50, 37), (67, 10))],
          [((69, 91.5), (68.5, 64), (68.2, 36), (68.5, 9.5))]]
T['P'] = [[((13.5, 90), (13, 64), (12.6, 36), (13, 8.5))],
          [((6, 90.5), (40, 95), (70, 88), (70, 70)), ((70, 70), (70, 52), (46, 46), (15, 47))]]
T['Q'] = T['O'] + [[((50, 27), (58, 17), (68, 7), (80, -3))]]
T['V'] = [[((10, 91.5), (20, 64), (31, 37), (42, 9.5))],
          [((75, 91.5), (64, 64), (54, 37), (43.5, 9.5))]]
T['W'] = [[((10, 91.5), (16, 64), (23, 37), (30, 9.5))],
          [((57, 87), (49, 62), (40, 36), (32, 9.5))],
          [((57, 88.5), (65, 62), (73, 36), (81, 9.5))],
          [((106, 91.5), (98, 64), (90, 37), (83, 9.5))]]
T['X'] = [[((12, 91.5), (31, 64), (51, 36), (71, 8.5))],
          [((70, 91.5), (51, 64), (31, 36), (11, 8.5))]]
T['Y'] = [[((10, 91.5), (20, 77), (30, 63), (41, 49))],
          [((74, 91.5), (63, 77), (52, 63), (42, 49))],
          [((41.5, 52), (41.2, 38), (41, 24), (41.5, 8.5))]]
T['Z'] = [[((8, 90.5), (28, 92.5), (50, 92), (71, 90))],
          [{'a': 4}, ((70, 87), (52, 62), (32, 36), (13, 12))],
          [((7, 9.5), (28, 8), (50, 8.5), (74, 11))]]

# -- les lettres en plus
T['AE'] = [[((46, 91.5), (33, 63), (18, 35), (4, 8.5))],
           [((60.5, 90), (60, 64), (59.6, 36), (60, 10))],
           [((48, 90.5), (68, 92), (86, 92.5), (105, 90))],
           [((59, 52), (72, 53), (84, 53.5), (96, 52.5))],
           [((54, 9.5), (72, 8), (90, 8), (109, 11))],
           [((18, 32), (30, 33), (46, 33.5), (60, 33))]]
T['OE'] = [[((62, 92), (24, 93), (12.5, 72), (12.5, 50)), ((12.5, 50), (12.5, 28), (24, 6.5), (62, 7.5))],
           [((66.5, 90), (66, 64), (65.6, 36), (66, 10))],
           [((60, 90.5), (78, 92), (96, 92.5), (112, 90))],
           [((65, 52), (78, 53), (90, 53.5), (103, 52.5))],
           [((60, 9.5), (78, 8), (98, 8), (116, 11))]]
T['Oslash'] = T['O'] + [[{'p': 0.5}, ((82, 101), (60, 68), (30, 32), (8, -1))]]
T['Eth'] = T['D'] + [[{'p': 0.8}, ((-6, 51), (6, 52.5), (20, 52.5), (34, 51.5))]]
T['Thorn'] = [[((13.5, 91.5), (13, 64), (12.6, 36), (13, 8.5))],
              [((8, 75.5), (42, 79), (68, 71), (68, 53.5)), ((68, 53.5), (68, 37), (46, 31), (15, 32))]]
T['Lslash'] = T['L'] + [[{'p': 0.8}, ((-4, 41), (8, 47), (20, 55), (32, 63))]]
T['Hbar'] = T['H'] + [[{'p': 0.5}, ((-4, 76), (24, 77.5), (56, 77.5), (84, 76))]]
T['Germandbls'] = [[((13, 8.5), (12.6, 30), (12.8, 52), (13, 68)), ((13, 68), (13, 86), (26, 93), (40, 92.5)),
                    ((40, 92.5), (56, 92), (64, 85), (63, 75)), ((63, 75), (62, 65), (56, 59), (50, 56))],
                   [((49, 56), (65, 56.5), (76, 45), (76, 31)), ((76, 31), (76, 15), (63, 7.5), (49, 8.5))]]

# -- les chiffres
T['zero'] = [[((36, 92), (18, 92), (12.5, 70), (12.5, 50)), ((12.5, 50), (12.5, 29), (19, 7.5), (37, 7.5)),
              ((37, 7.5), (55, 7.5), (61, 30), (61, 50)), ((61, 50), (61, 71), (54, 92), (36, 92))]]
T['one'] = [[{'p': 0.85}, ((9, 73), (17, 79), (26, 86), (34, 92))],
            [((35.5, 91.5), (35, 64), (34.6, 36), (35, 8.5))]]
T['two'] = [[((12, 72), (14, 88), (26, 93), (38, 92.5)), ((38, 92.5), (53, 92), (62, 84), (62, 72)),
             ((62, 72), (62, 52), (30, 38), (11, 12))],
            [((7, 9.5), (26, 8), (46, 8.5), (67, 11))]]
T['three'] = [[((11, 79), (17, 91), (29, 93), (38, 92.5)), ((38, 92.5), (52, 92), (60, 85), (60, 74.5)),
               ((60, 74.5), (60, 61), (48, 55), (31, 54.5))],
              [((31, 54), (51, 54.5), (64, 46), (64, 31)), ((64, 31), (64, 14), (50, 7.5), (36, 7.5)),
               ((36, 7.5), (22, 7.5), (13, 13), (9, 24))]]
T['four'] = [[((47.5, 91), (35, 71), (20.5, 52), (8, 33))],
             [((3, 30), (25, 31.5), (50, 31.5), (76, 30))],
             [((54.5, 91.5), (54, 64), (53.6, 36), (54, 8.5))]]
T['five'] = [[((17, 90), (16.6, 78), (16.2, 66), (15.5, 54))],
             [((16, 90.5), (30, 92), (44, 92.5), (61, 90))],
             [((13, 55), (30, 62.5), (63, 62), (63, 34)), ((63, 34), (63, 14), (46, 7.5), (34, 7.5)),
              ((34, 7.5), (22, 7.5), (13, 13), (9, 23))]]
T['six'] = [[((60, 81), (54, 92), (40, 94), (33, 92)), ((33, 92), (17, 88), (12.5, 64), (12.5, 40)),
             ((12.5, 40), (12.5, 20), (22, 7.5), (37, 7.5)), ((37, 7.5), (52, 7.5), (61.5, 17), (61.5, 31)),
             ((61.5, 31), (61.5, 46), (50, 55.5), (36, 55.5)), ((36, 55.5), (26, 55.5), (19, 51), (15, 44))]]
T['seven'] = [[((8, 90.5), (26, 92.5), (46, 92), (67, 90))],
              [{'a': 8}, ((66, 87), (54, 62), (42, 36), (33, 9))]]
T['eight'] = [[((59, 76), (58.5, 87), (49, 92.5), (38, 92.5)), ((38, 92.5), (25, 92.5), (15.5, 85.5), (15.5, 75.5)),
               ((15.5, 75.5), (15.5, 64), (28, 58), (38, 51.5)), ((38, 51.5), (49, 44.5), (64, 40), (64, 28.5)),
               ((64, 28.5), (64, 15), (52, 7.5), (37.5, 7.5)), ((37.5, 7.5), (22, 7.5), (10.5, 16), (10.5, 29)),
               ((10.5, 29), (10.5, 41), (26, 45), (36.5, 51.5)), ((36.5, 51.5), (47, 58), (59, 64.5), (59, 76))]]
T['nine'] = [[((12.5, 21), (19, 9.5), (32, 6.5), (40.5, 8.5)), ((40.5, 8.5), (56, 12.5), (62, 36), (62, 60)),
              ((62, 60), (62, 80), (52.5, 92.5), (37.5, 92.5)), ((37.5, 92.5), (22, 92.5), (12.5, 83.5), (12.5, 69.5)),
              ((12.5, 69.5), (12.5, 54.5), (23, 45), (37, 45)), ((37, 45), (47, 45), (54.5, 49.5), (59, 57))]]

# -- la ponctuation
T['period'] = [point(13, 0)]
T['comma'] = [[{'p': (1.0, 1.0, 0.4)}, ((14, 17.5), (14.5, 12.5), (14.6, 8), (13.6, 3)), ((13.6, 3), (12.6, -3), (9.5, -8), (4.5, -13))]]
T['colon'] = [point(13, 0), point(13.4, 46, 0.97)]
T['semicolon'] = T['comma'] + [point(14, 46.5)]
T['ellipsis'] = [point(13, 0), point(48, -0.4, 0.97), point(83.5, 0.3, 1.02)]
T['periodcentered'] = [point(13, 35.5, 0.95)]
T['bullet'] = [[{'p': 1.12}, ((16, 56.5), (16.5, 41))]]
T['exclam'] = [[{'p': (1.0, 0.62)}, ((14, 91.5), (14, 74), (13.6, 57), (13.4, 41))], point(13, 0)]
T['exclamdown'] = tourne(T['exclam'], 13.5, 50)
T['question'] = [[{'p': (1.0, 1.0, 0.74)}, ((12, 75), (14, 89), (27, 93.5), (38, 92.5)), ((38, 92.5), (52, 92), (60, 84), (60, 73)),
                  ((60, 73), (60, 60), (41, 58), (39, 42.5))],
                 point(37.5, 0)]
T['questiondown'] = tourne(T['question'], 36, 50)
T['hyphen'] = [[((11, 44), (18, 45.5), (25, 45.5), (33, 44.5))]]
T['endash'] = [[((10, 44), (24, 45.5), (38, 45.5), (53, 44.5))]]
T['emdash'] = [[((10, 44), (36, 45.8), (64, 45.6), (90, 44.4))]]
T['underscore'] = [[{'p': 0.72}, ((7, -13), (24, -12), (42, -12), (60, -13))]]
T['quotesingle'] = [[{'p': (0.84, 0.5)}, ((12, 91), (12, 84), (11.6, 77), (11, 70))]]
T['quotedbl'] = T['quotesingle'] + fin(dec(T['quotesingle'], 25.5, 0.6), 0.96)
T['quoteright'] = dec(T['comma'], 0, 73.8)
T['quoteleft'] = tourne(T['quoteright'], 10, 78.6)
T['quotesinglbase'] = T['comma']
T['quotedblright'] = T['quoteright'] + fin(dec(T['quoteright'], 30.5, 0.5), 0.96)
T['quotedblleft'] = fin(T['quoteleft'], 0.96) + dec(T['quoteleft'], 30, 0.5)
T['quotedblbase'] = T['comma'] + fin(dec(T['comma'], 30.5, 0.4), 0.96)
T['guilsinglleft'] = [[{'p': 0.66}, ((30, 68), (24, 61), (17, 54), (10, 47))],
                      [{'p': 0.62}, ((10, 47), (17, 40), (24, 33), (31, 26))]]
T['guillemotleft'] = fin(T['guilsinglleft'], 0.95) + dec(T['guilsinglleft'], 29, 0.5)
T['guilsinglright'] = [[{'p': 0.62}, ((10, 68), (17, 61), (24, 54), (31, 47))],
                       [{'p': 0.66}, ((31, 47), (24, 40), (17, 33), (10, 26))]]
T['guillemotright'] = T['guilsinglright'] + fin(dec(T['guilsinglright'], 29.5, -0.5), 0.95)
T['parenleft'] = [[{'p': (0.5, 0.7, 0.5)}, ((33, 104), (16, 85), (10, 62), (10, 44)), ((10, 44), (10, 24), (17, 4), (34, -15))]]
T['parenright'] = [[{'p': (0.5, 0.7, 0.5)}, ((9, 104), (26, 85), (32, 62), (32, 44)), ((32, 44), (32, 24), (25, 4), (8, -15))]]
T['bracketleft'] = [[{'p': 0.62}, ((12, 102), (11.6, 64), (11.4, 24), (12, -13))],
                    [{'p': 0.62}, ((9, 102.5), (17, 103.5), (25, 103.5), (33, 102.5))],
                    [{'p': 0.62}, ((9, -13.5), (17, -14), (25, -14), (34, -12.5))]]
T['bracketright'] = [[{'p': 0.62}, ((31, 102), (30.6, 64), (30.4, 24), (31, -13))],
                     [{'p': 0.62}, ((8, 102.5), (16, 103.5), (24, 103.5), (33, 102.5))],
                     [{'p': 0.62}, ((7, -13.5), (16, -14), (24, -14), (33, -12.5))]]
T['braceleft'] = [[{'p': 0.56}, ((37, 104), (25, 104), (22, 97), (22, 84)), ((22, 84), (22, 62), (21, 48), (8, 45)),
                   ((8, 45), (21, 42), (22, 28), (22, 7)), ((22, 7), (22, -7), (25, -14), (38, -14))]]
T['braceright'] = [[{'p': 0.56}, ((7, 104), (19, 104), (22, 97), (22, 84)), ((22, 84), (22, 62), (23, 48), (36, 45)),
                    ((36, 45), (23, 42), (22, 28), (22, 7)), ((22, 7), (22, -7), (19, -14), (6, -14))]]
T['slash'] = [[{'p': 0.62}, ((50, 104), (36, 66), (22, 26), (8, -13))]]
T['backslash'] = [[{'p': 0.6}, ((8, 104), (22, 66), (36, 26), (50, -13))]]
T['bar'] = [[{'p': 0.6}, ((12, 105), (11.6, 66), (11.4, 26), (12, -15))]]
T['asterisk'] = [[{'p': 0.5}, ((29, 96), (28.6, 84), (28.4, 72), (29, 58))],
                 [{'p': 0.48}, ((9, 88), (22, 81.5), (35, 74), (48, 67))],
                 [{'p': 0.56}, ((48, 88), (35, 81), (22, 73.5), (9, 67))]]
T['numbersign'] = [[{'p': 0.54}, ((31, 95), (28, 66), (25, 36), (22, 5))],
                   [{'p': 0.54}, ((62, 95), (59, 66), (56, 36), (53, 5))],
                   [{'p': 0.6}, ((7, 66), (30, 67.5), (56, 67.5), (80, 66))],
                   [{'p': 0.6}, ((3, 34), (26, 35.5), (52, 35.5), (76, 34))]]

# -- les signes
T['ampersand'] = [[{'p': 0.76}, ((80, 47), (77, 22), (57, 7.5), (37, 7.5)), ((37, 7.5), (19, 7.5), (10.5, 17), (10.5, 28)),
                   ((10.5, 28), (10.5, 44), (28, 52), (40, 61)), ((40, 61), (50, 68), (57, 75), (57, 81)),
                   ((57, 81), (57, 90), (49, 93.5), (41, 93.5)), ((41, 93.5), (31, 93.5), (25, 88), (25, 80)),
                   ((25, 80), (25, 68), (35, 58), (47, 44)), ((47, 44), (59, 30), (71, 18), (86, 6))]]
T['at'] = [rond(47, 44, 15.5, 18, 0.42, 0.6, e=1.3),
           [{'p': 0.42, 'e': 1.3}, ((64.5, 63), (64, 46), (63, 31), (71, 27.5)), ((71, 27.5), (83, 24), (93, 34), (94, 49)),
            ((94, 49), (96, 77), (77, 96.5), (50, 95.5)), ((50, 95.5), (22, 94.5), (6, 72), (6, 44)),
            ((6, 44), (6, 14), (26, -6.5), (52, -6.5)), ((52, -6.5), (66, -6.5), (78, -2), (86, 6))]]
T['percent'] = [rond(19, 73, 12.5, 18, 0.5, 0.5, e=1.2), rond(73, 27, 12.5, 18, 0.5, -0.5, e=1.2),
                [{'p': 0.5}, ((70, 97), (56, 66), (38, 34), (22, 3))]]
T['plus'] = [[{'p': 0.62}, ((38.5, 79), (38, 60), (37.6, 38), (38, 17))],
             [{'p': 0.66}, ((7, 47), (26, 48.5), (50, 48.5), (69, 47.5))]]
T['minus'] = [[{'p': 0.66}, ((7, 47), (26, 48.5), (50, 48.5), (69, 47.5))]]
T['multiply'] = [[{'p': 0.6}, ((13, 73), (29, 57), (46, 40), (62, 23))],
                 [{'p': 0.66}, ((62, 73), (46, 57), (29, 40), (13, 23))]]
T['divide'] = [[{'p': 0.66}, ((7, 47), (26, 48.5), (50, 48.5), (69, 47.5))], point(38, 64, 0.6), point(38.6, 13.5, 0.6)]
T['equal'] = [[{'p': 0.6}, ((7, 59), (26, 60.5), (50, 60.5), (69, 59.5))],
              [{'p': 0.6}, ((7, 36), (26, 37.2), (50, 37.4), (69, 36.2))]]
T['less'] = [[{'p': 0.66}, ((66, 77), (48, 67), (30, 57), (11, 48))],
             [{'p': 0.6}, ((11, 48), (30, 39), (48, 29), (67, 19))]]
T['greater'] = [[{'p': 0.6}, ((10, 77), (28, 67), (46, 57), (65, 48))],
                [{'p': 0.66}, ((65, 48), (46, 39), (28, 29), (9, 19))]]
T['asciicircum'] = [[{'p': 0.56}, ((34, 94), (26, 84), (18, 73), (10, 62))],
                    [{'p': 0.5}, ((34, 94), (42, 84), (50, 73), (58, 62))]]
T['asciitilde'] = [[{'p': 0.6}, ((9, 42), (20, 60), (34, 59), (42, 49)), ((42, 49), (50, 39), (63, 37), (76, 55))]]
T['degree'] = [rond(21, 80, 12, 13, 0.42, 0.4, e=1.3)]
T['dollar'] = T['S'] + [[{'p': 0.42}, ((45, 110), (44, 72), (43, 30), (41, -9))]]
T['cent'] = ech(T['C'], 0.76, 0.76) + [[{'p': 0.42}, ((38, 89), (36, 56), (34, 24), (32, -11))]]
T['sterling'] = [[((66, 76), (60, 92), (41, 95), (33, 88)), ((33, 88), (23, 79), (28, 60), (27, 44)),
                  ((27, 44), (26, 28), (22, 17), (11, 10))],
                 [((6, 9.5), (26, 6.5), (46, 12), (69, 9.5))],
                 [{'p': 0.72}, ((7, 50), (20, 51.5), (36, 51.5), (51, 50.5))]]
# le ¥ : sa propre fourche, plus haute que celle du Y, pour que les deux barres restent libres sous elle
T['yen'] = [[((10, 91.5), (20, 79), (30, 67), (41, 55))],
            [((74, 91.5), (63, 79), (52, 67), (42, 55))],
            [((41.5, 58), (41.2, 42), (41, 26), (41.5, 8.5))],
            [{'p': 0.5}, ((15, 34.5), (32, 36), (52, 36), (69, 35))],
            [{'p': 0.5}, ((15, 17.5), (32, 18.7), (52, 18.9), (69, 17.9))]]
T['Euro'] = T['C'] + [[{'p': 0.5}, ((-3, 59), (14, 60.5), (34, 60.5), (53, 59.5))],
                      [{'p': 0.5}, ((-5, 40), (12, 41.5), (30, 41.5), (48, 40.5))]]
T['section'] = [[{'p': 0.62}, ((48, 96), (42, 106), (18, 106), (17, 92)), ((17, 92), (16, 76), (53, 72), (53, 54)),
                 ((53, 54), (53, 42), (40, 36), (30, 36))],
                [{'p': 0.62}, ((34, 70), (22, 70), (11, 64), (11, 52)), ((11, 52), (11, 34), (48, 30), (47, 14)),
                 ((47, 14), (46, 0), (22, 0), (16, 10))]]
T['paragraph'] = [[{'p': 0.62}, ((50, 97), (49.6, 62), (49.4, 24), (50, -13))],
                  [{'p': 0.62}, ((74, 97), (73.6, 62), (73.4, 24), (74, -13))],
                  [{'p': 0.62}, ((44, 97.5), (56, 98.5), (66, 98.5), (79, 97.5))],
                  [((40, 95), (14, 95), (9, 82), (9, 73)), ((9, 73), (9, 62), (16, 51), (42, 51))],
                  [((30, 86), (27, 78), (27, 68), (31, 60))],
                  [((38, 86), (37, 77), (37, 68), (38.5, 61))]]
T['copyright'] = [rond(52, 50, 47, 47.5, 0.36, 0.8, e=1.6)] + fin(dec(ech(T['C'], 0.50, 0.50), 30.5, 25), 0.42)
T['registered'] = [rond(52, 50, 47, 47.5, 0.36, 0.8, e=1.6)] + fin(dec(ech(T['R'], 0.50, 0.50), 33, 25), 0.42)
T['trademark'] = fin(dec(ech(T['T'], 0.5, 0.5), 0, 51), 0.42) + fin(dec(ech(T['M'], 0.5, 0.5), 48, 51), 0.42)
T['ordfeminine'] = (fin(dec(ech(A_LARGE, 0.56, 0.54), 0, 48), 0.42)
                    + [[{'p': 0.44}, ((8, 37), (20, 38), (32, 38), (48, 37.4))]])
T['ordmasculine'] = (moins_plat(fin(dec(ech(T['O'], 0.54, 0.52), 0, 49), 0.44), 1.3)
                     + [[{'p': 0.44}, ((9, 37), (22, 38), (34, 38), (47, 37.4))]])

# -- les accents, autour de l'ancre (0, 0) : la hauteur est recalée après coup (voir _cale)
# l'aigu et le double aigu : des traits qui montent, longs et fins, pour ne pas se confondre avec le point et le tréma
T['acutecomb'] = [[{'p': (0.72, 0.42)}, ((6, 28.5), (3, 24), (-0.5, 19), (-4, 14.5))]]
T['gravecomb'] = [[{'p': (0.74, 0.46)}, ((-7.5, 24.5), (-3.8, 21.4), (0, 18.2), (3.8, 15))]]
T['uni030B'] = [[{'p': (0.6, 0.36)}, ((-7, 27.5), (-9.8, 23.4), (-12.6, 19.2), (-15.5, 15))],
                [{'p': (0.6, 0.36)}, ((19, 28), (16.2, 23.9), (13.3, 19.7), (10.5, 15.5))]]
T['uni0302'] = [[{'p': 0.64}, ((-0.5, 27), (-7, 22.6), (-14, 17.6), (-21, 13))],
                [{'p': 0.58}, ((0.5, 27.4), (8, 23.4), (15, 18.8), (22, 14.5))]]
T['uni030C'] = [[{'p': 0.58}, ((-21.5, 28), (-14.5, 23.6), (-7.5, 19), (-0.5, 14.8))],
                [{'p': 0.64}, ((21, 27.5), (14, 23), (7, 18.6), (0.5, 14.5))]]
T['uni0308'] = [tache(-15, 20, 0.72, 6.0), tache(15.5, 20.6, 0.72, 6.0)]
T['uni0307'] = [tache(0, 21, 0.82, 6.5)]
T['uni0304'] = [[{'p': 0.7}, ((-17, 19), (-6, 20.2), (6, 20.2), (17, 19.4))]]
T['tildecomb'] = [[{'p': 0.58}, ((-22, 15.5), (-15, 28), (-5, 26), (0, 20)), ((0, 20), (5, 14), (15, 12.5), (22, 24.5))]]
T['uni0306'] = [[{'p': 0.58}, ((-19, 28), (-16, 12), (13, 11), (19.5, 29.5))]]
T['uni030A'] = [rond(0, 22, 10.6, 10, 0.38, 0.3, e=1.5)]
T['uni0326'] = [[{'p': (0.8, 0.36)}, ((2, -16), (3, -21), (1, -28), (-6, -34))]]
T['uni0327'] = [[{'p': 0.46}, ((4, 5), (2, 0), (0.5, -4), (0, -8)), ((0, -8), (12, -8.5), (14.5, -22), (3, -23.5)),
                 ((3, -23.5), (-4, -24.3), (-9, -22.5), (-13, -18.5))]]
T['uni0328'] = [[{'p': 0.46}, ((3, 4), (-8, -4), (-13, -16), (-3, -20.5)), ((-3, -20.5), (4, -23.5), (11, -21.5), (17, -16))]]
T['caron.alt'] = [[{'p': (0.66, 0.4)}, ((9, -7), (8, -13), (6, -20), (3, -26))]]

# -- petites capitales : les lettres dont le blanc se boucherait sont retracées (mêmes coordonnées que les capitales)
PETITES = {}
PETITES['A'] = A_LARGE[:2] + [[{'p': 0.86}] + A_LARGE[2]]
PETITES['G'] = [[((69, 82), (64, 92), (54, 93.5), (45, 92)), ((45, 92), (20, 92), (12.5, 70), (12.5, 50)),
                 ((12.5, 50), (12.5, 29), (21, 7.5), (45, 7.5)), ((45, 7.5), (55, 7.5), (62, 9), (68, 12.5))],
                [((73.5, 42), (73, 33), (72.6, 22), (72.5, 11.5))],
                [((51, 41), (60, 42), (69, 42), (79.5, 40.5))]]
PETITES['AE'] = [[((44, 91.5), (30, 63), (12, 35), (-3, 8.5))],
                 [((60.5, 90), (60, 64), (59.6, 36), (60, 10))],
                 [((48, 90.5), (68, 92), (86, 92.5), (105, 90))],
                 [((59, 52), (72, 53), (84, 53.5), (96, 52.5))],
                 [((54, 9.5), (72, 8), (90, 8), (109, 11))],
                 [{'p': 0.8}, ((10, 22), (28, 23), (46, 23.5), (60, 23))]]
PETITES['M'] = [[((13.5, 90.5), (13, 64), (12.4, 36), (12.5, 8.5))],
                [((15, 90), (27, 67), (38, 45), (50, 22))],
                [((87, 90), (75, 67), (64, 45), (52, 22))],
                [((90, 90.5), (90.5, 64), (90.2, 36), (90.5, 8.5))]]
# le ħ : la traverse un peu plus bas, la barre plus haut, pour qu'un vrai blanc tienne entre les deux
PETITES['Hbar'] = T['H'][:2] + [[{'p': 0.86}, ((12, 46), (30, 47.5), (50, 47.5), (68, 46.5))],
                                [{'p': 0.5}, ((-4, 78), (24, 79.5), (56, 79.5), (84, 78))]]

DESSUS = ('gravecomb', 'acutecomb', 'uni0302', 'tildecomb', 'uni0304', 'uni0306', 'uni0307', 'uni0308', 'uni030A', 'uni030B',
          'uni030C')


# ---------------------------------------------------------------------- la structure
class Vreneli(Structure):
    """4. Capitales au pinceau plat, d'un seul jet : pleins en descendant, déliés à plat, bouts taillés par le pinceau."""
    nom = 'vreneli'
    W, E, ANGLE, PENTE = 23.0, 9.5, 22.0, 7.0
    doux = (2.6, 1.6)
    PETIT_PLUME = 0.95          # le pinceau des petites capitales, par rapport à celui des capitales
    PETIT_LARGE = 1.04          # elles sont un peu plus larges qu'une simple réduction
    G_HAUT = 13.5               # blanc entre une lettre et son accent du dessus : l'ombre de l'accent y tient presque entière
    G_BAS = 13.5                # blanc entre une lettre et sa virgule souscrite : l'ombre de la lettre s'arrête juste au-dessus
    BLANC = 13.5                # blanc entre le fût du L et son caron en apostrophe : l'ombre du fût passe entre les deux
    TRAITS = T

    def __init__(self):
        self._deja = {}                                   # les formes déjà tracées

    # -- le pinceau
    def demi(self, f=1.0, angle=None):
        """La moitié de l'encombrement du pinceau : (en largeur, en hauteur)."""
        a = math.radians(self.ANGLE if angle is None else angle)
        return ((self.W * abs(math.cos(a)) + self.E * abs(math.sin(a))) * f / 2.0,
                (self.W * abs(math.sin(a)) + self.E * abs(math.cos(a))) * f / 2.0)

    def graisse(self):
        """La largeur d'un fût."""
        return 2 * self.demi()[0]

    def blanc(self):
        return self.BLANC

    def _pied(self, g, x):
        """La hauteur du bas de l'encre à l'abscisse x (les pieds sont taillés en biais : ils ne touchent pas tous le sol)."""
        coupe = g.intersection(LineString([(x, -40), (x, 40)]))
        return min(max(coupe.bounds[1], 0.0), 9.0) if not coupe.is_empty else 0.0

    def ancres(self, g, petit=False):
        """Les points d'attache d'une forme : haut (accents du dessus), bas (cédille, virgule), ogonek, coin (caron du Ľ).
        Les lettres penchent : on mesure l'encre là où l'accent se pose, tout en haut ou au pied, et l'accent, penché
        lui aussi autour de son ancre, continue la pente. L'ogonek part du bas de l'encre, là où il s'accroche."""
        gr = self.graisse()
        h = self.hauteur(petit)
        b = g.bounds
        haut = g.intersection(box(b[0] - 1, h * 0.90, b[2] + 1, h + 30))
        bas = g.intersection(box(b[0] - 1, -30, b[2] + 1, h * 0.10))
        bh = haut.bounds if not haut.is_empty else b
        bb = bas.bounds if not bas.is_empty else b
        xo = max(bb[2] - gr * 0.40, (bb[0] + bb[2]) / 2)
        return {'haut': ((bh[0] + bh[2]) / 2, h),
                'bas': ((bb[0] + bb[2]) / 2, 0.0),
                'ogonek': (xo, self._pied(g, xo)),
                'coin': (bh[2], h)}

    def pose(self, nom):
        """Une marque flottante du dessus se pose à la hauteur d'une petite capitale, comme l'accent qui chasse :
        laissée à zéro, elle tomberait au pied de la lettre d'avant, noyée dans son encre."""
        rec = super().pose(nom)
        if rec['sorte'] == 'accent' and rec['dessin'] in DESSUS:
            rec['dy'] = self.hauteur('pet')
        return rec

    def _points(self, segs):
        morceaux = []
        for s in segs:
            if len(s) == 2:
                morceaux.append([s[0], s[1]])
            elif len(s) == 3:
                p0, c, p1 = s
                morceaux.append(bezier(p0, (p0[0] + (c[0] - p0[0]) * 2 / 3, p0[1] + (c[1] - p0[1]) * 2 / 3),
                                       (p1[0] + (c[0] - p1[0]) * 2 / 3, p1[1] + (c[1] - p1[1]) * 2 / 3), p1, n=22))
            else:
                morceaux.append(bezier(*s, n=22))
        return chaine(*morceaux)

    def _coup(self, pts, p, q, angle, e=1.0):
        """Un coup de pinceau le long des points. p : taille du pinceau (nombre, ou début → [milieu →] fin) ;
        q : taille d'ensemble ; e : épaisseur en plus (pinceau moins plat)."""
        if not isinstance(p, tuple):
            return plume(pts, self.W * p * q, self.E * p * q * e, angle)
        s = longueurs(pts)
        tot = s[-1] or 1.0
        if len(p) == 2:
            fs = [p[0] + (p[1] - p[0]) * v / tot for v in s]
        else:
            fs = [(p[0] + (p[1] - p[0]) * (v / tot) * 2) if v < tot / 2 else (p[1] + (p[2] - p[1]) * (v / tot - 0.5) * 2) for v in s]
        a = math.radians(angle)
        ux, uy = math.cos(a) * self.W * q / 2, math.sin(a) * self.W * q / 2
        vx, vy = -math.sin(a) * self.E * q * e / 2, math.cos(a) * self.E * q * e / 2
        coins = [(ux + vx, uy + vy), (ux - vx, uy - vy), (-ux - vx, -uy - vy), (-ux + vx, -uy + vy)]
        morceaux = []
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            m = MultiPoint([(x0 + cx * fs[i], y0 + cy * fs[i]) for cx, cy in coins]
                           + [(x1 + cx * fs[i + 1], y1 + cy * fs[i + 1]) for cx, cy in coins]).convex_hull
            if m.geom_type == 'Polygon':
                morceaux.append(m)
        return unary_union(morceaux)

    def _carte(self, lignes):
        """Pour une petite capitale : où va chaque point du tracé. Le squelette rétrécit, le pinceau presque pas."""
        hx, hy = self.demi()
        f, q = CORPS['pet'], self.PETIT_PLUME
        xs = [x for l in lignes for x, y in l]
        x0, x1 = min(xs), max(xs)
        xr = x1 - x0
        ky = (H * f - 2 * q * hy) / (H - 2 * hy)
        kx = (f * self.PETIT_LARGE * (xr + 2 * hx) - 2 * q * hx) / xr if xr > 12 else f
        return lambda p: ((p[0] - x0) * kx, q * hy + (p[1] - hy) * ky)

    # -- les formes
    def lignes(self, dessin, corps='cap'):
        """Les traits d'un dessin, penchés : liste de (points, taille du pinceau, angle du pinceau, épaisseur en plus)."""
        traits = self.TRAITS[dessin]
        if corps != 'cap' and dessin in PETITES:
            traits = PETITES[dessin]
        brutes = []
        for tr in traits:
            r, segs = _regle(tr)
            brutes.append((self._points(segs), r.get('p', 1.0), r.get('a', self.ANGLE), r.get('e', 1.0)))
        if corps != 'cap' and dessin not in ACCENTS:
            carte = self._carte([b[0] for b in brutes])
            brutes = [([carte(p) for p in pts], p_, a, e) for pts, p_, a, e in brutes]
        k = math.tan(math.radians(self.PENTE))
        return [([(x + y * k, y) for x, y in pts], p_, a, e) for pts, p_, a, e in brutes]

    def brut(self, dessin, corps='cap'):
        """La forme d'un dessin. Corps : 'cap' ou 'pet' ('court' se dessine comme 'pet') ; un accent n'a qu'une taille."""
        corps = 'cap' if (corps == 'cap' or dessin in ACCENTS) else 'pet'
        if (dessin, corps) not in self._deja:
            self._deja[(dessin, corps)] = self._trace(dessin, corps)
        return self._deja[(dessin, corps)]

    def _trace(self, dessin, corps):
        q = self.PETIT_PLUME if corps == 'pet' else 1.0
        lignes = self.lignes(dessin, corps)
        g = unary_union([self._coup(pts, p, q, a, e) for pts, p, a, e in lignes])
        # l'arrondi suit la taille du pinceau : un signe au pinceau fin s'arrondit moins
        tailles = [max(p) if isinstance(p, tuple) else p for _, p, _, _ in lignes]
        leger = min(1.0, max(0.42, max(tailles)))
        g = adoucit(g, self.doux[0] * leger, self.doux[1] * leger)
        if dessin in ACCENTS:
            g = self._cale(dessin, g)
        return g

    def _cale(self, dessin, g):
        """Met un accent à sa place par rapport à l'ancre (0, 0)."""
        b = g.bounds
        if dessin in DESSUS:
            return affinity.translate(g, 0, self.G_HAUT - b[1])
        if dessin == 'uni0326':
            return affinity.translate(g, 0, -self.G_BAS - b[3])
        if dessin == 'caron.alt':
            return affinity.translate(g, -b[0], -b[3])
        return g


# ---------------------------------------------------------------------- contrôles
def controle():
    """Les onze lettres validées n'ont pas bougé ; tout le jeu se dessine ; blancs et pleins tiennent à l'encrage."""
    import jeu
    from structures import Pinceau
    v, ref = Vreneli(), Pinceau()
    for c in 'ILFETUDORAS':
        d = v.forme(c).symmetric_difference(ref.lettre(c)[0]).area
        print('  %s %s' % (c, 'identique' if d < 1e-3 else 'DIFFERENT (%.3f)' % d))
    lettres = jeu.MAJ + list(jeu.PLUS.values())
    manque = [n for n in lettres + jeu.CHIFFRES + jeu.SIGNES + list(ACCENTS) if n not in T]
    print('dessins manquants :', manque or 'aucun')
    rate, haut, bas = [], (0.0, ''), (0.0, '')
    for n in jeu.GLYPHES:
        try:
            g = v.glyphe(n)
        except Exception as e:                           # on veut la liste complète
            rate.append((n, type(e).__name__, str(e)[:60]))
            continue
        if g is not None:
            haut, bas = max(haut, (g.bounds[3], n)), min(bas, (g.bounds[1], n))
    print('glyphes : %d, ratés : %s' % (len(jeu.GLYPHES), rate or 'aucun'))
    print('le plus haut : %s (%.1f) ; le plus bas : %s (%.1f)' % (haut[1], haut[0], bas[1], bas[0]))

    def rond_inscrit(trou):
        r = 0.0
        while r < 12 and not trou.buffer(-(r + 0.25)).is_empty:
            r += 0.25
        return 2 * r
    serres, petits, maigres = [], [], []
    for n in sorted(T):
        for corps in ('cap', 'pet'):
            if corps == 'pet' and n not in lettres:
                continue
            g = v.forme(n, corps)
            nom = n + ('.pet' if corps == 'pet' else '')
            if _compte(g.buffer(2.5).buffer(-2.5)) != _compte(g):
                serres.append(nom)
            if _compte(g.buffer(-2.5).buffer(2.5)) != _compte(g):
                maigres.append(nom)
            petits += ['%s:%.1f' % (nom, d) for d in (rond_inscrit(Polygon(tr)) for q in polygones(g) for tr in q.interiors)
                       if d < 7.0]
    print('blancs de moins de 5 unités :', serres or 'aucun')
    print('blancs fermés où ne tient pas un rond de 7 :', petits or 'aucun')
    print('pleins de moins de 5 unités :', maigres or 'aucun')


if __name__ == '__main__':
    controle()
