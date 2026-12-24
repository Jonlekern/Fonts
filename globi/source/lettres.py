#!/usr/bin/env python3
"""Les structures : une même description des lettres (baton.Baton), un réglage par fonte.

Chaque structure sait rendre la forme d'un dessin (« A », « period », « acutecomb »...) en unités de lettre
(capitale = 100, ligne de pied à 0), dans trois corps :
  'cap'   la capitale ;
  'pet'   la petite capitale (elle tient lieu de minuscule) ;
  'court' la capitale raccourcie, pour loger un accent sans dépasser (plaque émaillée).
Elle sait aussi composer un glyphe entier d'après sa recette (jeu.recette) : lettre + accent posé sur son ancre.

Ici : les classes de base, et les trois fontes pleines (Mutz, Waggis, Alti Dante).
Les deux fontes au fil sont dans pingu.py et globi.py, le pinceau dans vreneli.py ; six.py les réunit.
"""
from shapely import affinity
from shapely.geometry import Polygon
from geo import H, union, rect, polygones
from baton import Baton, ACCENTS
import jeu

CORPS = {'cap': 1.0, 'pet': 0.80, 'court': 0.78}
# les signes faits de petites lettres ou de traits fins : on les arrondit moins
FINS = ('copyright', 'registered', 'trademark', 'ordfeminine', 'ordmasculine', 'degree', 'asterisk', 'at', 'percent')


def _compte(g):
    ps = polygones(g)
    return len(ps), sum(len(p.interiors) for p in ps)


def nettoie(g, e=0.3, mini=2.0):
    """Enlève les restes de construction : fentes et barbes plus fines qu'un cheveu, trous et miettes minuscules."""
    g = g.buffer(e, quad_segs=3).buffer(-2 * e, quad_segs=3).buffer(e, quad_segs=3)
    out = []
    for q in polygones(g):
        if q.area < mini:
            continue
        trous = [t for t in q.interiors if Polygon(t).area >= mini]
        out.append(Polygon(q.exterior, trous))
    return union(out)


def adoucir_sur(g, saillants, rentrants, seg=10):
    """Arrondit les angles comme de l'encre qui a coulé (geo.adoucir), mais sans rien casser : si l'arrondi ferait
    disparaître un trait fin, boucherait un blanc ou souderait deux morceaux, on recommence avec un rayon plus petit."""
    g = nettoie(g)
    n0 = _compte(g)
    for f in (1.0, 0.8, 0.62, 0.48, 0.36, 0.26, 0.18):
        rs, rr = saillants * f, rentrants * f
        h = g.buffer(rr, quad_segs=seg).buffer(-rr, quad_segs=seg) if rr else g
        if _compte(h) != n0:
            continue
        o = h.buffer(-rs, quad_segs=seg).buffer(rs, quad_segs=seg) if rs else h
        if _compte(o) != n0:
            continue
        if any(p.area > 5.0 * rs * rs for p in polygones(h.difference(o))):
            continue
        return o
    return g


def corps_de(petit):
    """Accepte False / True (capitale / petite capitale) ou le nom d'un corps."""
    if petit is True:
        return 'pet'
    if not petit:
        return 'cap'
    return petit


