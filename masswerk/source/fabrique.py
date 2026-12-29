"""La fabrique : des courbes aux fichiers de fonte.
Deux familles de six graisses. Dans une même graisse, les mêmes chasses et le même crénage : la pierre seule (Masswerk), et la pierre avec ses vitraux (Masswerk Vitrail, COLR/CPAL : la pierre prend la couleur du texte, le verre est dans la palette)."""
import os, math
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib.scaleUpem import scale_upem
import jeu, espace, regles
from formes import segments
from graisses import GRAISSE, CLASSE, e_

NOM, VERSION = 'Masswerk', '1.000'
SORTES = {'pierre': '', 'vitrail': ' Vitrail'}
VERRE_CLAIR, VERRE_SOMBRE, TEXTE = '#d9a62e', '#b97f14', 0xFFFF      # le verre sur un fond clair, sur un fond sombre ; TEXTE : la couche prend la couleur du texte
LICENCE = 'Free for personal use. Commercial use requires prior written permission from LaFleurStudio'
SOURCE = 'Gothic stone tracery, drawn with ruler and compass from the great cathedral in Prague: moulded piers, pointed arches, trefoils with three-bud tips, crockets, finials and a turning rose. Masswerk is the Swiss spelling of the German word for tracery.'
SAINTS = ' The six weights are named after the six patron saints kneeling in the mosaic above the Golden Gate, from the oldest to the most recent: Veit, Sigismund, Ludmila, Wenzel, Adalbert, Prokop.'
DE_PLUS = {'pierre': ' One colour: the stone alone.', 'vitrail': ' Colour font: the stone takes the text colour, the golden stained glass is in the palette.'}
UPM, ASC, DESC = 2000, 1800, -460                              # l'unité du dessin
GRILLE = 4096                                                  # la grille de la fonte, deux fois plus fine : les balles des bourgeons restent rondes
NOTDEF = [[(80, 0), (80, 1400), (620, 1400), (620, 0)], [(150, 70), (550, 70), (550, 1330), (150, 1330)]]


def net(c, dx, k=1):
    """un contour à l'échelle k, sommets en unités entières (les poignées gardent leur précision), sans doublon ni point inutile sur une droite"""
    r = lambda p: (round((p[0]+dx)*k), round(p[1]*k)); s = []; a = d = None
    for v, p in c:
        if v == 'moveTo': a = d = r(p[0])
        elif v in ('lineTo', 'curveTo', 'qCurveTo'):
            q = (*[((x+dx)*k, y*k) for x, y in p[:-1]], r(p[-1]))
            if math.dist(q[-1], a) < 1.5: continue
            if v != 'lineTo' and math.dist(q[-1], a) < 6 and max(abs((x-a[0])*(q[-1][1]-a[1])-(y-a[1])*(q[-1][0]-a[0])) for x, y in q)/math.dist(q[-1], a) < .8: v, q = 'lineTo', q[-1:]          # une mini-courbe plate est une droite
            s.append((v, a, q)); a = q[-1]
    if a != d: s.append(('lineTo', a, (d,)))
    i = 0
    while i < len(s) and len(s) > 3:                        # une marche de moins de 6 unités se fond dans ses voisins
        (u, z, o), (v, a, p), (w, b, q) = s[i-1], s[i], s[(i+1) % len(s)]
        if v != 'lineTo' or math.dist(a, b) >= 6*k: i += 1; continue
        if u == w == 'lineTo':
            d1, d2 = (a[0]-z[0], a[1]-z[1]), (q[0][0]-b[0], q[0][1]-b[1]); c_ = d1[0]*d2[1]-d1[1]*d2[0]; m = None
            if abs(c_) > .15*math.hypot(*d1)*math.hypot(*d2): e = ((b[0]-z[0])*d2[1]-(b[1]-z[1])*d2[0])/c_; m = (round(z[0]+e*d1[0]), round(z[1]+e*d1[1]))
            if m is None or math.dist(m, a) > 9*k: m = (round((a[0]+b[0])/2), round((a[1]+b[1])/2))
        else: m = a if u != 'lineTo' else b
        j = (i+1) % len(s); s[i-1] = (u, z, (*o[:-1], m)); s[j] = (w, m, q); del s[i]; i = max(0, i-1)
    fini = False
    while not fini:
        fini = True
        for i in range(len(s)):
            (v, a, p), (w, b, q) = s[i-1], s[i]
            if v == w == 'lineTo':
                l = math.dist(a, q[0]); h = abs((q[0][0]-a[0])*(a[1]-b[1])-(a[0]-b[0])*(q[0][1]-a[1]))/l if l else 0
                if h < .8: s[i-1] = ('lineTo', a, q); del s[i]; fini = False; break
    return s


