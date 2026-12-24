#!/usr/bin/env python3
"""Les plaques : de la forme d'une lettre aux aplats d'encre de chaque fonte.

Le noir dessine, le rouge remplit, le papier fait la lumière. Chaque fonte a sa recette, reprise telle quelle de la
planche validée (les six pistes), mais ramenée en unités de lettre (capitale = 100, y vers le haut).

Une « pièce » est un dessin (une lettre, un accent) passé à l'encre : un dictionnaire couche -> forme, dans le repère
du dessin. Un glyphe est fait d'une ou plusieurs pièces posées (lettre + accent), ou d'une forme propre quand les
pièces se touchent ou se gênent. La plaque rouge est déjà décalée : on empile les couches telles quelles.
"""
import os
import math
import random
import zlib
import hashlib
import shapely
from shapely.geometry import Point, Polygon, LineString
from shapely.geometry.polygon import orient
from shapely.prepared import prep
from shapely import affinity
from geo import union, rect, polygones
from baton import ACCENTS
from lettres import CORPS
import bord
import jeu
import six

ROUGE, NOIR, PAPIER = '#e43324', '#161513', '#eae7e3'
TEXTE = 0xFFFF                                  # une couche à cette place de palette prend la couleur du texte
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache')     # les formes déjà encrées, d'une fois sur l'autre


def graine(*cles):
    return zlib.crc32('/'.join(str(c) for c in cles).encode())


def ferme(g, r, seg=10):
    return g.buffer(r, quad_segs=seg).buffer(-r, quad_segs=seg)


def ouvre(g, r, seg=10):
    return g.buffer(-r, quad_segs=seg).buffer(r, quad_segs=seg)


def pleine(g):
    """La forme sans ses blancs intérieurs."""
    return union([Polygon(q.exterior) for q in polygones(g)])


def sans_petits_trous(g, aire):
    return union([Polygon(q.exterior, [t for t in q.interiors if Polygon(t).area > aire]) for q in polygones(g)])


def sans_miettes(g, aire):
    gs = [q for q in polygones(g) if q.area > aire]
    return union(gs) if gs else Polygon()


def glisse(g, d):
    return affinity.translate(g, d[0], d[1])


def a_tirages(nom):
    """Les lettres et les chiffres ont deux tirages ; les signes et les accents un seul."""
    rec = jeu.recette(nom)
    if rec['sorte'] == 'compose':
        return True
    return rec['sorte'] == 'dessin' and (nom in jeu.MAJ or nom in jeu.PLUS or nom in jeu.PETITES or nom in jeu.CHIFFRES)


def _pas(a, b):
    """De a à b par pas de 1 (dans un sens ou dans l'autre)."""
    n = int(abs(b - a))
    return [a + (b - a) * i / max(n, 1) for i in range(n + 1)]


def _au_pas(anneau, pas):
    l = anneau.length
    n = max(int(l / pas), 8)
    return [anneau.interpolate(l * i / n).coords[0] for i in range(n)]


def _rayon_inscrit(q):
    """Le plus gros rond qui tient dans la forme (à 0,2 près)."""
    a, b = 0.0, 60.0
    while b - a > 0.2:
        m = (a + b) / 2
        if q.buffer(-m).is_empty:
            b = m
        else:
            a = m
    return a


def _tourne_point(x, y, angle, centre):
    a = math.radians(angle)
    u, v = x - centre[0], y - centre[1]
    return centre[0] + u * math.cos(a) - v * math.sin(a), centre[1] + u * math.sin(a) + v * math.cos(a)