class Structure:
    nom = ''
    doux = (2.0, 1.5)           # arrondi des angles : (saillants, rentrants)
    doux_fin = None             # le même pour les accents et les signes fins

    # ------------------------------------------------------------------ les formes
    def forme(self, dessin, petit=False):
        """La forme d'un dessin, en unités de lettre. Les lettres ont leur bord gauche en x = 0 ;
        les accents restent autour de leur ancre (0, 0)."""
        g = self.brut(dessin, corps_de(petit))
        if dessin not in ACCENTS:
            g = affinity.translate(g, -g.bounds[0], 0)
        return g

    def hauteur(self, petit=False):
        return H * CORPS[corps_de(petit)]

    def graisse(self):
        return self.b.gr

    def blanc(self):
        """Le plus petit blanc qu'on laisse entre deux morceaux d'encre (accent et lettre, coin du Ľ...)."""
        return self.b.acc['fin']

    # -- les ancres : où poser les accents
    def ancres(self, g, petit=False):
        """Les points d'attache d'une forme : haut (accents du dessus), bas (cédille, virgule), ogonek, coin (caron du Ľ)."""
        T = self.graisse()
        b = g.bounds
        h = self.hauteur(petit)
        bande_h = g.intersection(rect(b[0] - 1, h * 0.90, b[2] + 1, h + 30))
        bande_b = g.intersection(rect(b[0] - 1, -30, b[2] + 1, h * 0.10))
        bh = bande_h.bounds if not bande_h.is_empty else b
        bb = bande_b.bounds if not bande_b.is_empty else b
        return {'haut': ((bh[0] + bh[2]) / 2, h),
                'bas': ((bb[0] + bb[2]) / 2, 0.0),
                'ogonek': (max(bb[2] - T * 0.40, (bb[0] + bb[2]) / 2), 0.0),
                'coin': (bh[2], h)}

    # ------------------------------------------------------------------ les glyphes
    def base_de(self, rec):
        """Le corps de la lettre de base d'un glyphe composé."""
        return 'pet' if rec['petit'] else 'cap'

    def pose(self, nom):
        """La recette d'un glyphe (jeu.recette), complétée : le corps de la lettre, et où tombe l'accent (dx, dy)."""
        rec = dict(jeu.recette(nom))
        if rec['sorte'] == 'dessin':
            rec['corps'] = 'pet' if rec['petit'] else 'cap'
        elif rec['sorte'] == 'accent':
            rec['dx'] = 0.0
            rec['dy'] = 0.0 if rec['dessin'] in jeu.DESSOUS or not rec['chasse'] else self.hauteur('pet')
        elif rec['sorte'] == 'compose':
            corps = self.base_de(rec)
            g = self.forme(rec['base'], corps)
            dx, dy = self.ancres(g, corps)[rec['ancre']]
            if rec['ancre'] == 'coin':
                dx += self.blanc()
            rec.update(corps=corps, dx=dx, dy=dy)
        return rec

    def glyphe(self, nom):
        """La forme entière d'un glyphe (lettre et accent réunis), pour le regarder."""
        rec = self.pose(nom)
        if rec['sorte'] == 'vide':
            return None
        if rec['sorte'] == 'dessin':
            return self.forme(rec['dessin'], rec['corps'])
        if rec['sorte'] == 'accent':
            return affinity.translate(self.forme(rec['dessin']), rec['dx'], rec['dy'])
        return union(self.forme(rec['base'], rec['corps']),
                     affinity.translate(self.forme(rec['marque']), rec['dx'], rec['dy']))


class Pleine(Structure):
    """Une structure pleine : la lettre est dessinée directement à sa graisse."""
    BATON = Baton
    REGLAGE = {}

    PET = dict(poids=0.92, barre=0.88, large=1.06)       # les petites capitales : part de graisse gardée, largeur des blancs
    COURT = dict(poids=0.96, barre=0.90, large=1.24)     # les capitales raccourcies : presque la graisse et la largeur des grandes

    def __init__(self):
        self.b = self.BATON(**self.REGLAGE)
        self.batons = {'cap': self.b,
                       'pet': self.b.petit(CORPS['pet'], **self.PET),
                       'court': self.b.petit(CORPS['court'], **self.COURT)}
        self.bp = self.batons['pet']

    def pose(self, nom):
        """Une marque flottante (sans chasse) du dessus se pose à la hauteur d'une petite capitale, comme l'accent tapé seul :
        laissée sur la ligne de pied, elle tombait dans la lettre qui la précède."""
        rec = super().pose(nom)
        if rec['sorte'] == 'accent' and not rec['chasse'] and rec['dessin'] not in jeu.DESSOUS:
            rec['dy'] = self.hauteur('pet')
        return rec

    def brut(self, dessin, corps='cap'):
        f = CORPS[corps]
        b0 = self.batons[corps]
        b = b0.pour(dessin)
        g = b.dessin(dessin)
        if f != 1.0:
            g = affinity.scale(g, f, f, origin=(0, 0))
        if self.doux_fin and (dessin in ACCENTS or dessin in FINS):
            d = self.doux_fin
        else:
            leger = max(b.S / b0.S, 0.4)                  # un signe allégé s'arrondit d'autant moins
            d = (self.doux[0] * leger, self.doux[1] * leger)
        return adoucir_sur(g, *d)


