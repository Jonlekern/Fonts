#!/usr/bin/env python3
"""La fabrique : des plaques d'encre aux fichiers de fonte.

Pour chaque famille :
  - une fonte en couleurs (COLR/CPAL) : chaque signe empile ses plaques, les couleurs se changent par la palette ;
  - une fonte par plaque (Aplat, Trait...) : les mêmes chasses, le même crénage, à empiler soi-même.

  python3 -B fabrique.py mutz [dossier de sortie] [glyphes séparés par des virgules]
"""
import os
import sys
import copy
import time
import pickle
import hashlib
import multiprocessing
import numpy as np
import shapely
from shapely import affinity
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
sys.dont_write_bytecode = True
import bord
import jeu
import six
import espace
import plaques as pl
from geo import union, rect

ICI = os.path.dirname(os.path.abspath(__file__))
VERSION = '1.000'
LICENCE = 'Free for personal use. Commercial use requires prior written permission from LaFleurStudio'
ASC, DESC = 960, -260
NOTDEF = [[(50, 0), (50, 700), (450, 700), (450, 0)], [(100, 50), (400, 50), (400, 650), (100, 650)]]
NOMS_COUCHES = {'aplat': 'Aplat', 'trait': 'Trait', 'plaque': 'Plaque', 'lettre': 'Lettre'}
DOSSIERS = {'mutz': 'mutz', 'waggis': 'waggis', 'altidante': 'alti-dante', 'vreneli': 'vreneli', 'pingu': 'pingu', 'globi': 'globi'}
TOLERE = 0.3                 # l'écart permis entre le bord d'encre et les courbes qui le suivent (unités de lettre)
SERRE = 0.8                  # deux morceaux d'encre plus proches que ça sont soudés en un seul contour
PORTEE = 6                   # jusqu'où une lettre se souvient de sa dernière apparition, pour changer de tirage
# Ď et Ť en petites capitales portent le vrai caron (c'est Ľ qui prend l'apostrophe). Le contrôle des carons croit voir
# des minuscules : la pièce du caron reste donc un glyphe caché, que ces lettres appellent sans passer par « caron ».
SANS_PIECE = ('caron', 'uni030C')


def rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1.0,)


def courbes(g):
    """Les courbes de Bézier d'une forme déjà encrée. Le calcul est gardé sur le disque."""
    if g is None or g.is_empty:
        return []
    h = hashlib.sha1(shapely.to_wkb(g, output_dimension=2) + repr((TOLERE, 'courbes 1')).encode()).hexdigest()
    chemin = os.path.join(pl.CACHE, h[:2], h + '.pk')
    if os.path.exists(chemin):
        with open(chemin, 'rb') as f:
            return pickle.load(f)
    cs = bord.courbes(g, TOLERE)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin + '.tmp%d' % os.getpid(), 'wb') as f:
        pickle.dump(cs, f)
    os.replace(chemin + '.tmp%d' % os.getpid(), chemin)
    return cs


def _chauffe(lot):
    """Encre et met en courbes un lot de glyphes (dans un processus à part) : le résultat attend sur le disque."""
    cle, specs = lot
    p = pl.plaques(cle)
    for nom, tirage in specs:
        for c, ms in p.encrees(nom, tirage).items():
            for g, dx, dy, k in ms:
                courbes(g)
    return len(specs)


