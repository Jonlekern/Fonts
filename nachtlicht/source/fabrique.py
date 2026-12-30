"""La fabrique : des rectangles et une ampoule aux fichiers de fonte.
Quatre éclairages : Lustre (trois places par lettre, deux lettres pareilles ne s'allument pas pareil), Plafonnier (la lumière vient d'en haut), Veilleuse (d'en bas), Eteinte (la lettre seule).
En une couleur : la boîte est à l'encre, la lettre et la lumière sont des trous. En couleur (COLR/CPAL) : la lumière, la nuit, le filet de laiton, la lettre et l'ampoule sont des couches."""
import json, os, math
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import set_precision
from shapely.affinity import affine_transform
import jeu
from formes import H
from lumiere import M, BORD, ANNEAU, COEUR, R0, lueur, morceaux
ICI = os.path.dirname(os.path.abspath(__file__))
NOM, VERSION = 'Nachtlicht', '1.000'
UPM, ESP = 2048, 16                       # H+2M+ESP = 1024 : à l'échelle 2, une ligne de boîtes fait exactement un cadratin
K = UPM/(H+2*M+ESP); ASC, DESC = round((H+M+ESP/2)*K), -round((M+ESP/2)*K); MOT, FINE = 250, 130
ECLAIRAGES = {'Lustre': 'melange', 'Plafonnier': 'haut', 'Veilleuse': 'bas', 'Eteinte': None}; SORTES = {'encre': '', 'couleur': ' Couleur'}
LICENCE = 'Free for personal use. Commercial use requires prior written permission from LaFleurStudio'
SOURCE = 'Every letter is a wall inside a box, with one bare bulb in it. The letter has only right angles: every diagonal is real light, traced from the bulb, and every black area is a real shadow. Nachtlicht is German for night light.'
DIT = {'Lustre': ' Lustre: each letter has its own bulb, and a letter that comes back is lit another way.', 'Plafonnier': ' Plafonnier: the light comes from above.', 'Veilleuse': ' Veilleuse: the light comes from below.', 'Eteinte': ' Eteinte: the light is off, for small sizes.'}
# les palettes : la lumière de près à loin (5), la nuit, le filet, la lettre, le coeur de l'ampoule
TONS = (90, 190, 320, 480)
PALETTES = {'Verre': ['#f0ecae', '#dbe38d', '#aecb66', '#7fa655', '#4a7650', '#101c2b', '#b9a465', '#7fd0cf', '#e5e8df'],
            'Laiton': ['#fff8dc', '#f3e6ac', '#d9c67a', '#a99a5a', '#6f6a45', '#201f1c', '#8f8052', '#d8c48a', '#ffffff'],
            'Givre': ['#ffffff', '#dfeaf0', '#b3c8d6', '#7f9bb0', '#51697f', '#1b2233', '#8fa3b5', '#eef3f5', '#ffffff'],
            'Cerise': ['#ffeef0', '#f7c6d0', '#e08ea6', '#b05a7c', '#743c5c', '#1f1524', '#a98a9b', '#f2a9b8', '#ffffff'],
            'Craie': ['#fffdf4', '#e9e4d8', '#c4c0b6', '#95928b', '#65635f', '#2b3036', '#454b53', '#ebe6dc', '#ffffff']}
COUCHES = ['Lumière 1', 'Lumière 2', 'Lumière 3', 'Lumière 4', 'Lumière 5', 'Nuit', 'Filet', 'Lettre', 'Coeur']
REVIENT = jeu.SIMPLES+'ÀÂÄÇÈÉÊÖÜŠČŽ'       # les lettres qui changent d'éclairage quand elles reviennent dans le mot
CHIFFRES = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']
def rgb(h): return tuple(int(h[i:i+2], 16)/255 for i in (1, 3, 5))+(1.,)
def rond(x, y, r, n=8): return ('rond', x, y, r)