class Mutz(Pleine):
    """1. Bâton rond et gras, façon réclame : bouts un peu évasés, O presque rond, S à l'échine en diagonale."""
    nom = 'mutz'
    PET = dict(poids=0.92, barre=0.72, large=1.06)       # barres fines : le cerne et l'ombre laissent du papier dans les deux blancs du E
    PET_OUV = 44                                         # la bouche du C et du G en petite capitale : plus ouverte, le cerne ne la referme pas
    doux = (2.4, 2.4)
    doux_fin = (1.6, 1.6)
    # le cerne mange 3 unités de chaque bord et le rouge est décalé de 7,5 : sous 12,5 de graisse un trait ne montre presque
    # plus de rouge, sous 6 il est tout noir. Les petites lettres des signes (™ ª º, la lettre de © ®, @) sont donc grasses,
    # les cercles (© ® °) franchement noirs ; l'anneau des accents est plein, son œil bouché comme celui du A
    REGLAGE = dict(S=27, B=22.5, k=1.0, n=2.0, o=1.6, ev=2.0, Ad=1.02, abar=0.70, ybar=0.12, W={'A': (2.04, 43)},
                   s_kw=dict(bout0=34, bout1=34, coupe=(1, 0.42)), coupe=(1, 0.42), ouv=36,
                   acc=dict(g=14.0, h=20.0, l=25.0, anneau=13.0, fin=15.5, gras=1.12, creux=8.5, plein=True, bague=11.25),
                   signes=dict(cercle=5.5, lettre=12.5, haut=0.43, tm=13.0, ordinal=13.0, barre=12.5, degre=5.5),
                   maxi={'at': 12.5})

    def __init__(self):
        super().__init__()
        self.bp = self.batons['pet'] = self.batons['pet'].variante(ouv=self.PET_OUV)


class Waggis(Pleine):
    """2. Égyptienne grasse aux angles fondus : empattements épais, tout arrondi comme de l'encre qui a coulé.
    Elle vit dans une plaque : les accents se logent dans la hauteur de capitale, au-dessus d'une lettre raccourcie."""
    nom = 'waggis'
    PET = dict(poids=0.92, barre=0.80, large=1.05, bec=0.60)        # barres et becs fins : les blancs du E restent ouverts
    COURT = dict(poids=0.96, barre=0.775, large=1.24, bec=0.55)
    doux = (4.4, 3.0)
    doux_fin = (2.6, 1.8)
    REGLAGE = dict(S=29, B=20, k=1.0, n=2.0, o=1.5, emp=8.5, Be=14.5, bec=9.5, Ad=1.0, ybar=0.16, abar=0.66,
                   W={'E': (1, 41), 'F': (1, 39), 'L': (1, 35), 'S': (2, 20), 'T': (1, 46), 'A': (2, 47), 'Z': (1, 44)},
                   s_kw=dict(bout0=40, bout1=40, renfle=5.5, cote=0.95), boule=4.5, ouv=40,
                   acc=dict(g=7.0, h=16.0, l=22.0, anneau=9.9, fin=6.5, creux=6.5, oeil=9.0, haut=25.5, onde=(7.6, 16.5)), cadre=(-16.0, 116.0))

    def base_de(self, rec):
        if rec['petit']:
            return 'pet'
        return 'court' if rec['ancre'] == 'haut' else 'cap'


