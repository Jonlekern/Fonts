#!/usr/bin/env python3
"""Les six structures de lettres (les squelettes), avant l'encre."""
import math
import geo
from geo import (H, Bloc, adoucir, union, rect, poly, bezier, chaine, plume, bande, arc, approches)
from shapely import affinity


class Structure:
    """Une structure sait dessiner une lettre (forme, largeur) et donner ses approches."""
    a = 8.0                # approche d'un côté droit

    def approches(self, c):
        return approches(c, self.a)

    def cale(self, g):
        x0 = g.bounds[0]
        g = affinity.translate(g, -x0, 0)
        return g, g.bounds[2]


class Coquille(Structure):
    """1. Bâton rond et gras, façon réclame : bouts un peu évasés, O presque rond, S à l'échine en diagonale."""
    a = 12.0

    def __init__(self):
        self.b = Bloc(S=27, B=22.5, k=1.0, n=2.0, o=1.6, ev=2.0, Ad=1.02, abar=0.70, ybar=0.12, W={'A': 2 * 27.5 + 43},
                      s_kw=dict(bout0=34, bout1=34, coupe=(1, 0.42)))

    def lettre(self, c):
        brut = {'S': self.b.Sl}.get(c)
        x0 = brut().bounds[0] if brut else 0.0
        g, w = self.b.lettre(c)
        g = adoucir(g, 2.4, 2.4)
        self.dx = getattr(self, 'dx', {})
        self.dx[c] = x0 + g.bounds[0]
        return self.cale(g)


class Vitrine(Structure):
    """2. Égyptienne grasse aux angles fondus : empattements épais, tout arrondi comme de l'encre qui a coulé."""
    a = 4.5

    def __init__(self):
        W = {'E': 29 + 41, 'F': 29 + 39, 'L': 29 + 35, 'S': 78, 'T': 29 + 46, 'A': 2 * 31.9 + 34}
        self.b = Bloc(S=29, B=20, k=1.0, n=2.0, o=1.5, emp=8.5, Be=14.5, bec=9.5, W=W,
                      s_kw=dict(bout0=40, bout1=40, renfle=5.5, cote=0.95))

    def lettre(self, c):
        g, w = self.b.lettre(c)
        return self.cale(adoucir(g, 4.4, 3.0))


class Trempe(Structure):
    """3. Bâton massif et large, ronds un peu carrés : beaucoup de surface pour l'encre."""
    a = 7.0

    def __init__(self):
        self.b = Bloc(S=35, B=27, k=0.92, n=2.35, o=1.2, ybar=0.09, abar=0.62, W={'A': 2 * 38.5 + 44},
                      s_kw=dict(bout0=34, bout1=34, coupe=(1, 0.42)))

    def lettre(self, c):
        g, w = self.b.lettre(c)
        return self.cale(adoucir(g, 3.2, 1.6))


class Filet(Structure):
    """5. Étroite et haute, d'une seule graisse, coins carrés : un fil de 2 unités engraissé de chaque côté.
    Le même fil, à peine épaissi, donne le filet creusé au milieu du trait."""
    a = 7.5
    GRAS = 11.5            # demi-épaisseur du trait
    AME = 1.7              # ce qu'on ajoute au fil, de chaque côté, pour le filet

    def __init__(self):
        W = {'L': 19, 'A': 35, 'F': 19, 'E': 21, 'U': 31, 'R': 31, 'S': 30, 'T': 30, 'D': 31, 'O': 33}
        self.b = Bloc(S=2, B=2, k=1.0, n=3.0, o=0.0, W=W, ybar=0.26, yR=0.47, abar=1.0, fm=1.0, fb=1.0,
                      s_kw=dict(bout0=28, bout1=28, cote=1.0, echine=1.0, allonge=0.22, serre=0.02))

    def fil(self, c):
        g, w = self.b.lettre(c)
        e = self.GRAS
        g = affinity.scale(g, 1, (H - 2 * e) / H, origin=(0, 0))
        return affinity.translate(g, e - 1.0, e)

    def lettre(self, c):
        g = self.fil(c).buffer(self.GRAS - 1.0, join_style='mitre', mitre_limit=2.2)
        g = adoucir(g, 1.8, 1.2)
        return g, g.bounds[2]

    def ame(self, c):
        return self.fil(c).buffer(self.AME, quad_segs=8)


