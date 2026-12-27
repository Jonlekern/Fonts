"""La fabrique : des polygones aux fichiers de fonte.

  Echoppe-Regular          une seule encre
  EchoppeCouleur-Regular   deux encres (COLR/CPAL) : la lettre prend la couleur du texte, l'outil celle de la palette
"""
import os, math
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
import jeu, espace, regles

VERSION = '1.000'
LICENCE = 'Free for personal use. Commercial use requires prior written permission from LaFleurStudio'
ASC, DESC = 960, -260
TEXTE = 0xFFFF
PALETTES = [('Fond clair', 1, '#C4321F'), ('Fond sombre', 2, '#F2A33A')]
NOTDEF = [[(50, 0), (50, 700), (450, 700), (450, 0)], [(100, 50), (400, 50), (400, 650), (100, 650)]]


def net(c, dx=0, court=5.0, droit=1.1):
    """Un contour en unités entières, sans point en trop : ni doublon, ni miette, ni point sur une ligne droite."""
    p = [(round(x + dx), round(y)) for x, y in list(c.coords)[:-1]]; fini = False
    while not fini and len(p) > 3:
        fini = True
        for i in range(len(p)):
            a, b, d = p[i - 1], p[i], p[(i + 1) % len(p)]; l = math.dist(a, d)
            h = abs((d[0] - a[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (d[1] - a[1])) / l if l else 0
            if math.dist(a, b) < court or h < droit: del p[i]; fini = False; break
    return p


def contours(g, dx):
    r = []
    for p in getattr(g, 'geoms', [g]):
        p = orient(p, -1.0); r += [net(c, dx) for c in (p.exterior, *p.interiors)]
    return [c for c in r if len(c) > 2]


def trace(cs):
    pen = TTGlyphPen(None)
    for c in cs:
        pen.moveTo(c[0])
        for q in c[1:]: pen.lineTo(q)
        pen.closePath()
    return pen.glyph()


class Fonte:
    def __init__(self):
        self.J = jeu.Jeu(); self.E = espace.Espace(self.J); self.fea_kern = None
        self.C = {n: contours(self.J.encre(n), self.E.pose[n][0]) for n in self.J.lettre}

    def noms(self, couleur):
        fam = 'Echoppe Couleur' if couleur else 'Echoppe'; ps = fam.replace(' ', '') + '-Regular'
        return ps, {'copyright': '© 2026 LaFleurStudio. All rights reserved.', 'familyName': fam, 'styleName': 'Regular', 'uniqueFontIdentifier': f'{VERSION};LFST;{ps}', 'fullName': fam + ' Regular',
                    'version': 'Version ' + VERSION, 'psName': ps, 'manufacturer': 'LaFleurStudio', 'designer': 'Jonathan Kern', 'vendorURL': 'https://jonlekern.github.io/Fonts/', 'licenseDescription': LICENCE,
                    'licenseInfoURL': 'https://github.com/Jonlekern/Fonts/blob/main/echoppe/LICENCE.txt'}

    def fonte(self, couleur=False):
        J, E = self.J, self.E; gl = {'.notdef': trace(NOTDEF), 'space': trace([]), 'uni00A0': trace([])}; ch = {'.notdef': 500, 'space': espace.MOT, 'uni00A0': espace.MOT}; couches = {}
        for n, c in self.C.items(): gl[n] = trace(c); ch[n] = E.pose[n][1]
        if couleur:
            for n in J.lettre:
                if J.outil[n] is None: continue
                for q, g in (('lettre', J.lettre[n]), ('outil', J.outil[n])): gl[f'{n}.{q}'] = trace(contours(g, E.pose[n][0])); ch[f'{n}.{q}'] = E.pose[n][1]
                couches[n] = [(n + '.lettre', TEXTE), (n + '.outil', 0)]
        for n, (b, q) in J.accent.items():                          # Ľ, ď, ľ, ť : la lettre et sa cale, en deux pièces
            if 'caron' not in n or n[0] not in jeu.CORNE: continue
            for v in ('', '.t2', '.ss01'):
                if n + v not in gl: continue
                c = J.corps[n + v]; x = self.E.pose[n + v][0]; pen = TTGlyphPen(gl); pen.addComponent(c, (1, 0, 0, 1, x - E.pose[c][0], 0))
                x0, y0 = q.bounds[0] - J.A['caron.alt'].bounds[0], q.bounds[1] - J.A['caron.alt'].bounds[1]; pen.addComponent('caron.alt', (1, 0, 0, 1, round(x + x0), round(y0))); gl[n + v] = pen.glyph()
        fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(list(gl)); fb.setupCharacterMap({c: n for c, n in jeu.CMAP.items()}); fb.setupGlyf(gl); glyf = fb.font['glyf']
        for n in gl: glyf[n].recalcBounds(glyf)
        plein = [n for n in gl if glyf[n].numberOfContours]; haut, bas = max(glyf[n].yMax for n in plein), min(glyf[n].yMin for n in plein)
        ps, noms = self.noms(couleur)
        fb.setupHorizontalMetrics({n: (ch[n], glyf[n].xMin if n in plein else 0) for n in gl}); fb.setupHorizontalHeader(ascent=ASC, descent=DESC); fb.setupNameTable(noms, mac=False)
        fb.setupOS2(sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0, usWinAscent=max(haut, ASC), usWinDescent=max(-bas, -DESC), sxHeight=640, sCapHeight=748, usWeightClass=400, achVendID='LFST', fsType=4,
                    fsSelection=(1 << 7) | (1 << 6), version=4, ulCodePageRange1=1, sFamilyClass=0)
        fb.setupPost(italicAngle=0, underlinePosition=-150, underlineThickness=72)
        if couleur:
            rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1.0,)
            fb.setupCOLR(couches); fb.setupCPAL([[rgb(h)] for _, _, h in PALETTES], paletteTypes=[t for _, t, _ in PALETTES], paletteLabels=[n for n, _, _ in PALETTES], paletteEntryLabels=['Outil'])
        f = fb.font; f['head'].fontRevision = float(VERSION); addOpenTypeFeaturesFromString(f, regles.code_fea(self))
        f['OS/2'].recalcUnicodeRanges(f); f['OS/2'].recalcCodePageRanges(f); f['OS/2'].recalcAvgCharWidth(f)
        prep = newTable('prep'); prep.program = ttProgram.Program(); prep.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); f['prep'] = prep
        gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 15}; f['gasp'] = gasp
        return ps, f

    def tout(self, sortie):
        r = []
        for d in ('ttf', 'woff2'): os.makedirs(os.path.join(sortie, d), exist_ok=True)
        for couleur in (False, True):
            ps, f = self.fonte(couleur); p = os.path.join(sortie, 'ttf', ps + '.ttf'); f.save(p); w = TTFont(p); w.flavor = 'woff2'; q = os.path.join(sortie, 'woff2', ps + '.woff2'); w.save(q); r += [p, q]
        return r