class Fabrique:
    def __init__(self, cle, seulement=None, bavard=True):
        self.cle = cle
        self.famille = six.FAMILLE[cle]
        self.ps = self.famille.replace(' ', '')
        self.p = pl.plaques(cle)
        self.e = espace.Espace(self.p)
        self.ech = self.p.ECH
        self.bavard = bavard
        noms = [n for n in jeu.GLYPHES if seulement is None or n in seulement or n in ('space', 'uni00A0', 'o', 'O')]
        self.specs = [(n, n, 1) for n in noms] + [(n + '.t2', n, 2) for n in noms if pl.a_tirages(n)]
        self.g = {}              # nom de glyphe -> dict(chasse, sorte, nom, tirage, couches {couche: [morceaux]})
        self._cp = {}            # (clé de pièce, couche) -> courbes
        self._tt = {}            # recette -> glyphe TrueType déjà tracé
        self._kern = None
        t0 = time.time()
        self.chauffe()
        self.prepare()
        if bavard:
            print('%s : %d glyphes, %.0f s' % (self.famille, len(self.g), time.time() - t0), flush=True)

    def chauffe(self):
        """L'encre et les courbes, calculées sur tous les processeurs avant de monter les glyphes."""
        specs = [(nom, tirage) for _, nom, tirage in self.specs]
        n = min(multiprocessing.cpu_count(), 4)
        if len(specs) < 40 or n < 2:
            return
        specs.sort(key=lambda s: zlib_crc(s))                       # mélangés : chaque lot pèse à peu près pareil
        lots = [(self.cle, specs[i::n * 4]) for i in range(n * 4)]
        with multiprocessing.Pool(n) as pool:
            pool.map(_chauffe, lots)

    # ------------------------------------------------------------------ les glyphes
    def fu(self, v):
        return int(round(v * self.ech))

    def courbes_piece(self, cle, couche):
        k = (cle, couche)
        if k not in self._cp:
            self._cp[k] = courbes(self.p.piece_encree(cle, couche))
        return self._cp[k]

    def prepare(self):
        p, e = self.p, self.e
        if self.cle == 'globi':
            p.glyphe('o', 1)
        for gnom, nom, tirage in self.specs:
            rec = p.st.pose(nom)
            if rec['sorte'] == 'vide':
                self.g[gnom] = dict(chasse=self.fu(e.mesure(nom)[1]), couches={c: [] for c in p.COUCHES}, sorte='vide', nom=nom, tirage=tirage)
                continue
            enc = p.encrees(nom, tirage)
            sorte = e.sorte(nom, rec)
            if self.cle == 'globi':
                ox, oy, chasse = self.pose_globi(nom, tirage)
            else:
                (ox, chasse), oy = e.mesure(nom, tirage), 0.0
            self.g[gnom] = dict(chasse=self.fu(chasse), sorte=sorte, nom=nom, tirage=tirage, couches=self.couches(enc, ox, oy))
            if self.cle == 'waggis' and sorte != 'marque':
                self.g[gnom]['couches']['plaque'] = [('forme', courbes(p.carreau(chasse, gnom)), 0, 0)]
        self.speciaux()

    def couches(self, enc, ox, oy):
        """Les morceaux encrés d'un glyphe, posés en unités de fonte : ('piece', clé, X, Y) ou ('forme', courbes, X, Y)."""
        p = self.p
        out = {}
        for c in p.COUCHES:
            items = []
            for g, dx, dy, cle in enc.get(c, []):
                if cle is not None:
                    items.append(('piece', cle, self.fu(dx + ox), self.fu(dy + oy)))
                else:
                    items.append(('forme', courbes(g), self.fu(ox), self.fu(oy)))
            if len(items) > 1 and all(it[0] == 'piece' for it in items):
                # deux pièces que l'encre a rapprochées jusqu'à se toucher : un seul contour
                gs = [affinity.translate(p.piece_encree(it[1], c), it[2] / self.ech, it[3] / self.ech) for it in items]
                if any(gs[i].distance(gs[j]) < SERRE for i in range(len(gs)) for j in range(i)):
                    items = [('forme', courbes(union(gs)), 0, 0)]
            out[c] = items
        return out

    def pose_globi(self, nom, tirage):
        """Où poser un glyphe de Globi : la pastille au milieu de sa chasse, toutes les pastilles posées sur la même ligne.
        Une marque flottante n'a ni pastille ni chasse : elle se pose au-dessus de la lettre d'avant."""
        p = self.p
        if (nom, tirage) not in p.pastilles:
            b = p.vue(p.formes(nom, tirage)).bounds
            ox0, oy0, ch0 = self.pose_globi('o', 1)
            return -(b[0] + b[2]) / 2 - ch0 / 2, oy0, 0.0
        (rx, ry), petit, saut = p.pastilles[(nom, tirage)]
        k = p.PETIT if petit else 1.0
        large = (2 * p.R + p.OMBRE[0] - p.DEC[0]) * k              # la pastille et son croissant
        chasse = p.PAS * k
        sol = 50.0 - p.LETTRE[1] - p.R                              # le bas d'une grande pastille
        return (chasse - large) / 2 + p.R * k - rx, sol + p.R * k - ry + saut * k, chasse

    def speciaux(self):
        p = self.p
        if self.cle == 'waggis':
            for nom, debut in (('plaque.debut', True), ('plaque.fin', False)):
                g, vis, chasse = p.bout(debut)
                if debut:                                           # le bord ondule : on cale l'encre sur l'origine
                    dx = -g.bounds[0]
                    g, vis, chasse = affinity.translate(g, dx, 0), affinity.translate(vis, dx, 0), chasse + dx
                else:
                    chasse = max(chasse, g.bounds[2])
                self.g[nom] = dict(chasse=self.fu(chasse), sorte='bout', nom=nom, tirage=1, couches={
                    'plaque': [('forme', courbes(g), 0, 0)],
                    'lettre': [('forme', courbes(p.bave(vis, 'lettre', nom)), 0, 0)], 'aplat': []})
                cadre = g.difference(g.buffer(-4.0))
                self.g[nom]['secours'] = courbes(cadre)
            mot = self.e.r['mot']
            self.g['space.ss01'] = dict(chasse=self.fu(mot), sorte='signe', nom='space.ss01', tirage=1, couches={
                'plaque': [('forme', courbes(p.carreau(mot, 'space.ss01')), 0, 0)], 'lettre': [], 'aplat': []})
        if self.cle == 'globi' and 'O' in self.g:
            for nom, petit in (('O.ss01', False), ('o.ss01', True)):
                enc = p.encrer(p.coquille(petit), nom, 1)
                ox, oy, chasse = self.pose_globi(nom, 1)
                self.g[nom] = dict(chasse=self.fu(chasse), sorte='lettre', nom=nom, tirage=1, couches=self.couches(enc, ox, oy))

    # ------------------------------------------------------------------ une couche -> des recettes de glyphes
    def nom_piece(self, cle):
        dessin, corps, tirage = cle
        if dessin in ('pastille', 'croissant'):
            return '%s.%s%d' % (dessin, corps, tirage)
        return '%s.%s%s' % (dessin, corps, '.t2' if tirage == 2 else '')

    def monte(self, couche, nom_de):
        """Les glyphes d'une couche : {nom: ('simple', [(courbes, X, Y)]) | ('compose', [(glyphe, X, Y)]) | ('vide',)}.
        Une pièce n'est dessinée qu'une fois : le premier glyphe qui n'est fait que d'elle la porte, les autres y renvoient."""
        porte, out = {}, {}
        for gnom, d in self.g.items():
            items = d['couches'][couche]
            if len(items) == 1 and items[0][0] == 'piece' and items[0][1] not in porte and gnom not in SANS_PIECE:
                _, cle, X, Y = items[0]
                porte[cle] = (nom_de(gnom), X, Y)
                out[nom_de(gnom)] = ('simple', [(self.courbes_piece(cle, couche), X, Y)])
        for gnom, d in self.g.items():                              # les pièces qu'aucun glyphe ne porte seul : un glyphe caché
            items = d['couches'][couche]
            if nom_de(gnom) in out or not items or any(it[0] != 'piece' for it in items):
                continue
            for _, cle, X, Y in items:
                if cle not in porte:
                    n = nom_de(self.nom_piece(cle))
                    porte[cle] = (n, X, Y)                          # dessinée là où elle sert d'abord
                    out[n] = ('simple', [(self.courbes_piece(cle, couche), X, Y)])
        for gnom, d in self.g.items():
            n = nom_de(gnom)
            if n in out:
                continue
            items = d['couches'][couche]
            if not items:
                out[n] = ('vide',)
            elif all(it[0] == 'piece' for it in items):
                out[n] = ('compose', [(porte[cle][0], X - porte[cle][1], Y - porte[cle][2]) for _, cle, X, Y in items])
            else:
                out[n] = ('simple', [(self.courbes_piece(it[1], couche) if it[0] == 'piece' else it[1], it[2], it[3]) for it in items])
        return out

    def trace(self, recette):
        """Une recette -> un glyphe TrueType."""
        if recette[0] == 'simple':
            cle = tuple((id(cs), X, Y) for cs, X, Y in recette[1])
            if cle not in self._tt:
                stylo = TTGlyphPen(None)
                for cs, X, Y in recette[1]:
                    bord.dessine(cs, stylo, self.ech, X / self.ech, Y / self.ech)
                self._tt[cle] = stylo.glyph()
            return copy.deepcopy(self._tt[cle])
        if recette[0] == 'compose':
            g = Glyph()
            g.numberOfContours = -1
            g.components = []
            for nomc, X, Y in recette[1]:
                c = GlyphComponent()
                c.glyphName, c.x, c.y, c.flags = nomc, int(X), int(Y), 0x4
                g.components.append(c)
            if len(g.components) > 1:
                g.components[0].flags |= 0x0400                     # les composants peuvent se recouvrir
            return g
        return TTGlyphPen(None).glyph()

    # ------------------------------------------------------------------ les fonctions OpenType
    def code(self):
        """Le code des fonctions (feaLib) : tirages qui alternent, variantes, bouts de plaque, crénage, classes."""
        g = self.g
        L = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;']
        cl = lambda noms: '[' + ' '.join(noms) + ']'
        t2 = [n for n in g if n.endswith('.t2')]
        t1 = [n[:-3] for n in t2]
        encre = [n for n, d in g.items() if d['sorte'] not in ('vide', 'marque', 'bout')]
        marques = [n for n, d in g.items() if d['sorte'] == 'marque']
        if self.cle == 'waggis':
            L += ['feature ss01 {', '  featureNames { name "Plaque continue"; };',
                  '  sub space by space.ss01;', '  sub uni00A0 by space.ss01;', '} ss01;']
            L += ['lookup DEBUT {'] + ['  sub %s by plaque.debut %s;' % (n, n) for n in encre] + ['} DEBUT;']
            L += ['lookup FIN {'] + ['  sub %s by %s plaque.fin;' % (n, n) for n in encre] + ['} FIN;']
        if self.cle == 'globi' and 'O.ss01' in g:
            L += ['feature ss01 {', '  featureNames { name "Coquille"; };', '  sub O by O.ss01;', '  sub o by o.ss01;', '} ss01;']
        # Les tirages : c'est la même lettre qui alterne. Une lettre prend son second tirage quand sa dernière apparition,
        # dans les PORTEE signes d'avant, était au premier : ANANAS ne montre pas trois fois le même A.
        regles = []
        tous = list(g)
        for i, n in enumerate(t1):
            L.append('@S%d = %s;' % (i, cl([m for m in tous if m not in (n, n + '.t2')])))
            for d in range(PORTEE):
                regles.append("    sub %s %s%s' by %s.t2;" % (n, '@S%d ' % i * d, n, n))
        if t2 or self.cle == 'waggis':
            L += ['feature calt {']
            if t2:
                L += ['  lookup TIRAGES {'] + regles + ['  } TIRAGES;']
            if self.cle == 'waggis':
                L += ['  lookup POSE_DEBUT {', '    lookupflag IgnoreMarks;', '    ignore sub %s %s\';' % (cl(encre), cl(encre)),
                      '    sub %s\' lookup DEBUT;' % cl(encre), '  } POSE_DEBUT;',
                      '  lookup POSE_FIN {', '    lookupflag IgnoreMarks;', '    ignore sub %s\' %s;' % (cl(encre), cl(encre)),
                      '    sub %s\' lookup FIN;' % cl(encre), '  } POSE_FIN;']
            L += ['} calt;']
        L += self.code_kern()
        bases = [n for n in self.ordre if n not in marques and n != '.notdef']
        L += ['table GDEF {', '  GlyphClassDef %s, , %s, ;' % (cl(bases), cl(marques)), '} GDEF;']
        return '\n'.join(L)

    def code_kern(self):
        if self._kern is None:
            self._kern = self.kern()
        gauche, droite, table = self._kern
        if not table:
            return []
        L = []
        for pre, fam, rang in (('kG', gauche, 0), ('kD', droite, 1)):
            for f, membres in fam.items():
                if any(k[rang] == f for k in table):
                    L.append('@%s_%s = [%s];' % (pre, f, ' '.join(membres)))
        L.append('feature kern {')
        for (a, b), v in sorted(table.items()):
            L.append('  pos @kG_%s @kD_%s %d;' % (a, b, v))
        L.append('} kern;')
        return L

    def kern(self):
        g = self.g
        if self.cle == 'globi':
            return self.kern_globi()
        nom_de = {(d['nom'], d['tirage']): n for n, d in g.items() if d['sorte'] not in ('vide', 'bout') and (d['nom'], d['tirage']) in self.e.infos}
        gauche, droite, table = self.e.crenage(list(nom_de))
        return ({f: [nom_de[k] for k in m] for f, m in gauche.items()}, {f: [nom_de[k] for k in m] for f, m in droite.items()}, table)

    def kern_globi(self):
        """Entre deux pastilles, le même blanc quelle que soit leur taille."""
        p = self.p
        formes = {}
        for petit in (False, True):
            nom = 'o' if petit else 'O'
            ox, oy, chasse = self.pose_globi(nom, 1)
            formes[petit] = (affinity.translate(p.vue(p.formes(nom, 1)), ox, oy), chasse)
        ref = formes[False][0].distance(affinity.translate(formes[False][0], formes[False][1], 0))
        table = {}
        for a in (False, True):
            for b in (False, True):
                d = formes[a][0].distance(affinity.translate(formes[b][0], formes[a][1], 0))
                v = self.fu(ref * ((p.PETIT if a else 1.0) + (p.PETIT if b else 1.0)) / 2 - d)
                if abs(v) >= 8:
                    table[('pet' if a else 'cap', 'pet' if b else 'cap')] = v
        petits = [n for n, d in self.g.items() if d['sorte'] not in ('vide', 'marque') and p.pastilles.get((d['nom'], d['tirage']), (0, False))[1]]
        grands = [n for n, d in self.g.items() if d['sorte'] not in ('vide', 'marque') and n not in petits and d['nom'] not in jeu.CHIFFRES]
        fam = {'cap': grands, 'pet': petits}
        return fam, fam, table

    # ------------------------------------------------------------------ une fonte
    def noms(self, couche):
        fam = self.famille if couche is None else '%s %s' % (self.famille, NOMS_COUCHES[couche])
        ps = '%s%s-Regular' % (self.ps, '' if couche is None else NOMS_COUCHES[couche])
        noms = {'copyright': '© 2026 LaFleurStudio. All rights reserved.', 'familyName': fam, 'styleName': 'Regular',
                'uniqueFontIdentifier': '%s;LFST;%s' % (VERSION, ps), 'fullName': fam, 'version': 'Version ' + VERSION,
                'psName': ps, 'manufacturer': 'LaFleurStudio', 'designer': 'Jonathan Kern',
                'vendorURL': 'https://jonlekern.github.io/Fonts/', 'licenseDescription': LICENCE,
                'licenseInfoURL': 'https://github.com/Jonlekern/Fonts/blob/main/%s/LICENCE.txt' % DOSSIERS[self.cle]}
        return ps, noms

    def secours(self, n, recettes):
        """Le glyphe de base de la fonte en couleurs : ce qu'on voit là où la couleur ne passe pas, et la boîte de toutes les couches."""
        d, p = self.g[n], self.p
        if 'secours' in d:
            return ('simple', [(d['secours'], 0, 0)])
        comps = []
        for c in p.COUCHES:
            if self.cle == 'waggis' and c != 'lettre':
                continue
            r = recettes.get(n + '.' + c, ('vide',))
            if r[0] == 'simple':
                comps.append((n + '.' + c, 0, 0))
            elif r[0] == 'compose':                                 # pas de composant dans un composant : on prend ses pièces
                comps += r[1]
        if self.cle == 'waggis' and d['couches']['plaque']:
            comps += self.rails(d['chasse'] + self.fu(p.RECOUVRE))
        return ('compose', comps) if comps else ('vide',)

    def rails(self, large):
        """Les deux bords de la plaque, faits de tronçons posés bout à bout (ils se recouvrent)."""
        t = 512 if large >= 512 else 128
        if large < 128:
            t = 32
        n = max(int(np.ceil(large / t)), 1)
        if n == 1:
            return [('rail.%d' % t, 0, 0)]
        return [('rail.%d' % t, int(round(i * (large - t) / (n - 1))), 0) for i in range(n)]

    def fonte(self, couche, hauteurs=None):
        """Fabrique une fonte : couche=None pour la fonte en couleurs, sinon le nom d'une plaque."""
        p, g = self.p, self.g
        base = list(g)
        if couche is None:
            recettes = {}
            for c in p.COUCHES:
                recettes.update(self.monte(c, lambda n, c=c: n + '.' + c))
            recettes = {n: r for n, r in recettes.items() if r[0] != 'vide'}     # pas de glyphe pour une couche sans encre
            if self.cle == 'waggis':
                for t in (512, 128, 32):
                    h0, h1, e = p.BAS, p.HAUT, 4.0
                    r = union(rect(0, h0, t / self.ech, h0 + e), rect(0, h1 - e, t / self.ech, h1))
                    recettes['rail.%d' % t] = ('simple', [(bord.courbes(r, TOLERE), 0, 0)])
            for n in base:
                recettes[n] = self.secours(n, recettes)
            servis = {c[0] for r in recettes.values() if r[0] == 'compose' for c in r[1]}
            recettes = {n: r for n, r in recettes.items() if not n.startswith('rail.') or n in servis}     # pas de tronçon sans emploi
        else:
            recettes = self.monte(couche, lambda n: n)
        self.ordre = ['.notdef'] + base + [n for n in recettes if n not in g]
        gl = {n: self.trace(recettes[n]) for n in self.ordre[1:]}
        nd = TTGlyphPen(None)
        for c in NOTDEF:
            nd.moveTo(c[0])
            for q in c[1:]:
                nd.lineTo(q)
            nd.closePath()
        gl['.notdef'] = nd.glyph()
        fb = FontBuilder(1000, isTTF=True)
        fb.setupGlyphOrder(self.ordre)
        fb.setupCharacterMap({code: n for code, n in jeu.CMAP.items() if n in g})
        fb.setupGlyf(gl)
        glyf = fb.font['glyf']
        la = {}
        for n in self.ordre:
            glyf[n].recalcBounds(glyf)
            racine = n if n in g else n.rsplit('.', 1)[0]
            vide = not glyf[n].numberOfContours
            if n == '.notdef':
                chasse = 500
            elif racine in g:
                chasse = g[racine]['chasse']
            else:                                                   # une pièce qu'on ne tape jamais : sa largeur d'encre
                chasse = 0 if vide else max(glyf[n].xMax, 0)
            la[n] = (chasse, 0 if vide else glyf[n].xMin)
        if hauteurs is None:
            # la ligne monte au-dessus du plus haut accent ; dessous, la profondeur courante
            haut = max(glyf[n].yMax for n in self.ordre if glyf[n].numberOfContours)
            bas = min(glyf[n].yMin for n in self.ordre if glyf[n].numberOfContours)
            hauteurs = (max(ASC, int(np.ceil(haut / 10.0)) * 10), DESC, haut, bas)
        asc, desc, haut, bas = hauteurs
        ps, noms = self.noms(couche)
        if couche is not None:
            noms['typographicFamily'] = self.famille
            noms['typographicSubfamily'] = NOMS_COUCHES[couche]
        fb.setupHorizontalMetrics(la)
        fb.setupHorizontalHeader(ascent=asc, descent=desc)
        fb.setupNameTable(noms, mac=False)
        fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0, usWinAscent=haut, usWinDescent=-bas,
                    sxHeight=self.fu(p.st.hauteur('pet')), sCapHeight=self.fu(100.0), usWeightClass=400, achVendID='LFST', fsType=4,
                    fsSelection=(1 << 7) | (1 << 6), version=4, ulCodePageRange1=1, sFamilyClass=0)
        fb.setupPost(italicAngle=0, underlinePosition=-150, underlineThickness=60)
        if couche is None:
            couches = {}
            for n in base:
                cs = [(n + '.' + c, p.ENCRES[c]) for c in p.COUCHES if n + '.' + c in recettes]
                if cs:
                    couches[n] = cs
            fb.setupCOLR(couches)
            noms_encres = [NOMS_COUCHES[c] for c in sorted((c for c in p.COUCHES if p.ENCRES[c] != pl.TEXTE), key=lambda c: p.ENCRES[c])]
            if p.SOMBRE:
                fb.setupCPAL([[rgb(h) for h in p.PALETTE], [rgb(h) for h in p.SOMBRE]], paletteTypes=[1, 2],
                             paletteLabels=['Fond clair', 'Fond sombre'], paletteEntryLabels=noms_encres)
            else:
                fb.setupCPAL([[rgb(h) for h in p.PALETTE]], paletteTypes=[3], paletteLabels=['Encres'], paletteEntryLabels=noms_encres)
        f = fb.font
        f['head'].fontRevision = float(VERSION)
        addOpenTypeFeaturesFromString(f, self.code())
        f['OS/2'].recalcUnicodeRanges(f)
        f['OS/2'].recalcCodePageRanges(f)
        f['OS/2'].recalcAvgCharWidth(f)
        prep = newTable('prep')
        prep.program = ttProgram.Program()
        prep.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]'])
        f['prep'] = prep
        gasp = newTable('gasp')
        gasp.version = 1
        gasp.gaspRange = {0xFFFF: 15}
        f['gasp'] = gasp
        return ps, f, hauteurs

    def tout(self, sortie):
        """La fonte en couleurs, puis une fonte par plaque. Renvoie les chemins des TTF."""
        os.makedirs(os.path.join(sortie, 'ttf'), exist_ok=True)
        os.makedirs(os.path.join(sortie, 'woff2'), exist_ok=True)
        chemins, hauteurs = [], None
        for couche in (None,) + tuple(self.p.COUCHES):
            ps, f, hauteurs = self.fonte(couche, hauteurs)
            chemin = os.path.join(sortie, 'ttf', ps + '.ttf')
            f.save(chemin)
            w = TTFont(chemin)
            w.flavor = 'woff2'
            w.save(os.path.join(sortie, 'woff2', ps + '.woff2'))
            if self.bavard:
                n = sum(len(f['glyf'][x].coordinates) for x in f['glyf'].keys() if f['glyf'][x].numberOfContours > 0)
                print('  %-30s %4d glyphes %7d points %7d octets  woff2 %7d' % (
                    ps + '.ttf', len(f.getGlyphOrder()), n, os.path.getsize(chemin), os.path.getsize(os.path.join(sortie, 'woff2', ps + '.woff2'))), flush=True)
            chemins.append(chemin)
        if self.bavard:
            print('  hauteurs', hauteurs, ' crénage : %d paires de familles' % len(self._kern[2]), flush=True)
        return chemins


def zlib_crc(s):
    import zlib
    return zlib.crc32(repr(s).encode())


if __name__ == '__main__':
    cle = sys.argv[1]
    sortie = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ICI, 'sortie', DOSSIERS[cle])
    seulement = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else None
    t0 = time.time()
    Fabrique(cle, seulement).tout(sortie)
    print('  %.0f s en tout' % (time.time() - t0))
