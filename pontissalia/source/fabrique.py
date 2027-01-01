"""La fabrique : des courbes aux fichiers de fonte, une graisse à la fois."""
import os, sys, math, subprocess
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
import numpy as np
from fontTools.otlLib.builder import buildPairPosGlyphs, buildValue
from fontTools.ttLib.tables import otTables
from shapely.affinity import translate
import jeu, espace, regles
from formes import plat, segments
from lettres import GRAISSES

FAMILLE, VERSION = 'Pontissalia', '1.002'
LICENCE = 'Free for personal use. Commercial use requires prior written permission from LaFleurStudio'
SOURCE = 'An Art Nouveau display face, heavy at the bottom and bold on the left, inspired by a painted sign in Prague. The four weights are named after the strength of absinthe, from 45 to 74 degrees.'
ASC, DESC = 980, -290
FIN = 4.096                                          # la grille du fichier, quatre fois plus fine que le dessin : les longues courbes restent lisses en grand
KERN_LAB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'outils', 'kern-lab')   # il pose le crénage final ; espace.py lui donne le ton (combien de paires, jusqu'où)
BLANC_MINI = 24.0                                    # le plus petit blanc permis entre deux encres, après Kern Lab
NOTDEF = [[(40, 0), (40, 700), (340, 700), (340, 0)], [(120, 110), (305, 110), (305, 665), (120, 665)]]


def net(c, dx, k=FIN):
    """un contour en unités entières, sans doublon ni point inutile sur une droite"""
    r = lambda p: (round((p[0]+dx)*k), round(p[1]*k)); s = []; a = None
    for v, p in c:
        if v == 'moveTo': a = d = r(p[0])
        elif v in ('lineTo', 'curveTo', 'qCurveTo'):
            q = tuple(map(r, p))
            if math.dist(q[-1], a) < 1.5*k: continue
            s.append((v, a, q)); a = q[-1]
    if a != d: s.append(('lineTo', a, (d,)))
    fini = False
    while not fini:
        fini = True
        for i in range(len(s)):
            (v, a, p), (w, b, q) = s[i-1], s[i]
            if v == w == 'lineTo':
                l = math.dist(a, q[0]); h = abs((q[0][0]-a[0])*(a[1]-b[1])-(a[0]-b[0])*(q[0][1]-a[1]))/l if l else 0
                if h < .5*k: s[i-1] = ('lineTo', a, q); del s[i]; fini = False; break
    return s


def trace(g, dx, k=FIN):
    pen = TTGlyphPen(None); cu = Cu2QuPen(pen, .4 if k > 1 else .6, reverse_direction=False)
    for c in segments(g):
        s = net(c, dx, k)
        if len(s) < 2: continue
        cu.moveTo(s[0][1])
        for v, _, p in s: getattr(cu, v)(*p)
        cu.closePath()
    return pen.glyph()


def oriente(g):
    """les pleins dans le sens des aiguilles, les vides dans l'autre"""
    g.simplify(fix_winding=True, keep_starting_points=False, clockwise=True); return g


