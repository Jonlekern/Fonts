"""La fabrique : des courbes aux fichiers de fonte, une graisse à la fois."""
import os, math
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.misc.roundTools import noRound
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables import ttProgram
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
import jeu, espace, regles
from formes import segments
from lettres import GRAISSES

FAMILLES, VERSION = {True: 'Fe3C', False: 'Fe3C Lisse'}, '1.000'          # avec les rivets, sans les rivets : le même dessin, les mêmes largeurs
LICENCE = 'Free for personal use. Commercial use requires prior written permission from LaFleurStudio'
LISSE = ' Lisse is the smooth cut: the same letters and the same widths, without the rivet holes.'
SOURCE = 'Wrought iron capitals drawn from the grille of an old door in Prague: flat bars, ram horns, sabres, scrolls and rivets. Named after Fe3C, iron carbide, the compound that makes steel hard: three atoms of iron for one of carbon.'
ASC, DESC = 980, -270
FIN = 2                                            # tout se dessine sur 1000 unités et s'écrit sur 2000 : les petits rayons restent ronds
NOTDEF = [[(50, 0), (50, 700), (450, 700), (450, 0)], [(100, 50), (400, 50), (400, 650), (100, 650)]]


def net(c, dx):
    """un contour en demi-unités, sans doublon ni point inutile sur une droite"""
    r = lambda p: (round(FIN*(p[0]+dx))/FIN, round(FIN*p[1])/FIN); s = []; a = None
    for v, p in c:
        if v == 'moveTo': a = d = r(p[0])
        elif v in ('lineTo', 'curveTo', 'qCurveTo'):
            q = tuple(map(r, p))
            if math.dist(q[-1], a) < 1.5/FIN: continue
            s.append((v, a, q)); a = q[-1]
    if a != d: s.append(('lineTo', a, (d,)))
    fini = False
    while not fini:
        fini = True
        for i in range(len(s)):
            (v, a, p), (w, b, q) = s[i-1], s[i]
            if v == w == 'lineTo':
                l = math.dist(a, q[0]); h = abs((q[0][0]-a[0])*(a[1]-b[1])-(a[0]-b[0])*(q[0][1]-a[1]))/l if l else 0
                if h < .8/FIN: s[i-1] = ('lineTo', a, q); del s[i]; fini = False; break
    return s


def trace(g, dx):
    pen = TTGlyphPen(None); cu = Cu2QuPen(pen, .3, reverse_direction=False)
    for c in segments(g):
        s = net(c, dx)
        if len(s) < 2: continue
        cu.moveTo(s[0][1])
        for v, _, p in s: getattr(cu, v)(*p)
        cu.closePath()
    return pen.glyph(round=noRound)


def oriente(g):
    """les pleins dans le sens des aiguilles, les vides dans l'autre"""
    g.simplify(fix_winding=True, keep_starting_points=False, clockwise=True); return g


class Fonte:
    def __init__(self, style, rivets=True): self.style, self.rivets, self.famille = style, rivets, FAMILLES[rivets]; self.poids, T = GRAISSES[style]; self.J = jeu.Jeu(T, rivets); self.E = espace.Espace(self.J); self.fea = regles.code_fea(self.J, self.E)

    def fonte(self):
        J, E = self.J, self.E; nd = TTGlyphPen(None)
        for c in NOTDEF:
            nd.moveTo(c[0]); [nd.lineTo(q) for q in c[1:]]; nd.closePath()
        gl = {'.notdef': nd.glyph(), 'space': TTGlyphPen(None).glyph(), 'uni00A0': TTGlyphPen(None).glyph()}; ch = {'.notdef': 500, 'space': espace.MOT, 'uni00A0': espace.MOT}
        for n, g in J.forme.items():
            o, ch[n] = E.pose[n]
            if n in J.compo or n.endswith('.tf'): continue
            gl[n] = trace(oriente(g), o)
        for n in J.forme:
            if n in gl: continue
            pen = TTGlyphPen(gl); o = E.pose[n][0]
            if n.endswith('.tf'): pen.addComponent(n[:-3], (1, 0, 0, 1, o-E.pose[n[:-3]][0], 0))
            else: l, a, x, y = J.compo[n]; pen.addComponent(l, (1, 0, 0, 1, o-E.pose[l][0], 0)); pen.addComponent(a, (1, 0, 0, 1, o+x, y))
            gl[n] = pen.glyph(round=noRound)
        fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(list(gl)); fb.setupCharacterMap(J.cmap); fb.setupGlyf(gl); glyf = fb.font['glyf']
        for n in gl: glyf[n].recalcBounds(glyf)
        plein = [n for n in gl if glyf[n].numberOfContours]; haut, bas = max(glyf[n].yMax for n in plein), min(glyf[n].yMin for n in plein); style, gras = self.style, self.style == 'Bold'; FAMILLE = self.famille; ps = f'{FAMILLE.replace(" ", "")}-{style}'; lie = style in ('Regular', 'Bold')
        fb.setupHorizontalMetrics({n: (ch[n], glyf[n].xMin if n in plein else 0) for n in gl}); fb.setupHorizontalHeader(ascent=ASC, descent=DESC)
        noms = {'copyright': '© 2026 LaFleurStudio. All rights reserved.', 'familyName': FAMILLE if lie else f'{FAMILLE} {style}', 'styleName': style if lie else 'Regular', 'uniqueFontIdentifier': f'{VERSION};LFST;{ps}', 'fullName': f'{FAMILLE} {style}', 'version': 'Version '+VERSION, 'psName': ps,
                'manufacturer': 'LaFleurStudio', 'designer': 'Jonathan Kern', 'description': SOURCE if self.rivets else SOURCE+LISSE, 'vendorURL': 'https://jonlekern.github.io/Fonts/', 'licenseDescription': LICENCE, 'licenseInfoURL': 'https://github.com/Jonlekern/Fonts/blob/main/fe3c/LICENCE.txt'}
        if not lie: noms |= {'typographicFamily': FAMILLE, 'typographicSubfamily': style}
        fb.setupNameTable(noms, mac=False)
        fb.setupOS2(sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0, usWinAscent=max(haut, ASC), usWinDescent=max(-bas, -DESC), sxHeight=700, sCapHeight=700, usWeightClass=self.poids, achVendID='LFST', fsType=0, fsSelection=(1 << 7) | (1 << 5 if gras else 1 << 6), version=4, ulCodePageRange1=1, sFamilyClass=0)
        if gras: fb.font['head'].macStyle = 1
        fb.setupPost(italicAngle=0, underlinePosition=-160, underlineThickness=60); f = fb.font; f['head'].fontRevision = float(VERSION); addOpenTypeFeaturesFromString(f, self.fea)
        f['OS/2'].recalcUnicodeRanges(f); f['OS/2'].recalcCodePageRanges(f); f['OS/2'].recalcAvgCharWidth(f)
        p = newTable('prep'); p.program = ttProgram.Program(); p.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); f['prep'] = p; g = newTable('gasp'); g.version = 1; g.gaspRange = {0xFFFF: 15}; f['gasp'] = g
        scale_upem(f, 1000*FIN); return ps, f

    def ecrit(self, sortie):
        for d in ('ttf', 'woff2'): os.makedirs(os.path.join(sortie, d), exist_ok=True)
        ps, f = self.fonte(); p = os.path.join(sortie, 'ttf', ps+'.ttf'); f.save(p); w = TTFont(p); w.flavor = 'woff2'; q = os.path.join(sortie, 'woff2', ps+'.woff2'); w.save(q); return [p, q]
