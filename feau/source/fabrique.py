"""La fabrique : des courbes aux fichiers de fonte, une graisse à la fois.
Quatre familles, les mêmes chasses : la fonte en couleur (COLR/CPAL : le fer prend la couleur du texte, l'or est dans la palette), la même en une seule couleur (Uni), et les deux plaques seules à empiler (Fer, Or)."""
import os, math
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
import jeu, espace, regles
from formes import segments
from atelier import GRAISSES

NOM, VERSION = 'FeAu', '1.000'
SORTES = {'couleur': '', 'uni': ' Uni', 'fer': ' Fer', 'or': ' Or'}
OR_CLAIR, OR_SOMBRE, TEXTE = '#b98a24', '#d8ab3f', 0xFFFF      # l'or sur un fond clair, sur un fond sombre ; TEXTE : la couche prend la couleur du texte
LICENCE = 'Free for personal use. Commercial use requires prior written permission from LaFleurStudio'
SOURCE = 'Wrought iron and gilding, drawn from a great baroque gate in Prague: long thin bars, scrolls with a solid core, lyres, oval rings, gold collars, shoots and a shell. Named after the two metals: Fe, iron, and Au, gold.'
DE_PLUS = {'couleur': ' Colour font: the iron takes the text colour, the gold is in the palette.', 'uni': ' Uni is the one-colour cut: the iron steps back around the gold.', 'fer': ' Fer is the iron plate alone, to stack under Or.', 'or': ' Or is the gold plate alone, to stack over Fer: a letter without gold leaves its place empty.'}
UPM, ASC, DESC = 2000, 1780, -420
NOTDEF = [[(80, 0), (80, 1400), (620, 1400), (620, 0)], [(150, 70), (550, 70), (550, 1330), (150, 1330)]]


def net(c, dx):
    """un contour en unités entières, sans doublon ni point inutile sur une droite"""
    r = lambda p: (round(p[0]+dx), round(p[1])); s = []; a = d = None
    for v, p in c:
        if v == 'moveTo': a = d = r(p[0])
        elif v in ('lineTo', 'curveTo', 'qCurveTo'):
            q = tuple(map(r, p))
            if math.dist(q[-1], a) < 1.5: continue
            if v != 'lineTo' and math.dist(q[-1], a) < 6 and max(abs((x-a[0])*(q[-1][1]-a[1])-(y-a[1])*(q[-1][0]-a[0])) for x, y in q)/math.dist(q[-1], a) < .8: v, q = 'lineTo', q[-1:]          # une mini-courbe plate est une droite
            s.append((v, a, q)); a = q[-1]
    if a != d: s.append(('lineTo', a, (d,)))
    fini = False
    while not fini:
        fini = True
        for i in range(len(s)):
            (v, a, p), (w, b, q) = s[i-1], s[i]
            if v == w == 'lineTo':
                l = math.dist(a, q[0]); h = abs((q[0][0]-a[0])*(a[1]-b[1])-(a[0]-b[0])*(q[0][1]-a[1]))/l if l else 0
                if h < .8: s[i-1] = ('lineTo', a, q); del s[i]; fini = False; break
    return s


def trace(g, dx):
    pen = TTGlyphPen(None)
    if g is None: return pen.glyph()
    g.simplify(fix_winding=True, keep_starting_points=False, clockwise=True); cu = Cu2QuPen(pen, .25, reverse_direction=False)      # les pleins dans le sens des aiguilles, les vides dans l'autre
    for c in segments(g):
        s = net(c, dx)
        if len(s) < 2: continue
        cu.moveTo(s[0][1])
        for v, _, p in s: getattr(cu, v)(*p)
        cu.closePath()
    return pen.glyph()
def rgb(h): return tuple(int(h[i:i+2], 16)/255 for i in (1, 3, 5))+(1.,)