class AltiDante(Pleine):
    """3. Bâton massif et large, ronds un peu carrés : beaucoup de surface pour l'encre."""
    nom = 'altidante'
    PET = dict(poids=0.88, barre=0.80, large=1.10)       # si grasse que la petite capitale doit s'alléger pour garder ses blancs
    doux = (3.2, 1.6)
    doux_fin = (2.0, 1.2)
    REGLAGE = dict(S=35, B=27, k=0.92, n=2.35, o=1.2, ybar=0.09, abar=0.62, W={'A': (2.2, 47.8)},
                   s_kw=dict(bout0=34, bout1=34, coupe=(1, 0.42)), coupe=(1, 0.42), ouv=34,
                   acc=dict(g=7.0, h=19.5, l=27.0, anneau=13.5, fin=6.0, gras=1.25, creux=5.5, plein=True, onde=(9.4, 20.5)))


class Filaire(Structure):
    """Une structure au fil : un fil de S unités, engraissé de R de chaque côté."""
    BATON = Baton
    R = 10.0                     # rayon de la plume
    REGLAGE = {}
    rond = False                 # bouts ronds (sinon carrés)
    doux = None
    AME = 1.7                    # demi-épaisseur du filet creusé au milieu du trait

    def __init__(self):
        self.b = self.BATON(r=self.R, Hc=H, **self.REGLAGE)
        self.batons = {'cap': self.b,
                       'pet': self.b.variante(Hc=H * CORPS['pet'], r=self.R * 0.96),
                       'court': self.b.variante(Hc=H * CORPS['court'])}
        self.bp = self.batons['pet']

    def fil(self, dessin, corps='cap'):
        """Le fil d'un dessin, déjà à sa place, et le rayon de la plume qui va l'engraisser."""
        b = self.batons[corps].pour(dessin)
        g = b.dessin(dessin)
        fx = 1.0
        if corps == 'pet' and dessin not in ACCENTS:
            x0, _, x1, _ = g.bounds
            wl = x1 - x0
            if wl > 6:
                fx = max(0.5, (CORPS['pet'] * 1.04 * (wl + 2 * self.R) - 2 * b.r) / wl)
        g = affinity.affine_transform(g, [fx, 0, 0, b.c, b.r, b.r])
        return g, b.r

    def engraisse(self, g, r):
        if self.rond:
            return g.buffer(r, quad_segs=12)
        return g.buffer(r, join_style='mitre', mitre_limit=2.2)

    def brut(self, dessin, corps='cap'):
        g, r = self.fil(dessin, corps)
        g = self.engraisse(g, r)
        if self.doux:
            g = adoucir_sur(g, *self.doux)
        return g

    def ame(self, dessin, petit=False, e=None):
        """Le fil à peine épaissi : le filet creusé au milieu du trait. Même repère que forme()."""
        corps = corps_de(petit)
        g, r = self.fil(dessin, corps)
        a = g.buffer(self.AME if e is None else e, quad_segs=8)
        if dessin not in ACCENTS:
            a = affinity.translate(a, -self.brut(dessin, corps).bounds[0], 0)
        return a

    def glyphe_ame(self, nom):
        """L'âme d'un glyphe entier (lettre et accent), dans le même repère que glyphe()."""
        rec = self.pose(nom)
        if rec['sorte'] == 'vide':
            return None
        if rec['sorte'] == 'dessin':
            return self.ame(rec['dessin'], rec['corps'])
        if rec['sorte'] == 'accent':
            return affinity.translate(self.ame(rec['dessin']), rec['dx'], rec['dy'])
        return union(self.ame(rec['base'], rec['corps']),
                     affinity.translate(self.ame(rec['marque']), rec['dx'], rec['dy']))