class Pastille(Structure):
    """6. Trait rond d'une seule graisse, formes géométriques : un fil de 3 unités, engraissé de 7 de chaque côté."""
    a = 6.0
    GRAS = 7.8

    def __init__(self):
        W = {'L': 38, 'A': 74, 'F': 40, 'E': 42, 'U': 60, 'R': 50, 'S': 50, 'T': 60, 'D': 64, 'O': 85.6}
        self.b = Bloc(S=3, B=3, k=1.0, n=2.0, o=0.0, W=W, ybar=0.27, yR=0.47, s_kw=dict(bout0=20, bout1=20, cote=1.0, echine=1.0))

    def lettre(self, c):
        g, w = self.b.lettre(c)
        e = self.GRAS
        g = affinity.scale(g, 1, (H - 2 * e) / H, origin=(0, 0))
        g = affinity.translate(g, 0, e).buffer(e, quad_segs=12)
        return self.cale(g)


class Pinceau(Structure):
    """4. Capitales au pinceau plat, d'un seul jet : pleins en descendant, déliés à plat, bouts taillés par le pinceau."""
    a = 5.5
    W, E, ANGLE, PENTE = 23.0, 9.5, 22.0, 7.0

    TRAITS = {
        'I': [[((13.5, 91.5), (13, 64), (12.6, 36), (13, 8.5))]],
        'L': [[((13.5, 91.5), (13, 64), (12.6, 36), (13, 12))],
              [((7, 9.5), (26, 8), (44, 8), (61, 11.5))]],
        'F': [[((13.5, 90), (13, 64), (12.6, 36), (13, 8.5))],
              [((7, 90.5), (26, 92), (44, 92.5), (62, 90))],
              [((12, 52), (26, 53), (38, 53.5), (51, 52.5))]],
        'E': [[((13.5, 90), (13, 64), (12.6, 36), (13, 10))],
              [((7, 90.5), (26, 92), (44, 92.5), (60, 90))],
              [((12, 52), (26, 53), (38, 53.5), (50, 52.5))],
              [((7, 9.5), (26, 8), (44, 8), (63, 11))]],
        'T': [[((2, 90), (26, 92), (52, 92.5), (78, 90.5))],
              [((40.5, 90), (40, 64), (39.6, 36), (40, 8.5))]],
        'U': [[((13.5, 91.5), (12.5, 50), (10, 7.5), (41, 7.5)), ((41, 7.5), (71, 7.5), (69.5, 50), (69, 91.5))]],
        'D': [[((13.5, 90), (13, 64), (12.6, 36), (13, 10))],
              [((6, 90.5), (46, 95), (79, 80), (79, 50)), ((79, 50), (79, 21), (46, 5), (6, 9.5))]],
        'O': [[((45, 92), (19, 92), (12.5, 70), (12.5, 50)), ((12.5, 50), (12.5, 29), (20, 7.5), (45, 7.5)),
               ((45, 7.5), (71, 7.5), (77.5, 30), (77.5, 50)), ((77.5, 50), (77.5, 70), (70, 92), (45, 92))]],
        'R': [[((13.5, 90), (13, 64), (12.6, 36), (13, 8.5))],
              [((6, 90.5), (40, 95), (68, 88), (68, 72)), ((68, 72), (68, 56), (46, 50), (14, 51))],
              [((38, 51), (48, 36), (60, 20), (72, 8.5))]],
        'A': [[((43, 91.5), (33, 63), (22, 35), (11, 8.5))],
              [((41, 91.5), (52, 63), (64, 35), (75, 8.5))],
              [((22, 33), (34, 34), (50, 35), (64, 34))]],
        'S': [[((68, 79), (60, 94), (20, 97), (16, 74)), ((16, 74), (12.5, 52), (71, 54), (72, 28)),
               ((72, 28), (73, 3), (28, 1), (11, 19))]],
    }

    def lignes(self, c):
        """Les traits de la lettre, penchés, en listes de points."""
        k = math.tan(math.radians(self.PENTE))
        out = []
        for trait in self.TRAITS[c]:
            pts = chaine(*[bezier(*seg, n=22) for seg in trait])
            out.append([(x + y * k, y) for x, y in pts])
        return out

    def lettre(self, c, avec_lignes=False):
        lignes = self.lignes(c)
        g = union([plume(l, self.W, self.E, self.ANGLE) for l in lignes])
        g = adoucir(g, 2.6, 1.6)
        x0 = g.bounds[0]
        g = affinity.translate(g, -x0, 0)
        if avec_lignes:
            return g, g.bounds[2], [[(x - x0, y) for x, y in l] for l in lignes]
        return g, g.bounds[2]


TOUTES = {'coquille': Coquille, 'vitrine': Vitrine, 'trempe': Trempe, 'pinceau': Pinceau, 'filet': Filet, 'pastille': Pastille}