class Plaques:
    cle = ''
    ECH = 7.0                                   # unités de fonte par unité de lettre
    DEC = (-6.0, 4.7)                           # le décalage de la plaque rouge
    COUCHES = ('aplat', 'trait')                # du dessous au dessus
    ENCRES = {'aplat': 0, 'trait': TEXTE}       # la place de chaque couche dans la palette ; le trait suit la couleur du texte
    PALETTE = (ROUGE,)
    SOMBRE = None                               # une seconde palette, pour les fonds sombres, quand il en faut une
    BORD = {'aplat': (36.0, 0.95), 'trait': (28.0, 0.70)}      # le bord baveux : (longueur d'onde, ampleur)
    OCTAVE = 0.22
    BLANC = 2.0                                 # en dessous, deux pièces d'une même couche sont fondues en une forme
    VUE = None                                  # les couches qui comptent pour l'espacement (None : toutes)
    ECART, POUSSE = None, 5.0                   # le blanc qui reste, l'encre passée, entre un accent et sa lettre ; ce dont l'accent peut s'écarter

    def __init__(self):
        self.st = six.structure(self.cle)
        self._pieces = {}
        self._glyphes = {}
        self._encrees = {}

    @classmethod
    def couleur(cls, couche, sombre=False):
        """La couleur d'une couche à l'impression : celle de la palette, ou celle du texte."""
        i = cls.ENCRES[couche]
        if i == TEXTE:
            return PAPIER if sombre else NOIR
        return (cls.SOMBRE if sombre and cls.SOMBRE else cls.PALETTE)[i]

    # ------------------------------------------------------------------ à définir par fonte
    def plaques(self, F, cle, corps, tirage, pos=(0.0, 0.0)):
        """Les couches d'une forme F. cle : de quoi tirer le hasard ; pos : où la pièce sera posée (pour ce qui dépend de la hauteur)."""
        raise NotImplementedError

    def danse(self, cle, F):
        """Ce qu'on fait subir à une pièce pour qu'elle danse : (angle, centre, saut). Rien par défaut."""
        return 0.0, (0.0, 0.0), 0.0

    def danser(self, cle, F):
        angle, centre, saut = self.danse(cle, F)
        if angle:
            F = affinity.rotate(F, angle, origin=centre)
        if saut:
            F = affinity.translate(F, 0, saut)
        return F

    # ------------------------------------------------------------------ pièces et glyphes
    def forme(self, dessin, corps):
        return self.st.forme(dessin, corps if corps in CORPS or corps in getattr(self.st, 'batons', {}) else 'cap')

    def piece(self, dessin, corps='cap', tirage=1, pos=None):
        if dessin in ACCENTS:
            tirage = 1
            if pos is None:
                pos = (0.0, 0.0) if dessin in jeu.DESSOUS else (0.0, self.st.hauteur('cap'))
        cle = (dessin, corps, tirage)
        if cle not in self._pieces:
            self._pieces[cle] = self.plaques(self.forme(dessin, corps), cle, corps, tirage, pos or (0.0, 0.0))
        return self._pieces[cle]

    def glyphe(self, nom, tirage=1):
        """Les couches d'un glyphe : couche -> liste de morceaux ('piece', clé, dx, dy) ou ('forme', forme)."""
        if (nom, tirage) in self._glyphes:
            return self._glyphes[(nom, tirage)]
        rec = self.st.pose(nom)
        out = {c: [] for c in self.COUCHES}
        if rec['sorte'] == 'dessin':
            self.piece(rec['dessin'], rec['corps'], tirage)
            for c in self.COUCHES:
                out[c].append(('piece', (rec['dessin'], rec['corps'], tirage), 0.0, 0.0))
        elif rec['sorte'] == 'accent':
            out = self.accent(nom, rec)
        elif rec['sorte'] == 'compose':
            out = self.compose(nom, rec, tirage)
        self._glyphes[(nom, tirage)] = out
        return out

    def accent(self, nom, rec):
        self.piece(rec['dessin'])
        return {c: [('piece', (rec['dessin'], 'cap', 1), rec['dx'], rec['dy'])] for c in self.COUCHES}

    def compose(self, nom, rec, tirage):
        """Lettre + accent. Si l'accent se fond dans la lettre (cédille, ogonek) ou la serre de trop près, une seule forme."""
        mc = rec.get('marque_corps', 'cap')                        # certaines fontes ont un accent plus petit pour les petites capitales
        base, marque = (rec['base'], rec['corps'], tirage), (rec['marque'], mc, 1)
        Fb = self.forme(rec['base'], rec['corps'])
        Fm = glisse(self.forme(rec['marque'], mc), (rec['dx'], rec['dy']))
        out = {c: [] for c in self.COUCHES}
        if rec['fondu'] or Fb.intersects(Fm):
            couches = self.plaques(union(Fb, Fm), ('=' + nom, rec['corps'], tirage), rec['corps'], tirage)
            for c in self.COUCHES:
                out[c].append(('forme', couches[c]))
            return out
        angle, centre, saut = self.danse(base, Fb)                 # l'accent suit la lettre quand elle danse
        dx, dy = _tourne_point(rec['dx'], rec['dy'], angle, centre) if angle else (rec['dx'], rec['dy'])
        dy += saut
        pb = self.piece(*base)
        pm = self.piece(rec['marque'], mc, 1, pos=(dx, dy))
        for c in self.COUCHES:
            gb, gm = pb[c], glisse(pm[c], (dx, dy))
            if gb.is_empty or gm.is_empty or gb.distance(gm) >= self.BLANC:
                out[c].append(('piece', base, 0.0, 0.0))
                out[c].append(('piece', marque, dx, dy))
            else:                                               # trop près : on fond les deux en une seule forme
                out[c].append(('forme', union(gb, gm)))
        return self.arrange(out, rec, tirage)

    def arrange(self, couches, rec, tirage):
        """L'accent détaché garde ses distances : là où son encre frôlerait celle de la lettre (lettre ronde qui déborde,
        bords qui ondulent), il s'en écarte de ce qu'il faut, vers le haut, ou vers le bas s'il est souscrit.
        Toutes les plaques bougent ensemble, et les deux tirages de la lettre portent leur accent à la même place.
        Une fonte sans ECART n'y touche pas ; d'autres ont ici leur propre retouche (une ombre qui s'arrête avant sa voisine...)."""
        if self.ECART is None or rec['ancre'] == 'coin':         # le caron en apostrophe se range à côté du fût, pas au-dessus
            return couches
        marque = (rec['marque'], rec.get('marque_corps', 'cap'), 1)
        sens = -1.0 if rec['marque'] in jeu.DESSOUS else 1.0
        dx, dy = rec['dx'], rec['dy']
        paires = []
        for t in (1, 2):
            base = (rec['base'], rec['corps'], t)
            self.piece(*base)
            paires += [(self.piece_encree(marque, c), self.piece_encree(base, c)) for c in self.COUCHES
                       if not self._pieces[marque][c].is_empty and not self._pieces[base][c].is_empty]
        pousse = 0.0
        while pousse < self.POUSSE:
            d = min([glisse(m, (dx, dy + sens * pousse)).distance(b) for m, b in paires] or [self.ECART])
            if d >= self.ECART - 0.01:
                break
            pousse = min(pousse + self.ECART - d + 0.05, self.POUSSE)
        base = (rec['base'], rec['corps'], tirage)
        return {c: [('piece', base, 0.0, 0.0), ('piece', marque, dx, dy + sens * pousse)] for c in self.COUCHES}

    def formes(self, nom, tirage=1):
        """Les couches d'un glyphe, à plat : couche -> forme, dans le repère du glyphe."""
        out = {}
        for c, morceaux in self.glyphe(nom, tirage).items():
            gs = []
            for m in morceaux:
                if m[0] == 'piece':
                    g = self._pieces[m[1]][c]
                    if not g.is_empty:
                        gs.append(glisse(g, (m[2], m[3])))
                elif not m[1].is_empty:
                    gs.append(m[1])
            out[c] = union(gs) if gs else Polygon()
        return out

    def vue(self, couches):
        """Ce que l'œil voit d'un jeu de couches : l'encre sur laquelle on espace."""
        gs = [g for c, g in couches.items() if (self.VUE is None or c in self.VUE) and not g.is_empty]
        return union(gs) if gs else Polygon()

    # ------------------------------------------------------------------ le bord baveux
    def bave(self, g, couche, *cles):
        """Une forme passée à l'encre : son bord ondule un peu, comme sur une vraie sérigraphie."""
        if g.is_empty:
            return g
        longueur, ampleur = self.BORD[couche]
        hasard = graine(self.cle, couche, *cles)
        marque = repr((hasard, longueur, ampleur, self.OCTAVE, 'encre 1')).encode()
        h = hashlib.sha1(shapely.to_wkb(g, output_dimension=2) + marque).hexdigest()
        chemin = os.path.join(CACHE, h[:2], h + '.wkb')
        if os.path.exists(chemin):
            with open(chemin, 'rb') as f:
                return shapely.from_wkb(f.read())
        bord.OCTAVE = self.OCTAVE
        out = bord.encre(g, hasard, longueur, ampleur)
        os.makedirs(os.path.dirname(chemin), exist_ok=True)
        with open(chemin + '.tmp%d' % os.getpid(), 'wb') as f:
            f.write(shapely.to_wkb(out))
        os.replace(chemin + '.tmp%d' % os.getpid(), chemin)
        return out

    def piece_encree(self, cle, couche):
        k = (cle, couche)
        if k not in self._encrees:
            self._encrees[k] = self.bave(self._pieces[cle][couche], couche, *cle)
        return self._encrees[k]

    def encrees(self, nom, tirage=1):
        """Comme glyphe(), mais chaque morceau est passé à l'encre : couche -> liste de (forme, dx, dy, clé de pièce ou None)."""
        return self.encrer(self.glyphe(nom, tirage), nom, tirage)

    def encrer(self, morceaux, *cles):
        out = {}
        for c, ms in morceaux.items():
            out[c] = []
            for i, m in enumerate(ms):
                if m[0] == 'piece':
                    g = self.piece_encree(m[1], c)
                    if not g.is_empty:
                        out[c].append((g, m[2], m[3], m[1]))
                elif not m[1].is_empty:
                    out[c].append((self.bave(m[1], c, *cles, i), 0.0, 0.0, None))
        return out

    def vue_encree(self, nom, tirage=1):
        """Ce que l'œil voit du glyphe imprimé : l'encre réelle, bord ondulé compris."""
        gs = [affinity.translate(g, dx, dy) for c, ms in self.encrees(nom, tirage).items() if self.VUE is None or c in self.VUE
              for g, dx, dy, k in ms]
        return union(gs) if gs else Polygon()