class Stylo:
    """écrit des polygones et des ronds dans un glyphe TrueType"""
    def __init__(self, dx): self.p = TTGlyphPen(None); self.dx = dx; self.vide = True
    def ligne(self, c, plein):
        s = [(round(x), round(y)) for x, y in c]; i = 0
        while i < len(s) and len(s) > 3:                    # pas de point au milieu d'une droite
            a, b, d = s[i-1], s[i], s[(i+1) % len(s)]; l = math.dist(a, d)
            if (l and abs((d[0]-a[0])*(b[1]-a[1])-(d[1]-a[1])*(b[0]-a[0]))/l < .02) or a == d: s.pop(i); i = max(0, i-2)
            else: i += 1
        if len(s) < 3 or abs(Polygon(s).area) < 240: return
        if (sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(s, s[1:]+s[:1])) < 0) != plein: s.reverse()
        self.p.moveTo(s[0]); [self.p.lineTo(q) for q in s[1:]]; self.p.closePath(); self.vide = False
    def forme(self, g):
        """le dessin passe sur la grille de la fonte sans jamais se croiser"""
        for q in morceaux(set_precision(affine_transform(g, (K, 0, 0, K, self.dx*K, 0)), 1)):
            self.ligne(q.exterior.coords[:-1], True)
            for i in q.interiors: self.ligne(i.coords[:-1], False)
    def rond(self, a, r, plein=True):
        x, y, r = (a[0]+self.dx)*K, a[1]*K, r*K; n = 8; R = r/math.cos(math.pi/n); s = -1 if plein else 1
        on = [(round(x+r*math.cos(s*2*math.pi*i/n)), round(y+r*math.sin(s*2*math.pi*i/n))) for i in range(n)]; off = [(round(x+R*math.cos(s*2*math.pi*(i+.5)/n)), round(y+R*math.sin(s*2*math.pi*(i+.5)/n))) for i in range(n)]
        self.p.moveTo(on[0]); [self.p.qCurveTo(off[i], on[(i+1) % n]) for i in range(n)]; self.p.closePath(); self.vide = False
    def glyphe(self): return self.p.glyph()