class Fonte:
    def __init__(self, style): self.style = style; self.poids, T = GRAISSES[style]; self.J = jeu.Jeu(T); self.E = espace.Espace(self.J); self.fea = regles.code_fea(self.J, self.E)

    def plaque(self, D, suf='', seuls=None):
        """les glyphes d'une plaque D (uni, fer ou or) ; suf : ce qu'on ajoute au nom ; seuls : ceux qu'on veut"""
        J, E = self.J, self.E; gl = {}; veut = [n for n in J.forme if seuls is None or n in seuls]; dx = lambda n: E.pose[n][0]
        for n in veut:
            if n in J.compo or n.endswith('.tf'): continue
            gl[n+suf] = trace(D.get(n), dx(n))
        for n in veut:
            if n+suf in gl: continue
            pen = TTGlyphPen(dict.fromkeys(list(gl)+[J.compo[n][1]] if n in J.compo else gl))
            if n.endswith('.tf'): b, a = n[:-3], None
            else: b, a, x, y = J.compo[n]
            if b in D: pen.addComponent(b+suf, (1, 0, 0, 1, dx(n)-dx(b), 0))
            if a and D is not J.or_: pen.addComponent(a, (1, 0, 0, 1, dx(n)+x, y))
            gl[n+suf] = pen.glyph()
        return gl

    def fonte(self, sorte):
        J, E = self.J, self.E; nd = TTGlyphPen(None); vide = TTGlyphPen(None).glyph
        for c in NOTDEF:
            nd.moveTo(c[0]); [nd.lineTo(q) for q in c[1:]]; nd.closePath()
        gl = {'.notdef': nd.glyph(), 'space': vide(), 'uni00A0': vide()}; ch = {'.notdef': 700, 'space': espace.MOT, 'uni00A0': espace.MOT} | {n: E.pose[n][1] for n in J.forme}; couches = {}
        gl |= self.plaque({'couleur': J.uni, 'uni': J.uni, 'fer': J.fer, 'or': J.or_}[sorte])
        if sorte == 'couleur':
            for suf, D in (('.fer', J.fer), ('.or', J.or_)): p = self.plaque(D, suf, J.or_); gl |= p; ch |= {n: ch[n[:-len(suf)]] for n in p}
            couches = {n: [(n+'.fer', TEXTE), (n+'.or', 0)] for n in J.or_}
        fb = FontBuilder(UPM, isTTF=True); fb.setupGlyphOrder(list(gl)); fb.setupCharacterMap(J.cmap); fb.setupGlyf(gl); glyf = fb.font['glyf']
        for n in gl: glyf[n].recalcBounds(glyf)
        plein = {n for n in gl if glyf[n].numberOfContours}; haut, bas = max(glyf[n].yMax for n in plein), min(glyf[n].yMin for n in plein); style, gras = self.style, self.style == 'Bold'; famille = NOM+SORTES[sorte]; ps = f'{famille.replace(" ", "")}-{style}'; lie = style in ('Regular', 'Bold')
        fb.setupHorizontalMetrics({n: (ch[n], glyf[n].xMin if n in plein else 0) for n in gl}); fb.setupHorizontalHeader(ascent=ASC, descent=DESC)
        noms = {'copyright': '© 2026 LaFleurStudio. All rights reserved.', 'familyName': famille if lie else f'{famille} {style}', 'styleName': style if lie else 'Regular', 'uniqueFontIdentifier': f'{VERSION};LFST;{ps}', 'fullName': f'{famille} {style}', 'version': 'Version '+VERSION, 'psName': ps,
                'manufacturer': 'LaFleurStudio', 'designer': 'Jonathan Kern', 'description': SOURCE+DE_PLUS[sorte], 'vendorURL': 'https://jonlekern.github.io/Fonts/', 'licenseDescription': LICENCE, 'licenseInfoURL': f'https://github.com/Jonlekern/Fonts/blob/main/{NOM.lower()}/LICENCE.txt'}
        if not lie: noms |= {'typographicFamily': famille, 'typographicSubfamily': style}
        fb.setupNameTable(noms, mac=False)
        fb.setupOS2(sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0, usWinAscent=max(haut, ASC), usWinDescent=max(-bas, -DESC), sxHeight=1400, sCapHeight=1400, usWeightClass=self.poids, achVendID='LFST', fsType=0, fsSelection=(1 << 7) | (1 << 5 if gras else 1 << 6), version=4, ulCodePageRange1=1, sFamilyClass=0)
        if gras: fb.font['head'].macStyle = 1
        fb.setupPost(italicAngle=0, underlinePosition=-300, underlineThickness=80)
        if couches: fb.setupCOLR(couches); fb.setupCPAL([[rgb(OR_CLAIR)], [rgb(OR_SOMBRE)]], paletteTypes=[1, 2], paletteLabels=['Fond clair', 'Fond sombre'], paletteEntryLabels=['Or'])
        f = fb.font; f['head'].fontRevision = float(VERSION); addOpenTypeFeaturesFromString(f, self.fea)
        f['OS/2'].recalcUnicodeRanges(f); f['OS/2'].recalcCodePageRanges(f); f['OS/2'].recalcAvgCharWidth(f)
        p = newTable('prep'); p.program = ttProgram.Program(); p.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); f['prep'] = p; g = newTable('gasp'); g.version = 1; g.gaspRange = {0xFFFF: 15}; f['gasp'] = g; return ps, f

    def ecrit(self, sortie):
        for d in ('ttf', 'woff2'): os.makedirs(os.path.join(sortie, d), exist_ok=True)
        r = []
        for s in SORTES: ps, f = self.fonte(s); p = os.path.join(sortie, 'ttf', ps+'.ttf'); f.save(p); w = TTFont(p); w.flavor = 'woff2'; q = os.path.join(sortie, 'woff2', ps+'.woff2'); w.save(q); r += [p, q]
        return r