# ====================================================================== 1. MUTZ
class PlaquesMutz(Plaques):
    """Rouge dedans, cerné de noir, le cerne plus gras du côté de l'ombre ; un reflet de papier par lettre."""
    cle = 'mutz'
    DEC = (-5.95, 4.63)
    # TROU : l'aire sous laquelle un œil se bouche. Bouchés : A R 4 (comme sur le modèle), P Þ 6 9 B 8 ; ouverts : & D O Q 0
    CERNE, OMBRE, FERME, DEDANS, TROU = 3.33, (3.67, -3.67), 2.4, 3.0, 220.0
    MEME = 1.25                                 # B, 8, ẞ : les deux yeux d'une même lettre se bouchent ensemble
    BLANC = 1.2
    PONT = 4.2                                  # le rouge qui reste entre le tiret du reflet et son point
    FIN, MIETTE = 0.8, 0.25                     # un cheveu : moins de deux fois FIN de large, sur plus que MIETTE d'aire
    ECART, POUSSE = 2.4, 5.0                    # le blanc qui reste, l'encre passée, entre un accent et sa lettre ; ce dont l'accent peut s'écarter

    def plaques(self, F, cle, corps, tirage, pos=(0.0, 0.0)):
        dehors = F.buffer(self.CERNE, quad_segs=10)
        noir = union(dehors, glisse(dehors, self.OMBRE))
        noir = ferme(noir, self.FERME)
        aires = [Polygon(t).area for q in polygones(noir) for t in q.interiors]
        # un œil trop petit pour l'encre se remplit ; et si une lettre a un œil bouché, ses autres petits yeux le sont aussi
        seuil = self.TROU * self.MEME if any(a < self.TROU for a in aires) else self.TROU
        noir = sans_petits_trous(noir, seuil)
        cerne = noir.difference(F.buffer(-self.DEDANS, quad_segs=10))
        rouge = glisse(F, self.DEC)
        if cle[0] not in ACCENTS:
            for r in self.reflets(F, random.Random(graine(self.cle, 'reflet', *cle)) if tirage > 1 else None):
                if self.tient(rouge, r, cle):                       # le premier reflet qui tient à l'encrage
                    rouge = rouge.difference(r)
                    break
        return {'aplat': rouge, 'trait': cerne}

    def tient(self, rouge, reflet, cle):
        """Le reflet se juge sur l'encre : il ne doit faire naître autour de lui ni cheveu de papier (une rive de rouge qui
        se rompt, le reflet qui rejoint un creux de la lettre par un goulot) ni cheveu de rouge."""
        cles = (cle[0][1:], cle[2], 0) if cle[0].startswith('=') else cle       # une forme fondue s'encre sous le nom de son glyphe
        large, autour = reflet.buffer(8.0), reflet.buffer(6.0)                  # on ne regarde que le voisinage du reflet

        def cheveux(g):
            encre = self.bave(g, 'aplat', *cles).intersection(large)
            return union(ferme(encre, self.FIN).difference(encre), encre.difference(ouvre(encre, self.FIN))).intersection(autour)
        neufs = cheveux(rouge.difference(reflet)).difference(cheveux(rouge).buffer(0.3))
        return all(q.area < self.MIETTE for q in polygones(neufs))

    # -- le reflet : un tiret et un point de papier, en haut à gauche, à mi-chemin du trait
    def reflets(self, F, alea=None):
        """Les reflets possibles, du meilleur au moins bon : le tiret de plus en plus court, avec son point puis sans."""
        S = self.st.graisse()
        gros = max(polygones(F), key=lambda q: q.area)
        rho = _rayon_inscrit(gros)
        if rho < 0.30 * S:
            return []
        rho = min(rho, S / 2.0)
        rentre, large, rond = 0.71 * rho, 0.465 * rho, 0.264 * rho
        dedans = [q for q in polygones(gros.buffer(-rentre, quad_segs=10)) if q.area > 1.0]
        if not dedans:
            return []
        k = rho / 13.5                                              # tout suit la graisse
        f_long, f_saut, f_ecart = (alea.uniform(0.84, 1.14), alea.uniform(0.8, 1.5), alea.uniform(0.9, 1.2)) if alea else (1, 1, 1)
        visible = gros.buffer(-(self.DEDANS + 0.9)).intersection(glisse(gros, self.DEC).buffer(-0.9))
        visible = prep(visible)
        q = max(dedans, key=lambda q: max(y - x for x, y in q.exterior.coords))
        P = _au_pas(orient(q, 1.0).exterior, 1.0)                   # sens direct : en avant, on descend le flanc gauche
        n = len(P)
        i0 = max(range(n), key=lambda i: P[i][1] - P[i][0])

        def tang(i, sens):
            a, b = P[(i - 2) % n], P[(i + 2) % n]
            l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
            return sens * (b[0] - a[0]) / l, sens * (b[1] - a[1]) / l

        def course(sens, garde):
            """Jusqu'où on peut suivre le bord sans tourner le coin."""
            j = 0
            while j < min(n // 2, 70) and garde(tang(i0 + sens * (j + 3), sens)):
                j += 1
            return j
        bas = course(1, lambda t: t[1] < -0.42)                     # en descendant le flanc gauche
        droite = course(-1, lambda t: t[0] > 0.42)                  # en filant vers la droite, sur le haut
        ta, tb = tang(i0 - 4, 1), tang(i0 + 4, 1)
        coin = ta[0] * tb[0] + ta[1] * tb[1] < 0.80                 # le bord tourne sec : un coin de fût
        loin = large / 2.0 + rond + self.PONT                       # du bout du tiret au centre du point : un vrai pont de rouge
        tete, avec, sans = [], [], []                               # le premier choix ; puis les tirets avec leur point, puis les tirets seuls
        for court in (1.0, 0.78, 0.6, 0.45):
            long, saut, ecart = 28.0 * k * court * f_long, 4.4 * k * f_saut, 11.5 * k * f_ecart
            if coin:
                sens, dispo = (1, bas) if bas >= min(droite, 22) or bas >= 30 * k else (-1, droite)
                if dispo < saut + 8:
                    continue
                long = min(long, dispo - saut - 1)
                idx = [i0 + sens * int(round(saut + u)) for u in range(int(long) + 1)]
                point = i0 + sens * int(round(saut + long + max(ecart, loin)))
            else:                                                   # un rond : le tiret à cheval sur le haut à gauche, le point vers le sommet
                demi = min(17.5 * k * court * f_long, bas - 1, droite - 6)
                if demi < 5:
                    continue
                idx = [i0 + int(round(u)) for u in _pas(demi, -demi)]
                point = i0 - int(round(demi + max(9.8 * k * f_ecart, loin)))
            tiret = LineString([P[i % n] for i in idx]).buffer(large / 2.0, quad_segs=8)
            goutte = Point(P[point % n]).buffer(rond, quad_segs=8)
            if not visible.contains(tiret):
                continue
            if visible.contains(goutte) and goutte.distance(tiret) >= self.PONT - 0.6:
                avec.append(union(tiret, goutte))
            elif not sans:                                          # le point saute s'il sort du rouge ou revient coller au tiret
                tete.append(tiret)
            sans.append(tiret)
        return tete + avec + sans


# ====================================================================== 2. WAGGIS
class PlaquesWaggis(Plaques):
    """Une plaque émaillée noire ; les lettres y sont réservées en clair, le rouge tombe dedans, un peu à côté.
    Trois couches : la plaque (posée par la fabrique, elle dépend de la chasse), la lettre claire, le rouge."""
    cle = 'waggis'
    DEC = (-6.61, 5.14)
    COUCHES = ('plaque', 'lettre', 'aplat')
    ENCRES = {'plaque': TEXTE, 'lettre': 1, 'aplat': 0}
    PALETTE = (ROUGE, PAPIER)
    SOMBRE = (ROUGE, NOIR)                      # sur fond sombre la plaque est claire : la réserve passe au noir
    BORD = {'plaque': (40.0, 0.9), 'lettre': (28.0, 0.70), 'aplat': (36.0, 0.95)}
    VUE = ('lettre',)
    GROSSIT = 1.62                              # la réserve est un peu plus grosse que la lettre
    BAS, HAUT = -24.0, 124.0                    # la plaque
    GAUCHE, DROITE = 1.5, 1.7                   # ce qui reste de plaque à gauche et à droite de l'encre, au moins
    RECOUVRE, TIENT = 6.0, 4.0                  # chaque carreau passe sous le suivant (pas de fil blanc entre deux) ; ce qui doit en rester
    DEBUT, FIN = 26.5, 17.5                     # la chasse des deux bouts de plaque
    COIN, VIS, VIS_X = 10.3, 3.97, 12.5
    BLANC = 3.0
    ECART, POUSSE = 2.6, 3.4

    def plaques(self, F, cle, corps, tirage, pos=(0.0, 0.0)):
        lettre = F.buffer(self.GROSSIT - (0.3 if corps == 'court' else 0.0), quad_segs=8)      # raccourcie, la bouche du S se pinçait
        rouge = glisse(F, self.DEC).intersection(lettre.buffer(-0.35))
        rouge = sans_miettes(ouvre(rouge, 1.2), 24.0)
        if cle[0] in ('uni030A', 'uni0326'):                        # l'anneau et la virgule souscrite sont trop petits : le rouge y tombait en miettes
            rouge = Polygon()
        return {'plaque': Polygon(), 'lettre': lettre, 'aplat': rouge}

    def _onde(self, alea, long):
        """Une ondulation douce, nulle aux deux bouts : deux carreaux voisins se raccordent sans marche."""
        ondes = [(alea.uniform(24, 56), alea.uniform(0, 2 * math.pi), alea.uniform(0.30, 0.55)) for _ in range(3)]
        bout = min(9.0, long / 2.0)

        def f(x):
            d = min(x, long - x)
            w = math.sin(math.pi / 2 * d / bout) ** 2 if d < bout else 1.0
            return w * sum(a * math.sin(2 * math.pi * x / l + ph) for l, ph, a in ondes)
        return f

    def carreau(self, chasse, *cles):
        """Le morceau de plaque d'un signe de cette chasse : ses grands côtés ondulent, ses petits côtés restent droits."""
        alea = random.Random(graine(self.cle, 'carreau', *cles))
        n = max(int(chasse / 1.5), 4)
        xs = [chasse * i / n for i in range(n + 1)]
        bas, haut = self._onde(alea, chasse), self._onde(alea, chasse)
        x1 = chasse + self.RECOUVRE
        return Polygon([(x, self.BAS + bas(x)) for x in xs] + [(x1, self.BAS), (x1, self.HAUT)]
                       + [(x, self.HAUT + haut(x)) for x in reversed(xs)])

    def bout(self, debut):
        """Un bout de plaque : (la plaque, sa vis, sa chasse). Coins ronds dehors, côté droit vers le mot."""
        chasse = self.DEBUT if debut else self.FIN
        long = chasse + (self.RECOUVRE if debut else 0.0)
        g = ouvre(rect(0, self.BAS, long + 40, self.HAUT), self.COIN).intersection(rect(-1, self.BAS - 1, long, self.HAUT + 1))
        # le bord ondule, de moins en moins en approchant du mot
        champ = bord.Champ(graine(self.cle, 'bout', debut), *self.BORD['plaque'])
        import numpy as np
        import shapely
        pts = np.asarray(shapely.segmentize(g, 1.3).exterior.coords)[:-1]
        poids = np.clip((long - pts[:, 0]) / 9.0, 0.0, 1.0)
        poids = np.sin(np.pi / 2 * poids) ** 2
        g = Polygon(pts + champ(pts) * poids[:, None]).buffer(0)
        vis = Point(self.VIS_X, (self.BAS + self.HAUT) / 2).buffer(self.VIS, quad_segs=8)
        if not debut:                                           # la fin : le même bout, retourné
            g = affinity.scale(g, -1, 1, origin=(chasse / 2.0, 0))
            vis = affinity.scale(vis, -1, 1, origin=(chasse / 2.0, 0))
        return g, vis, chasse


# ====================================================================== 3. ALTI DANTE
class PlaquesAltiDante(Plaques):
    """Le bas de la lettre trempé dans le noir, la ligne d'encre ondule ; des points noirs montent dans le rouge,
    des points rouges percent le noir."""
    cle = 'altidante'
    DEC = (-6.11, 4.75)
    NIVEAU, AMP, LAM = 37.0, 2.0, 56.0
    BLANC = 1.2
    MINCE = 7.5                                 # sous cette hauteur, une barre qui effleure le bain n'est pas trempée
    DETACHE = 3.9                               # ce qui sépare au moins un point noir de la ligne d'encre (le bord baveux en reprend)

    def franc(self, fond):
        """Une barre dont le bain ne mouille que le dessous (e, f, tirets) y prenait une écharde noire : elle reste rouge."""
        gros = ouvre(fond, self.MINCE / 2.0)
        echardes = [q for q in polygones(fond.difference(gros.buffer(0.6))) if q.area > 9.0 and q.bounds[2] - q.bounds[0] > self.MINCE]
        return sans_miettes(fond.difference(union(echardes).buffer(0.05)), 20.0) if echardes else fond

    def plaques(self, F, cle, corps, tirage, pos=(0.0, 0.0)):
        alea = random.Random(graine(self.cle, *cle))
        x0, y0, x1, y1 = F.bounds
        phase = alea.uniform(0, 2 * math.pi) if tirage > 1 or cle[0] not in tuple('LAFEURSTDIO') else 0.0
        niveau, amp = self.NIVEAU - pos[1], self.AMP

        def vague(u):
            return niveau + amp * math.sin(2 * math.pi * (u - x0) / self.LAM + phase)
        xs = [x0 - 20 + i * (x1 - x0 + 40) / 80.0 for i in range(81)]
        bain = Polygon([(u, vague(u)) for u in xs] + [(xs[-1], y0 - 60), (xs[0], y0 - 60)])
        fond = F.intersection(bain)
        rouge = glisse(F, self.DEC)
        if fond.is_empty or fond.area < 4.0:
            return {'aplat': rouge, 'trait': Polygon()}
        if F.difference(bain).area < 4.0:                           # tout est dans le bain
            return {'aplat': rouge, 'trait': F}
        fond = ferme(self.franc(fond), 2.3)                         # deux bords du bain qui se frôlent se soudent
        # les points noirs, dans le rouge qu'on voit vraiment : serrés près de la ligne, rares plus haut
        zone = prep(F.buffer(-4.6).intersection(rouge.buffer(-4.6)))
        poses = []
        for h0, h1, r0, r1, ecart, force, essais in [(5.5, 13.5, 2.6, 3.5, 3.4, 0.0, 420), (11.0, 34.0, 2.1, 2.8, 5.2, 1.5, 420)]:
            for _ in range(essais):
                u, v = alea.uniform(x0, x1), alea.uniform(niveau, niveau + h1 + amp)
                h = v - vague(u)
                if not h0 < h < h1 or alea.random() > (1 - (h - h0) / (h1 - h0)) ** force:
                    continue
                r = alea.uniform(r0, r1)
                if h - r < self.DETACHE:                            # jamais un cheveu de rouge entre un point et le bain
                    continue
                if all((u - p) ** 2 + (v - q) ** 2 > (r + c + ecart) ** 2 for p, q, c in poses) and zone.contains(Point(u, v)):
                    poses.append((u, v, r))
        points = [Point(u, v).buffer(r, quad_segs=6) for u, v, r in poses]
        # les points rouges, percés dans le noir juste sous la ligne
        zone2 = prep(fond.buffer(-6.8).intersection(rouge.buffer(-5.6)))
        perces = []
        for _ in range(260):
            u, v = alea.uniform(x0, x1), alea.uniform(niveau - 21.0, niveau)
            h = vague(u) - v
            if not 7.4 < h < 20.0 or alea.random() > (1 - h / 20.0) ** 1.4 + 0.25:
                continue
            r = alea.uniform(2.3, 3.2)
            if all((u - p) ** 2 + (v - q) ** 2 > (r + c + 4.6) ** 2 for p, q, c in perces) and zone2.contains(Point(u, v)):
                perces.append((u, v, r))
        trous = [Point(u, v).buffer(r, quad_segs=6) for u, v, r in perces]
        noir = fond.difference(union(trous)) if trous else fond
        return {'aplat': rouge, 'trait': union([noir] + points)}


# ====================================================================== 4. VRENELI
class PlaquesVreneli(Plaques):
    """Lettres rouges au pinceau, ombre noire portée en bas à droite, décollée de la lettre.
    L'ombre passe dessous : le rouge de la lettre suivante la recouvre."""
    cle = 'vreneli'
    DEC = (-6.09, 4.74)
    COUCHES = ('trait', 'aplat')
    VUE = ('aplat',)
    OMBRE = (8.53, -7.07)
    DANSE, TOURNE = 1.6, 1.6                    # chaque lettre monte ou descend un peu, et penche un peu
    RETRAIT = 2.67                              # le papier laissé entre une ombre et le rouge voisin
    ENTRE = 3.0                                 # le papier entre deux morceaux d'une même ombre (le bord baveux en reprend un peu)
    BLANC = 1.2

    def danse(self, cle, F):
        if cle[0] in ACCENTS or str(cle[0]).startswith('='):
            return 0.0, (0.0, 0.0), 0.0
        alea = random.Random(graine(self.cle, 'danse', *cle))
        b = F.bounds
        return alea.uniform(-self.TOURNE, self.TOURNE), ((b[0] + b[2]) / 2, 50.0), alea.uniform(-self.DANSE, self.DANSE)

    def plaques(self, F, cle, corps, tirage, pos=(0.0, 0.0)):
        F = self.danser(cle, F)
        p = pleine(F)
        ombre = glisse(p, self.OMBRE).difference(p.buffer(0.34))
        miette = 133.0 if cle[0] not in ACCENTS else 20.0
        ombre = self.detache(sans_miettes(ouvre(ombre, 1.6), miette), miette)
        return {'aplat': glisse(F, self.DEC), 'trait': ombre}

    def detache(self, ombre, miette):
        """Deux morceaux d'une même ombre sont franchement séparés : jamais un cheveu de papier entre eux.
        Le plus petit s'arrête avant le plus gros."""
        morceaux = sorted(polygones(ombre), key=lambda q: -q.area)
        if all(a.distance(b) >= self.ENTRE for i, a in enumerate(morceaux) for b in morceaux[:i]):
            return ombre
        gardes = []
        for q in morceaux:
            proches = [g for g in gardes if q.distance(g) < self.ENTRE]
            if proches:
                q = sans_miettes(ouvre(q.difference(union(proches).buffer(self.ENTRE)), 1.2), miette)
            gardes += polygones(q)
        return union(gardes)

    def arrange(self, couches, rec, tirage):
        """L'ombre de chaque pièce s'arrête avant le rouge de l'autre."""
        if len(couches['trait']) != 2 or any(m[0] != 'piece' for c in couches.values() for m in c):
            return couches
        rouges = [glisse(self._pieces[m[1]]['aplat'], (m[2], m[3])) for m in couches['aplat']]
        ombres = [glisse(self._pieces[m[1]]['trait'], (m[2], m[3])) for m in couches['trait']]
        if all(ombres[i].is_empty or ombres[i].distance(rouges[1 - i]) > self.RETRAIT for i in range(2)):
            return couches
        ombres = [ombres[i].difference(rouges[1 - i].buffer(self.RETRAIT)) for i in range(2)]
        return {'aplat': couches['aplat'], 'trait': [('forme', sans_miettes(ouvre(union(ombres), 1.2), 20.0))]}


# ====================================================================== 5. PINGU
class PlaquesPingu(Plaques):
    """Lettre noire d'une seule graisse ; un filet rouge creusé au milieu du trait, qui ne tombe pas pile dans son lit."""
    cle = 'pingu'
    DEC = (-1.85, 1.44)
    LIT, FILET, MINI = 1.7, 2.28, 6.2           # demi-largeur du lit creusé dans le noir, du filet rouge ; plume mini pour en porter un
    # le bord du noir est celui de la rangée validée, mesuré dessus : il ondule de 0,4 unité (écart type), sur 23 unités d'onde
    BORD = {'aplat': (30.0, 0.45), 'trait': (16.5, 0.41)}
    BLANC = 1.2
    POINTE = 1.5                                # rayon du bout d'une langue de noir entre deux lits, du fond d'une fourche du rouge

    def plaques(self, F, cle, corps, tirage, pos=(0.0, 0.0)):
        """Là où deux traits se rejoignent en angle aigu (N, V, W, K, Y...), leurs lits laissent entre eux une langue de noir,
        et les deux filets une fourche : on arrondit le bout de l'une et le fond de l'autre, qui sortaient en cheveu."""
        dessin = str(cle[0])
        if dessin.startswith('='):                                  # un glyphe fondu (cédille, ogonek) : l'âme des deux réunies
            lit, plume = self.st.glyphe_ame(dessin[1:]), self.st.R
        else:
            lit, plume = self.st.ame(dessin, corps), self.st.fil(dessin, corps)[1]
        if plume < self.MINI:                                       # trait trop fin pour porter un filet
            return {'aplat': Polygon(), 'trait': F}
        lit = self.st.fourche(lit.buffer(self.LIT - self.st.AME, quad_segs=8), self.POINTE, 2.2).intersection(F.buffer(-2.6))
        rouge = self.st.fourche(lit.buffer(self.FILET - self.LIT, quad_segs=8), self.POINTE, 1.5)
        return {'aplat': glisse(rouge, self.DEC), 'trait': F.difference(lit)}


# ====================================================================== 6. GLOBI
class PlaquesGlobi(Plaques):
    """Chaque signe dans une pastille rouge ; un croissant noir fait l'ombre de la pastille, un arc de papier son reflet."""
    cle = 'globi'
    ECH = 6.4                                   # la pastille (156,25 de diamètre) fait 1000 unités de fonte
    DEC = (-12.05, 9.37)
    R, PETIT = 78.125, 0.8
    PAS = 186.0                                 # d'une pastille à la suivante
    OMBRE, JEU = (9.37, -11.38), 1.34           # le croissant : la pastille glissée, moins la pastille un peu grossie
    LETTRE = (5.35, -6.02)                      # du centre de la pastille rouge au centre de la lettre
    REFLET = (66.05, 10.2, 5.6)                 # rayon de l'arc, épaisseur, rayon du point
    DANSE, TOURNE = 4.0, 4.5
    DEDANS = 3.0                                # la lettre reste au moins à cette distance du bord de la pastille rouge
    LOIN = 2.8                                  # et le reflet à cette distance de la lettre
    # ce qu'il doit en rester une fois tout encré : (entre la lettre et le bord, entre la lettre et le reflet).
    # Le bord tremblé déplace chaque trait d'une unité ou deux : à 3 sur le dessin, il restait parfois 1,4 sur l'imprimé.
    IMPRIME = (3.5, 2.5)
    BORD = {'aplat': (46.0, 1.1), 'trait': (28.0, 0.70)}
    # les reflets possibles : (décalage en degrés, tirage). Le premier qui ne touche pas la lettre est pris.
    REFLETS = ((0, 1), (0, 2), (0, 3), (18, 1), (-18, 1), (36, 1), (54, 1), (-36, 1), (72, 1), (90, 1), None)
    CROISSANTS = 3

    def __init__(self):
        super().__init__()
        self.pastilles = {}                     # (nom, tirage) -> (centre de la pastille rouge, petite ?)

    def danse(self, cle, F):
        if cle[0] in ACCENTS or str(cle[0]).startswith('='):
            return 0.0, (0.0, 0.0), 0.0
        alea = random.Random(graine(self.cle, 'tourne', *cle))
        b = F.bounds
        return alea.uniform(-self.TOURNE, self.TOURNE), ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), 0.0

    def plaques(self, F, cle, corps, tirage, pos=(0.0, 0.0)):
        """Ici la pièce n'est que la lettre (noire) ; la pastille et son croissant sont des pièces à part."""
        return {'aplat': Polygon(), 'trait': self.danser(cle, F)}

    # -- la pastille, autour du centre de la lettre (0, 0)
    def _centres(self, k):
        cr = (-self.LETTRE[0] * k, -self.LETTRE[1] * k)                    # centre du rouge tel qu'on le voit
        return cr, (cr[0] - self.DEC[0] * k, cr[1] - self.DEC[1] * k)      # et centre de la plaque noire

    def reflet(self, corps, variante):
        """L'arc et le point de papier d'une pastille."""
        k = self.PETIT if corps == 'pet' else 1.0
        tourne, tirage = variante
        alea = random.Random(graine(self.cle, 'reflet', corps, tirage))
        cr, _ = self._centres(k)
        d0 = alea.uniform(156, 164) + tourne
        d1 = d0 - alea.uniform(28, 36)
        rr, ep, rp = self.REFLET[0] * k, self.REFLET[1] * k, self.REFLET[2] * k
        arc = LineString([(cr[0] + rr * math.cos(math.radians(a)), cr[1] + rr * math.sin(math.radians(a))) for a in _pas(d0, d1)])
        point = Point(cr[0] + rr * math.cos(math.radians(d1 - 14)), cr[1] + rr * math.sin(math.radians(d1 - 14)))
        return union(arc.buffer(ep / 2.0, quad_segs=8), point.buffer(rp, quad_segs=8))

    def piece_pastille(self, corps, i):
        cle = ('pastille', corps, i)
        if cle not in self._pieces:
            k = self.PETIT if corps == 'pet' else 1.0
            rouge = Point(self._centres(k)[0]).buffer(self.R * k, quad_segs=24)
            if self.REFLETS[i] is not None:
                rouge = rouge.difference(self.reflet(corps, self.REFLETS[i]))
            self._pieces[cle] = {'aplat': rouge, 'trait': Polygon()}
        return cle

    def piece_croissant(self, corps, i):
        cle = ('croissant', corps, i)
        if cle not in self._pieces:
            k = self.PETIT if corps == 'pet' else 1.0
            disque = Point(self._centres(k)[1]).buffer(self.R * k, quad_segs=24)
            croissant = glisse(disque, (self.OMBRE[0] * k, self.OMBRE[1] * k)).difference(disque.buffer(self.JEU * k, quad_segs=24))
            self._pieces[cle] = {'aplat': Polygon(), 'trait': croissant}
        return cle

    def centre(self, nom, rec):
        """Le centre de la pastille d'un glyphe (là où la lettre est centrée), et si elle est petite."""
        petit = bool(rec.get('petit')) and rec['sorte'] in ('dessin', 'compose')
        if hasattr(self.st, 'pastille'):
            cx, cy, _ = self.st.pastille(nom)
        else:
            b = self.st.glyphe(nom).bounds
            cx, cy = (b[0] + b[2]) / 2, self.st.hauteur('pet' if petit else 'cap') / 2
        return cx, cy, petit

    def glyphe(self, nom, tirage=1):
        if (nom, tirage) in self._glyphes:
            return self._glyphes[(nom, tirage)]
        rec = self.st.pose(nom)
        out = super().glyphe(nom, tirage)
        if rec['sorte'] != 'vide' and not (rec['sorte'] == 'accent' and not rec['chasse']):   # une marque flottante n'a pas de pastille
            cx, cy, petit = self.centre(nom, rec)
            out = self.en_pastille(out['trait'], (cx, cy), petit, nom, tirage)
            self._glyphes[(nom, tirage)] = out
        return out

    def accent(self, nom, rec):
        """Une marque flottante se pose sur la petite capitale d'avant : elle a la taille de son accent.
        Celle d'une capitale débordait de la petite pastille."""
        if rec['chasse']:
            return super().accent(nom, rec)
        cle = (rec['dessin'], 'pet', 1)
        self.piece(*cle)
        return {c: [('piece', cle, rec['dx'], rec['dy'])] for c in self.COUCHES}

    def compose(self, nom, rec, tirage):
        """Le caron en apostrophe (Ľ) pend le long du fût : il penche avec sa lettre. Resté droit, le fût qui danse
        venait le toucher par un bout. Les autres accents restent droits au-dessus de leur lettre."""
        if rec['ancre'] != 'coin':
            return super().compose(nom, rec, tirage)
        mc = rec.get('marque_corps', 'cap')
        base, marque = (rec['base'], rec['corps'], tirage), ('%s.%s' % (rec['marque'], rec['base']), mc, tirage)
        self.piece(*base)
        if marque not in self._pieces:                              # une pièce à part : le caron penché de ce tirage
            angle, centre, _ = self.danse(base, self.forme(rec['base'], rec['corps']))
            Fm = glisse(self.forme(rec['marque'], mc), (rec['dx'], rec['dy']))
            self._pieces[marque] = {'aplat': Polygon(), 'trait': affinity.rotate(Fm, angle, origin=centre)}
        return {'aplat': [], 'trait': [('piece', base, 0.0, 0.0), ('piece', marque, 0.0, 0.0)]}

    def en_pastille(self, lettre, centre, petit, nom, tirage):
        """Met les morceaux d'une lettre dans une pastille : la lettre ne sort pas du rouge, le reflet ne touche pas la lettre.
        Les deux se jugent sur le dessin net, puis sur l'encre. Plutôt que de tourner le reflet, on recentre la lettre :
        les trois reflets ordinaires sont essayés à chaque recentrage avant le premier reflet tourné."""
        corps, k = ('pet', self.PETIT) if petit else ('cap', 1.0)
        alea = random.Random(graine(self.cle, 'pastille', nom, tirage))
        gs = [glisse(self._pieces[m[1]]['trait'], (m[2], m[3])) if m[0] == 'piece' else m[1] for m in lettre]
        net = union(gs)
        gros = prep(net.buffer(self.LOIN))
        # la lettre imprimée : mêmes clés que dans encrer(), où le croissant passe devant elle (d'où j + 1)
        encre = union([glisse(self.piece_encree(m[1], 'trait'), (m[2], m[3])) if m[0] == 'piece'
                       else self.bave(m[1], 'trait', nom, tirage, j + 1) for j, m in enumerate(lettre)])
        L = (self.LETTRE[0] * k, self.LETTRE[1] * k)
        premier = alea.randrange(3)
        ordinaires = [premier] + [i for i in range(3) if i != premier]
        retenu, reste = (0.0, len(self.REFLETS) - 1), None
        for reflets in [ordinaires] + [[i] for i in range(3, len(self.REFLETS))]:
            for f in (1.0, 0.8, 0.6, 0.4, 0.2, 0.0):            # la lettre se recentre s'il le faut
                if reste is not None and reste >= 0.0:
                    break
                rouge = (centre[0] - f * L[0], centre[1] - f * L[1])
                if not Point(rouge).buffer(self.R * k - self.DEDANS, quad_segs=24).contains(net):
                    continue
                pos = (centre[0] + (1 - f) * L[0], centre[1] + (1 - f) * L[1])
                for i in reflets:
                    if self.REFLETS[i] is not None and gros.intersects(glisse(self.reflet(corps, self.REFLETS[i]), pos)):
                        continue
                    marge, loin = self.imprime(encre, corps, i, pos)
                    manque = min(marge - self.IMPRIME[0], loin - self.IMPRIME[1])
                    if reste is None or manque > reste:         # faute de mieux, on garde le moins serré
                        retenu, reste = (f, i), manque
                    if manque >= 0.0:
                        break
        f, i = retenu
        rouge = (centre[0] - f * L[0], centre[1] - f * L[1])
        px, py = centre[0] + (1 - f) * L[0], centre[1] + (1 - f) * L[1]
        self.pastilles[(nom, tirage)] = (rouge, petit, alea.uniform(-self.DANSE, self.DANSE))
        return {'aplat': [('piece', self.piece_pastille(corps, i), px, py)],
                'trait': [('piece', self.piece_croissant(corps, 1 + alea.randrange(self.CROISSANTS)), px, py)] + list(lettre)}

    def imprime(self, encre, corps, i, pos):
        """Ce qui reste sur l'imprimé entre une lettre encrée et le bord de la pastille i posée là, et entre la lettre
        et le reflet (les blancs de la pastille encrée)."""
        rouge = glisse(self.piece_encree(self.piece_pastille(corps, i), 'aplat'), pos)
        plein = pleine(rouge)
        marge = encre.distance(plein.boundary) if plein.contains(encre) else -1.0
        reflet = [Polygon(t) for q in polygones(rouge) for t in q.interiors]
        return marge, min([encre.distance(t) for t in reflet], default=1e9)

    # -- la coquille : le O qui s'enroule (variante)
    def spirale(self, k=1.0):
        """Un O dont le trait continue en dedans et s'enroule. Autour du centre de la lettre (0, 0).
        Elle a la largeur du O, pas son rayon : l'axe du trait part plus loin que celui du O et fait un tour trois
        quarts, ce qui laisse entre deux tours un blanc d'un demi-trait. Partie du rayon du O, elle se bouchait."""
        r0, r1, tours, depart, n = 0.655 * self.R * k, 0.10 * self.R * k, 1.72, 150.0, 140
        pts = []
        for j in range(n + 1):
            u = j / n
            a = math.radians(depart + 360 * tours * u)
            r = r0 + (r1 - r0) * u
            pts.append((r * math.cos(a), -r * math.sin(a)))
        # le trait : un peu plus fin que celui des lettres, et réduit avec la pastille (c'est la même coquille en petit)
        return LineString(pts).buffer(self.st.graisse() * 0.45 * k, quad_segs=8)

    def coquille(self, petit):
        """Les couches du O en spirale (ss01)."""
        nom = 'o' if petit else 'O'
        cx, cy, _ = self.centre(nom, self.st.pose(nom))
        k = self.PETIT if petit else 1.0
        return self.en_pastille([('forme', glisse(self.spirale(k), (cx, cy)))], (cx, cy), petit, nom + '.ss01', 1)


TOUTES = {'mutz': PlaquesMutz, 'waggis': PlaquesWaggis, 'altidante': PlaquesAltiDante, 'vreneli': PlaquesVreneli,
          'pingu': PlaquesPingu, 'globi': PlaquesGlobi}


def plaques(cle):
    return TOUTES[cle]()