class Fonte:
    def __init__(self, ecl):
        self.ecl, self.J = ecl, jeu.Jeu(); J = self.J; P = json.load(open(os.path.join(ICI, 'places.json'))); c = ECLAIRAGES[ecl]; basses = set(J.petite.values()); self.a, self.src = {}, {}
        for n in J.lar:
            if n == 'uni25A0' or c is None: self.a[n] = None; self.src[n] = n
            elif c != 'melange': self.a[n] = P[n][c]; self.src[n] = n
            else:
                T = [n, n+'.b', n+'.c'] if n in CHIFFRES or J.car[n] in REVIENT else [n, n+'.b'] if n in basses else [n]
                for m, p in zip(T, P[n]['melange']): self.a[m] = p; self.src[m] = n
        if 'I.b' not in self.a: self.a['I.b'], self.src['I.b'] = self.a['I'], 'I'                 # le i, à part du I : en turc il garde son point
        self.cmap = dict(J.cmap) | {m: n+'.b' if n+'.b' in self.a else n for m, n in J.petite.items()} | {32: 'space', 160: 'uni00A0', 0x202F: 'uni202F', 0x131: 'I'}
        self.dx = {n: -J.boite[n].bounds[0]+ESP/2 for n in J.lar}; self.av = {n: round((J.boite[n].bounds[2]-J.boite[n].bounds[0]+ESP)*K) for n in J.lar}; self.lumiere, self.vive = {}, {}

    def lueurs(self):
        for n, a in self.a.items():
            s = self.src[n]
            if a: self.lumiere[n] = lueur(self.J.forme[s], self.J.boite[s], a); self.vive[n] = lueur(self.J.forme[s], self.J.boite[s], a, .46, 7)      # en couleur, des rayons plus larges
    def disque(self, n): a = self.a[n]; f = self.J.forme[self.src[n]]; return Point(a).buffer(56 if f.is_empty else min(56, Point(a).distance(f)-9))

    def encre(self):
        G = {}
        for n, a in self.a.items():
            s = self.src[n]; f, B = self.J.forme[s], self.J.boite[s]; t = Stylo(self.dx[s])
            if a is None: t.forme(B.difference(f))
            else: t.forme(B.difference(unary_union([f, self.lumiere[n], self.disque(n)]))); t.rond(a, ANNEAU); t.rond(a, COEUR, False)
            G[n] = t.glyphe()
        return G, {}
    def couleur(self):
        """la lumière est un fond de disques, la nuit est découpée par-dessus : un seul contour compliqué par lettre"""
        G, C = {}, {}; vu = {}
        def pose(cle, nom, dessin):
            if cle not in vu: vu[cle] = nom; G[nom] = dessin()
            return vu[cle]
        def fait(d, fn):
            t = Stylo(d); fn(t); return t.glyphe()
        for n, a in self.a.items():
            s = self.src[n]; f, B = self.J.forme[s], self.J.boite[s]; d = self.dx[s]; I = B.buffer(-12, join_style=2); L = []; b = (tuple(B.bounds), d); cle = lambda *x: (*x, round(B.bounds[2]-B.bounds[0], 1))
            if a:
                L.append((pose(cle('fond'), n+'.fond', lambda: fait(d, lambda t: t.forme(I))), 4))
                for k in (3, 2, 1, 0): z = Point(a).buffer(TONS[k], 12).intersection(I); L.append((n+f'.l{k+1}', k)); G[n+f'.l{k+1}'] = fait(d, lambda t: t.forme(z))
                nuit = I.difference(unary_union([self.vive[n], self.disque(n)])); G[n+'.nuit'] = fait(d, lambda t: t.forme(nuit)); L.append((n+'.nuit', 5))
            else: L.append((pose(cle('noir'), n+'.noir', lambda: fait(d, lambda t: t.forme(I))), 5))
            L.append((pose(cle('filet'), n+'.filet', lambda: fait(d, lambda t: t.forme(B.difference(I)))), 6))
            if not f.is_empty: L.append((pose(('lettre', s), s+'.lettre', lambda: fait(d, lambda t: t.forme(f))), 7))
            if a: G[n+'.anneau'] = fait(d, lambda t: (t.rond(a, ANNEAU), t.rond(a, COEUR, False))); G[n+'.coeur'] = fait(d, lambda t: t.rond(a, COEUR)); L += [(n+'.anneau', 5), (n+'.coeur', 8)]
            G[n] = fait(d, lambda t: t.forme(B.difference(f))); C[n] = L                          # sans la couleur : la boîte éteinte
        return G, C

    def code_fea(self):
        L = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;', 'languagesystem latn TRK;', 'languagesystem latn AZE;']; I = self.J.cmap[0x130]; I = I+'.b' if I+'.b' in self.a else I
        L += ['feature locl {', '  script latn;', f'  language TRK; sub I.b by {I};', f'  language AZE; sub I.b by {I};', '} locl;']
        V = [n for n in self.a if n+'.c' in self.a]
        if V:
            tous = [n for n in self.a]; L += [z for s in ('', '.b', '.c') for z in (f'lookup VERS{s.upper().replace(".", "_") or "_A"} {{', *[f'  sub {n+x} by {n+s};' for n in V for x in ('', '.b', '.c') if x != s], f'}} VERS{s.upper().replace(".", "_") or "_A"};')]+['feature calt {']          # un tour à trois : la lumière qui suit celle de la même lettre, juste avant
            for n in V:
                T = [n, n+'.b', n+'.c']; L.append(f'  @T_{n} = [{" ".join(T)}];'); L.append(f'  @N_{n} = [{" ".join(x for x in tous if x not in T)} space uni00A0 uni202F];')
                L += [f"  lookup REVIENT_{n} {{"]+[f"    sub {v} {('@N_'+n+' ')*d}@T_{n}' lookup {w};" for v, w in zip(T, ('VERS_B', 'VERS_C', 'VERS_A')) for d in range(7)]+[f'  }} REVIENT_{n};']
            L.append('} calt;')
        c = self.J.cmap; e = -round(FINE*K); L += ['feature kern {', f'  pos [space uni00A0] [{" ".join(c[ord(x)] for x in ";:!?»›%‰€")}] {e};', f'  pos [{c[0xAB]} {c[0x2039]}] [space uni00A0] {e};', '} kern;']       # l'espace fine de la typographie française
        return '\n'.join(L)

    def fonte(self, sorte):
        G, C = getattr(self, sorte)(); nd = Stylo(0); nd.forme(box(ESP/2, -M, 400, H+M).difference(box(ESP/2+BORD, -M+BORD, 400-BORD, H+M-BORD))); vide = TTGlyphPen(None).glyph
        gl = {'.notdef': nd.glyphe(), 'space': vide(), 'uni00A0': vide(), 'uni202F': vide()} | {n: G[n] for n in self.a} | {n: g for n, g in G.items() if n not in self.a}; ch = {'.notdef': round(408*K), 'space': round(MOT*K), 'uni00A0': round(MOT*K), 'uni202F': round(MOT*K)-round(FINE*K)} | {n: self.av[self.src[n]] for n in self.a}
        for n, l in C.items():
            for x, _ in l: ch.setdefault(x, ch[n])
        fb = FontBuilder(UPM, isTTF=True); fb.setupGlyphOrder(list(gl)); fb.setupCharacterMap(self.cmap); fb.setupGlyf(gl); g = fb.font['glyf']; e, famille = self.ecl, NOM+SORTES[sorte]; ps = f'{famille.replace(" ", "")}-{e}'; base = e == 'Lustre'
        fb.setupHorizontalMetrics({n: (ch[n], g[n].xMin if g[n].numberOfContours else 0) for n in gl}); fb.setupHorizontalHeader(ascent=ASC, descent=DESC)
        fb.setupNameTable({'copyright': '© 2026 LaFleurStudio. All rights reserved.', 'familyName': famille if base else f'{famille} {e}', 'styleName': 'Regular', 'typographicFamily': famille, 'typographicSubfamily': e, 'uniqueFontIdentifier': f'{VERSION};LFST;{ps}', 'fullName': f'{famille} {e}', 'version': 'Version '+VERSION, 'psName': ps, 'manufacturer': 'LaFleurStudio', 'designer': 'Jonathan Kern',
                           'description': SOURCE+DIT[e]+(' Colour font: the light, the night, the brass frame, the letter and the bulb are in the palette.' if C else ''), 'vendorURL': 'https://jonlekern.github.io/Fonts/', 'licenseDescription': LICENCE, 'licenseInfoURL': f'https://github.com/Jonlekern/Fonts/blob/main/{NOM.lower()}/LICENCE.txt'}, mac=False)
        fb.setupOS2(sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0, usWinAscent=ASC, usWinDescent=-DESC, sxHeight=round(H*K), sCapHeight=round(H*K), usWeightClass=400, achVendID='LFST', fsType=0, fsSelection=(1 << 7) | (1 << 6), version=4, ulCodePageRange1=1, sFamilyClass=0); fb.setupPost(italicAngle=0, underlinePosition=DESC, underlineThickness=round(14*K))
        if C: fb.setupCOLR(C); fb.setupCPAL([[rgb(c) for c in p] for p in PALETTES.values()], paletteTypes=[3]*len(PALETTES), paletteLabels=list(PALETTES), paletteEntryLabels=COUCHES)
        f = fb.font; f['head'].fontRevision = float(VERSION); addOpenTypeFeaturesFromString(f, self.code_fea())
        f['OS/2'].recalcUnicodeRanges(f); f['OS/2'].recalcCodePageRanges(f); f['OS/2'].recalcAvgCharWidth(f)
        p = newTable('prep'); p.program = ttProgram.Program(); p.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); f['prep'] = p; q = newTable('gasp'); q.version = 1; q.gaspRange = {0xFFFF: 15}; f['gasp'] = q; return ps, f

    def ecrit(self, sortie, sortes=SORTES):
        for d in ('ttf', 'woff2'): os.makedirs(os.path.join(sortie, d), exist_ok=True)
        self.lueurs(); r = []
        for s in sortes: ps, f = self.fonte(s); p = os.path.join(sortie, 'ttf', ps+'.ttf'); f.save(p); w = TTFont(p); w.flavor = 'woff2'; q = os.path.join(sortie, 'woff2', ps+'.woff2'); w.save(q); r += [p, q]
        return r