def trace(g, dx, k=1):
    pen = TTGlyphPen(None)
    if g is None: return pen.glyph()
    g.simplify(fix_winding=True, keep_starting_points=False, clockwise=True); cu = Cu2QuPen(pen, .35, reverse_direction=False)      # les pleins dans le sens des aiguilles, les vides dans l'autre
    for c in segments(g):
        s = net(c, dx, k)
        if len(s) < 2: continue
        cu.moveTo(s[0][1])
        for v, _, p in s: getattr(cu, v)(*p)
        cu.closePath()
    return pen.glyph()
def rgb(h): return tuple(int(h[i:i+2], 16)/255 for i in (1, 3, 5))+(1.,)


class Fonte:
    def __init__(self): self.J = jeu.Jeu(); self.E = espace.Espace(self.J); self.fea = regles.code_fea(self.J, self.E)

    def pierre(self, suf='', seuls=None, gl=None):
        """les glyphes de pierre ; suf : ce qu'on ajoute au nom ; seuls : ceux qu'on veut ; gl : les glyphes déjà faits"""
        J, E = self.J, self.E; fait = dict(gl or {}); r = {}; dx = lambda n: E.pose[n][0]
        for n in J.forme:
            if seuls is not None and n not in seuls or n in J.compo or n.endswith('.tf'): continue
            if gl: pen = TTGlyphPen(dict.fromkeys(fait)); pen.addComponent(n, (1, 0, 0, 1, 0, 0)); r[n+suf] = pen.glyph()          # la couche de pierre reprend la lettre telle quelle
            else: r[n+suf] = trace(J.pierre[n], dx(n))
        fait |= r
        for n in J.forme:
            if seuls is not None and n not in seuls or n+suf in r: continue
            pen = TTGlyphPen(dict.fromkeys(fait))
            if n.endswith('.tf'): b = n[:-3]; pen.addComponent(b, (1, 0, 0, 1, dx(n)-dx(b), 0))
            else: b, a, x, y = J.compo[n]; pen.addComponent(b, (1, 0, 0, 1, dx(n)-dx(b), 0)); pen.addComponent(a, (1, 0, 0, 1, dx(n)+x, y))
            r[n+suf] = pen.glyph()
        return r
    def verre(self):
        J, E = self.J, self.E; r = {n+'.verre': trace(g, E.pose[n][0]) for n, g in J.verre.items() if J.corps[n] == n and not n.endswith('.tf')}; fait = dict(r)
        for n in J.verre:
            if n+'.verre' in r: continue
            b = n[:-3] if n.endswith('.tf') else J.corps[n]; pen = TTGlyphPen(dict.fromkeys(fait)); pen.addComponent(b+'.verre', (1, 0, 0, 1, E.pose[n][0]-E.pose[b][0], 0)); r[n+'.verre'] = pen.glyph()
        return r

    def affine(self, f):
        """la fonte passe sur la grille fine, et chaque contour est retracé dessus depuis le dessin exact"""
        J, E = self.J, self.E; k = GRILLE/UPM; scale_upem(f, GRILLE); glyf, hmtx = f['glyf'], f['hmtx']
        for n in f.getGlyphOrder():
            if glyf[n].numberOfContours < 1: continue
            b, v = (n[:-6], J.verre) if n.endswith('.verre') else (n, J.pierre)
            if b in v: glyf[n] = trace(v[b], E.pose[b][0], k)
        for n in f.getGlyphOrder():
            glyf[n].recalcBounds(glyf); hmtx[n] = (hmtx[n][0], glyf[n].xMin if glyf[n].numberOfContours else 0)
        h = max(glyf[n].yMax for n in glyf.keys() if glyf[n].numberOfContours); b = min(glyf[n].yMin for n in glyf.keys() if glyf[n].numberOfContours); f['OS/2'].usWinAscent = max(h, f['hhea'].ascent); f['OS/2'].usWinDescent = max(-b, -f['hhea'].descent)

    def fonte(self, sorte):
        J, E = self.J, self.E; nd = TTGlyphPen(None); vide = TTGlyphPen(None).glyph
        for c in NOTDEF:
            nd.moveTo(c[0]); [nd.lineTo(q) for q in c[1:]]; nd.closePath()
        gl = {'.notdef': nd.glyph(), 'space': vide(), 'uni00A0': vide()}; ch = {'.notdef': 700, 'space': espace.MOT, 'uni00A0': espace.MOT} | {n: E.pose[n][1] for n in J.forme}; couches = {}; gl |= self.pierre()
        if sorte == 'vitrail':
            v = self.verre(); p = self.pierre('.pierre', J.verre, gl); gl |= v | p; ch |= {n: ch[n[:n.rindex('.')]] for n in [*v, *p]}; couches = {n: [(n+'.verre', 0), (n+'.pierre', TEXTE)] for n in J.verre}
        fb = FontBuilder(UPM, isTTF=True); fb.setupGlyphOrder(list(gl)); fb.setupCharacterMap(J.cmap); fb.setupGlyf(gl); glyf = fb.font['glyf']
        for n in gl: glyf[n].recalcBounds(glyf)
        plein = {n for n in gl if glyf[n].numberOfContours}; haut, bas = max(glyf[n].yMax for n in plein), min(glyf[n].yMin for n in plein); famille = NOM+SORTES[sorte]; ps = f'{famille.replace(" ", "")}-{GRAISSE}'
        fb.setupHorizontalMetrics({n: (ch[n], glyf[n].xMin if n in plein else 0) for n in gl}); fb.setupHorizontalHeader(ascent=ASC, descent=DESC)
        fb.setupNameTable({'copyright': '© 2026 LaFleurStudio. All rights reserved.', 'familyName': famille if CLASSE == 400 else f'{famille} {GRAISSE}', 'styleName': 'Regular', 'typographicFamily': famille, 'typographicSubfamily': GRAISSE, 'uniqueFontIdentifier': f'{VERSION};LFST;{ps}', 'fullName': f'{famille} {GRAISSE}', 'version': 'Version '+VERSION, 'psName': ps, 'manufacturer': 'LaFleurStudio', 'designer': 'Jonathan Kern', 'description': SOURCE+DE_PLUS[sorte]+SAINTS,
                           'vendorURL': 'https://jonlekern.github.io/Fonts/', 'licenseDescription': LICENCE, 'licenseInfoURL': f'https://github.com/Jonlekern/Fonts/blob/main/{NOM.lower()}/LICENCE.txt'}, mac=False)
        fb.setupOS2(sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0, usWinAscent=max(haut, ASC), usWinDescent=max(-bas, -DESC), sxHeight=900, sCapHeight=1400, usWeightClass=CLASSE, achVendID='LFST', fsType=0, fsSelection=(1 << 7) | (1 << 6), version=4, ulCodePageRange1=1, sFamilyClass=0)
        fb.setupPost(italicAngle=0, underlinePosition=-300, underlineThickness=round(e_(80)))
        if couches: fb.setupCOLR(couches); fb.setupCPAL([[rgb(VERRE_CLAIR)], [rgb(VERRE_SOMBRE)]], paletteTypes=[1, 2], paletteLabels=['Fond clair', 'Fond sombre'], paletteEntryLabels=['Verre'])
        f = fb.font; f['head'].fontRevision = float(VERSION); addOpenTypeFeaturesFromString(f, self.fea)
        self.affine(f)
        f['OS/2'].recalcUnicodeRanges(f); f['OS/2'].recalcCodePageRanges(f); f['OS/2'].recalcAvgCharWidth(f)
        p = newTable('prep'); p.program = ttProgram.Program(); p.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); f['prep'] = p; g = newTable('gasp'); g.version = 1; g.gaspRange = {0xFFFF: 15}; f['gasp'] = g; return ps, f

    def ecrit(self, sortie):
        for d in ('ttf', 'woff2'): os.makedirs(os.path.join(sortie, d), exist_ok=True)
        r = []
        for s in SORTES: ps, f = self.fonte(s); p = os.path.join(sortie, 'ttf', ps+'.ttf'); f.save(p); w = TTFont(p); w.flavor = 'woff2'; q = os.path.join(sortie, 'woff2', ps+'.woff2'); w.save(q); r += [p, q]
        return r