class Fonte:
    def __init__(self, style): self.style = style; self.poids, P = GRAISSES[style]; self.J = jeu.Jeu(P); self.E = espace.Espace(self.J); self.fea = regles.code_fea(self.J, self.E)

    def fonte(self):
        J, E = self.J, self.E; nd = TTGlyphPen(None)
        for c in NOTDEF:
            nd.moveTo(c[0]); [nd.lineTo(q) for q in c[1:]]; nd.closePath()
        gl = {'.notdef': nd.glyph(), 'space': TTGlyphPen(None).glyph(), 'uni00A0': TTGlyphPen(None).glyph()}; ch = {'.notdef': 380, 'space': espace.MOT, 'uni00A0': espace.MOT}
        fins = {}
        for n, g in J.forme.items():
            o, ch[n] = E.pose[n]
            if n in J.compo or n.endswith('.tf'): continue
            gl[n] = trace(oriente(g), o, 1); fins[n] = (g, o)
        for n in J.forme:
            if n in gl: continue
            pen = TTGlyphPen(gl); o = E.pose[n][0]
            if n.endswith('.tf'): pen.addComponent(n[:-3], (1, 0, 0, 1, o-E.pose[n[:-3]][0], 0))
            else: l, a, x, y = J.compo[n]; pen.addComponent(l, (1, 0, 0, 1, o-E.pose[l][0], 0)); pen.addComponent(a, (1, 0, 0, 1, o+x, y))
            gl[n] = pen.glyph()
        fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(list(gl)); fb.setupCharacterMap(J.cmap, uvs=[(c, v, None) for c in jeu.EMOJI for v in (0xFE0E, 0xFE0F)]); fb.setupGlyf(gl); glyf = fb.font['glyf']
        for n in gl: glyf[n].recalcBounds(glyf)
        plein = [n for n in gl if glyf[n].numberOfContours]; haut, bas = max(glyf[n].yMax for n in plein), min(glyf[n].yMin for n in plein); style, gras = self.style, self.style == 'Bold'; ps = f'{FAMILLE}-{style}'; lie = style in ('Regular', 'Bold')
        fb.setupHorizontalMetrics({n: (ch[n], glyf[n].xMin if n in plein else 0) for n in gl}); fb.setupHorizontalHeader(ascent=ASC, descent=DESC)
        noms = {'copyright': '© 2027 LaFleurStudio. All rights reserved.', 'familyName': FAMILLE if lie else f'{FAMILLE} {style}', 'styleName': style if lie else 'Regular', 'uniqueFontIdentifier': f'{VERSION};LFST;{ps}', 'fullName': f'{FAMILLE} {style}', 'version': 'Version '+VERSION, 'psName': ps,
                'manufacturer': 'LaFleurStudio', 'designer': 'Jonathan Kern', 'description': SOURCE, 'vendorURL': 'https://jonlekern.github.io/Fonts/', 'licenseDescription': LICENCE, 'licenseInfoURL': 'https://github.com/Jonlekern/Fonts/blob/main/pontissalia/LICENCE.txt'}
        if not lie: noms |= {'typographicFamily': FAMILLE, 'typographicSubfamily': style}
        fb.setupNameTable(noms, mac=False)
        fb.setupOS2(sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0, usWinAscent=max(haut, ASC), usWinDescent=max(-bas, -DESC), sxHeight=700, sCapHeight=700, usWeightClass=self.poids, achVendID='LFST', fsType=0, fsSelection=(1 << 7) | (1 << 5 if gras else 1 << 6), version=4, ulCodePageRange1=1, sFamilyClass=0)
        if gras: fb.font['head'].macStyle = 1
        fb.setupPost(italicAngle=0, underlinePosition=-160, underlineThickness=60); f = fb.font; f['head'].fontRevision = float(VERSION); addOpenTypeFeaturesFromString(f, self.fea); scale_upem(f, round(1000*FIN))
        for n, (g, o) in fins.items(): f['glyf'][n] = trace(g, o); f['glyf'][n].recalcBounds(f['glyf'])
        for n in f.getGlyphOrder():
            if f['glyf'][n].isComposite(): f['glyf'][n].recalcBounds(f['glyf'])
            f['hmtx'][n] = (f['hmtx'][n][0], f['glyf'][n].xMin if f['glyf'][n].numberOfContours else 0)
        f['OS/2'].usWinAscent = max(f['OS/2'].usWinAscent, max(f['glyf'][n].yMax for n in f.getGlyphOrder() if f['glyf'][n].numberOfContours)); f['OS/2'].usWinDescent = max(f['OS/2'].usWinDescent, -min(f['glyf'][n].yMin for n in f.getGlyphOrder() if f['glyf'][n].numberOfContours))
        f['OS/2'].recalcUnicodeRanges(f); f['OS/2'].recalcCodePageRanges(f); f['OS/2'].recalcAvgCharWidth(f)
        p = newTable('prep'); p.program = ttProgram.Program(); p.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); f['prep'] = p; g = newTable('gasp'); g.version = 1; g.gaspRange = {0xFFFF: 15}; f['gasp'] = g
        return ps, f

    def crene(self, p):
        """Kern Lab pose le crénage, puis deux retouches : les chiffres de tableau restent en colonnes, et deux encres gardent toujours BLANC_MINI entre elles"""
        subprocess.run([sys.executable, '-B', os.path.join(KERN_LAB, 'kern_lab.py'), '--comme-avant', p], check=True, stdout=subprocess.DEVNULL)
        if KERN_LAB not in sys.path: sys.path.append(KERN_LAB)
        from kern_lab import ancien_crenage
        f = TTFont(p); J, E = self.J, self.E; noms = [n for n in J.forme if J.sorte.get(n) != 'acc']; i = [f.getGlyphID(n) for n in noms]; C = ancien_crenage(f)[np.ix_(i, i)]; V = {}
        tf = np.array([n.endswith('.tf') for n in noms])
        for a, b in np.argwhere(tf[:, None] & tf[None] & (C != 0)): V[noms[a], noms[b]] = -int(C[a, b])
        D = {n: translate(plat(J.forme[n]), E.pose[n][0]) for n in noms}
        for a, b in np.argwhere((C < 0) & ~(tf[:, None] & tf[None]) & (E.pres(noms)+C/FIN < BLANC_MINI+10)):
            A, B, w, k = D[noms[a]], D[noms[b]], E.pose[noms[a]][1], int(C[a, b]); d = lambda v: A.distance(translate(B, w+v/FIN))
            if d(k) >= BLANC_MINI: continue
            bas, haut = k, 0
            while haut-bas > 1:
                m = (bas+haut)//2; bas, haut = (bas, m) if d(m) >= BLANC_MINI else (m, haut)
            V[noms[a], noms[b]] = haut-k
        if not V: return
        G = f['GPOS'].table; l = otTables.Lookup(); l.LookupType, l.LookupFlag = 2, 0; l.SubTable = buildPairPosGlyphs({q: (buildValue({'XAdvance': v}), None) for q, v in V.items()}, f.getReverseGlyphMap()); l.SubTableCount = len(l.SubTable); G.LookupList.Lookup.append(l); G.LookupList.LookupCount = len(G.LookupList.Lookup)
        for x in {id(r.Feature): r.Feature for r in G.FeatureList.FeatureRecord if r.FeatureTag == 'kern'}.values(): x.LookupListIndex.append(G.LookupList.LookupCount-1); x.LookupCount = len(x.LookupListIndex)
        f.save(p); print(f'{self.style} : {sum(1 for q in V if q[0].endswith(".tf") and q[1].endswith(".tf"))} paires de chiffres remises en colonnes, {len(V)} retouches, la plus grande de {max(map(abs, V.values()))/FIN:.0f}')

    def ecrit(self, sortie):
        for d in ('ttf', 'woff2'): os.makedirs(os.path.join(sortie, d), exist_ok=True)
        ps, f = self.fonte(); p = os.path.join(sortie, 'ttf', ps+'.ttf'); f.save(p); self.crene(p); w = TTFont(p); w.flavor = 'woff2'; q = os.path.join(sortie, 'woff2', ps+'.woff2'); w.save(q); return [p, q]
