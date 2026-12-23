# La fabrique de Cabine : la police variable (Italique + Hauteur) et les deux fixes (Regular, Italic).
import os, math
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
from fontTools import varLib
from fontTools.varLib import instancer
from glyphes import GLYPHES, CMAP, familles, crenage_paire, NOMS_CHIFFRES
from formes import H

FAMILLE = 'Cabine'
VERSION = '1.000'
LICENCE = 'Free for personal use. Commercial use requires prior written permission from LaFleurStudio'
PENTE = 14.0                       # degrés, à Italique plein
TAN = math.tan(math.radians(PENTE))
HAUT_MIN, HAUT_MAX = -100, 40      # le curseur Hauteur
ASC, DESC = 1160, -300
def echelle(h): return 1 + 0.45 * h / 100          # −100 : la lettre fait 55 % de sa hauteur ; +40 : 118 %

# les trois curseurs « glitch » (0 à 100)
BANDE_Y, BANDE_H = 350, 190        # Bande : une bande noire traverse le mot à mi-hauteur ; son épaisseur à 100
TOUR_ANGLE = 24.0                  # Rotation : un seul morceau de la lettre tourne, de tant de degrés à 100
ANGL_MIN, ANGL_MAX = 6.0, 17.0     # Angles : chaque morceau prend un angle au hasard, entre ces deux valeurs, d'un côté ou de l'autre
GLITCHS = (('BAND', 'Bande'), ('TOUR', 'Rotation'), ('ANGL', 'Angles'))
AXES = 'ANGL,BAND,HAUT,TOUR,slnt'


def _ops(p):
    """Le contour en unités entières, sans point en double."""
    rp = RecordingPen(); p.draw(rp); out = []; cur = []
    R = lambda q: (round(q[0]), round(q[1]))
    for op, a in rp.value:
        if op == 'moveTo': cur = [('moveTo', (R(a[0]),))]
        elif op == 'lineTo':
            q = R(a[0])
            if q != cur[-1][1][-1]: cur.append(('lineTo', (q,)))
        elif op in ('curveTo', 'qCurveTo'): cur.append((op, tuple(R(q) for q in a)))
        elif op in ('closePath', 'endPath'):
            if cur[-1][0] == 'lineTo' and cur[-1][1][-1] == cur[0][1][0]: cur.pop()
            if len(cur) > 2: out.extend(cur); out.append(('closePath', ()))
            cur = []
    return out


def _graine(p):
    """Un point bien à l'intérieur de l'encre, de préférence sur la ligne de la bande."""
    from formes import dans, rect
    x0, y0, x1, y1 = p.bounds
    for y in [BANDE_Y] + [y0 + (y1 - y0) * k / 12 for k in (6, 4, 8, 3, 9, 2, 10, 5, 7, 1, 11)]:
        t = dans(p, rect(-9000, y - 5, 9000, y + 5)); meilleur = None
        for c in t.contours:
            a, b_, c_, d = c.bounds
            if d - b_ > 9.5 and (meilleur is None or c_ - a > meilleur[1] - meilleur[0]): meilleur = (a, c_)
        if meilleur and meilleur[1] - meilleur[0] >= 16:
            return round((meilleur[0] + meilleur[1]) / 2), round(y)
    return round((x0 + x1) / 2), round((y0 + y1) / 2)


def glyphes_de_base():
    """Chaque glyphe en TrueType, droit, à hauteur normale."""
    out = {}
    for n, (p, ch) in GLYPHES.items():
        pen = TTGlyphPen(None); cu = Cu2QuPen(pen, 1.0)
        for op, a in _ops(p): getattr(cu, op)(*a)
        if any(o == 'moveTo' for o, _ in _ops(p)):        # la bande : au repos, un grain de 4 unités caché dans l'encre de la lettre
            x, y = _graine(p)
            pen.moveTo((x - 2, y - 2)); pen.lineTo((x - 2, y + 2)); pen.lineTo((x + 2, y + 2)); pen.lineTo((x + 2, y - 2)); pen.closePath()
        g = pen.glyph()
        if g.numberOfContours:
            g.flags[0] |= 0x40                             # des contours peuvent se recouvrir (la bande, un morceau qui tourne)
        out[n] = (g, ch)
    return out


def _morceaux(g):
    """Les morceaux d'un glyphe : chaque contour extérieur avec ses vides. Rend des listes d'indices de points.
    Le dernier contour (la bande) est laissé de côté."""
    fins = list(g.endPtsOfContours)[:-1]; pts = list(g.coordinates); conts = []; d = 0
    for f in fins:
        conts.append(list(range(d, f + 1))); d = f + 1
    def aire(c):
        return sum(pts[c[i]][0] * pts[c[(i + 1) % len(c)]][1] - pts[c[(i + 1) % len(c)]][0] * pts[c[i]][1] for i in range(len(c))) / 2
    def dedans(p, c):
        x, y = p; r = False
        for i in range(len(c)):
            (x0, y0), (x1, y1) = pts[c[i]], pts[c[(i + 1) % len(c)]]
            if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0): r = not r
        return r
    ext = [c for c in conts if aire(c) < 0]; vides = [c for c in conts if aire(c) >= 0]
    out = [{'pts': list(c), 'aire': -aire(c)} for c in ext]
    for v in vides:
        for m, c in zip(out, ext):
            if dedans(pts[v[0]], c): m['pts'] += v; break
    return out


def _tourne(pts, idx, angle):
    xs = [pts[i][0] for i in idx]; ys = [pts[i][1] for i in idx]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; a = math.radians(angle); c, s_ = math.cos(a), math.sin(a)
    for i in idx:
        x, y = pts[i][0] - cx, pts[i][1] - cy
        pts[i] = (cx + x * c - y * s_, cy + x * s_ + y * c)


def glitch(nom, g, ch, quoi):
    """Les points d'un glyphe de base, déplacés par un curseur glitch poussé à fond."""
    import random, zlib
    pts = [tuple(p) for p in g.coordinates]
    if not g.numberOfContours:
        return pts
    n = len(pts); graine = zlib.crc32(nom.encode())
    if quoi in ('BAND', 'BAND1'):                       # BAND1 : la bande vient d'apparaître, sur toute la largeur, fine comme un fil
        h = BANDE_H if quoi == 'BAND' else 4
        pts[n - 4:] = [(0, BANDE_Y - h / 2), (0, BANDE_Y + h / 2), (ch, BANDE_Y + h / 2), (ch, BANDE_Y - h / 2)]
        return pts
    ms = _morceaux(g)
    if not ms:
        return pts
    if quoi == 'TOUR':
        sens = 1 if graine % 2 else -1
        gros = [m for m in ms if m['aire'] > 0.25 * max(x['aire'] for x in ms)]
        if len(gros) == 1:
            _tourne(pts, [i for m in ms for i in m['pts']], sens * TOUR_ANGLE / 2)          # une lettre d'un seul bloc tourne tout entière, moitié moins
        else:
            m = min(gros, key=lambda m: (round(m['aire'] / 2000), -max(pts[i][0] for i in m['pts'])))
            _tourne(pts, m['pts'], sens * TOUR_ANGLE)
    elif quoi == 'ANGL':
        rnd = random.Random(graine)
        for m in ms:
            _tourne(pts, m['pts'], rnd.choice((-1, 1)) * rnd.uniform(ANGL_MIN, ANGL_MAX))
    return pts


NOTDEF = [(50, 0), (50, 700), (450, 700), (450, 0), (100, 50), (400, 50), (400, 650), (100, 650)]


def _notdef():
    pen = TTGlyphPen(None)
    for c in (NOTDEF[:4], NOTDEF[4:]):
        pen.moveTo(c[0]); [pen.lineTo(q) for q in c[1:]]; pen.closePath()
    return pen.glyph()


def code_kern():
    fam = familles(); cl = lambda pre, b: f'@{pre}_' + b.replace('.', '_')
    L = [f"{cl('k', b)} = [{' '.join(gl)}];" for b, gl in fam.items()] + ['feature kern {']
    for a in fam:
        for b in fam:
            k = crenage_paire(a, b)
            if k: L.append(f"  pos {cl('k', a)} {cl('k', b)} {k};")
    L.append('} kern;')
    return 'languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n' + '\n'.join(L)


def _noms(italique, variable):
    ps = f'{FAMILLE}-{"Italic" if italique else "Regular"}'
    return {'copyright': '© 2026 LaFleurStudio. All rights reserved.', 'familyName': FAMILLE,
            'styleName': 'Italic' if italique else 'Regular', 'uniqueFontIdentifier': f'{VERSION};LFST;{ps}',
            'fullName': FAMILLE + (' Italic' if italique else ''), 'version': f'Version {VERSION}',
            'psName': ps, 'manufacturer': 'LaFleurStudio', 'designer': 'Jonathan Kern',
            'vendorURL': 'https://jonlekern.github.io/Fonts/', 'licenseDescription': LICENCE,
            'licenseInfoURL': 'https://github.com/Jonlekern/Fonts/blob/main/cabine/LICENCE.txt'}


def master(base, pente, haut, kern, quoi=None):
    """Un master : les glyphes de base (au besoin glitchés), étirés en hauteur puis penchés. Toujours les mêmes points."""
    sy = echelle(haut); t = TAN * pente
    ordre = ['.notdef'] + list(base); gl = {'.notdef': _notdef()}; la = {'.notdef': (500, 50)}
    for n, (g0, ch) in base.items():
        g = TTGlyphPen(None).glyph() if g0.numberOfContours == 0 else None
        if g is None:
            import copy
            g = copy.deepcopy(g0)
            src = glitch(n, g0, ch, quoi) if quoi else g0.coordinates
            g.coordinates = GlyphCoordinates([(round(x + t * (y * sy - H / 2 * sy)), round(y * sy)) for x, y in src])
        gl[n] = g
        la[n] = (ch, min((x for x, _ in g.coordinates), default=0) if g.numberOfContours else 0)
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(ordre); fb.setupCharacterMap(dict(CMAP)); fb.setupGlyf(gl)
    fb.setupHorizontalMetrics(la); fb.setupHorizontalHeader(ascent=ASC, descent=DESC)
    fb.setupNameTable(_noms(False, True), mac=False)
    fb.setupOS2(sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0, usWinAscent=ASC, usWinDescent=-DESC, sxHeight=H, sCapHeight=H,
                usWeightClass=400, achVendID='LFST', fsType=4, fsSelection=(1 << 7) | (1 << 6), version=4, ulCodePageRange1=1, sFamilyClass=0)
    fb.setupPost(italicAngle=0, underlinePosition=-180, underlineThickness=100)
    f = fb.font
    addOpenTypeFeaturesFromString(f, kern)
    f['OS/2'].recalcUnicodeRanges(f); f['OS/2'].recalcCodePageRanges(f); f['OS/2'].recalcAvgCharWidth(f)
    return f


def _finitions(f):
    prep = newTable('prep'); prep.program = ttProgram.Program()
    prep.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); f['prep'] = prep
    gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 15}; f['gasp'] = gasp


def variable(sortie):
    base = glyphes_de_base(); kern = code_kern()
    ds = DesignSpaceDocument()
    a = AxisDescriptor(); a.tag = 'slnt'; a.name = 'Slant'; a.minimum, a.default, a.maximum = -PENTE, 0, 0; ds.addAxis(a)
    b = AxisDescriptor(); b.tag = 'HAUT'; b.name = 'Hauteur'; b.minimum, b.default, b.maximum = HAUT_MIN, 0, HAUT_MAX; ds.addAxis(b)
    for tag, nom in GLITCHS:
        c = AxisDescriptor(); c.tag = tag; c.name = nom; c.minimum, c.default, c.maximum = 0, 0, 100; ds.addAxis(c)
    zero = {nom: 0 for _, nom in GLITCHS}
    for pente in (0, 1):
        for haut in (0, HAUT_MIN, HAUT_MAX):
            s = SourceDescriptor(); s.font = master(base, pente, haut, kern); s.location = {'Slant': -PENTE * pente, 'Hauteur': haut, **zero}
            s.name = f'm{pente}_{haut}'; ds.addSource(s)
    for tag, nom in GLITCHS:                      # un master par curseur glitch, poussé à fond, tout le reste au repos
        s = SourceDescriptor(); s.font = master(base, 0, 0, kern, tag); s.location = {'Slant': 0, 'Hauteur': 0, **zero, nom: 100}
        s.name = 'g' + tag; ds.addSource(s)
    s = SourceDescriptor(); s.font = master(base, 0, 0, kern, 'BAND1'); s.location = {'Slant': 0, 'Hauteur': 0, **zero, 'Bande': 2}
    s.name = 'gBAND1'; ds.addSource(s)       # entre 0 et 2, le grain caché devient un fil ; de 2 à 100, le fil s'épaissit
    for nom, pente in (('Regular', 0), ('Italic', 1)):
        i = InstanceDescriptor(); i.styleName = nom; i.familyName = FAMILLE; i.postScriptFontName = f'{FAMILLE}-{nom}'
        i.location = {'Slant': -PENTE * pente, 'Hauteur': 0, **zero}; ds.addInstance(i)
    vf, _, _ = varLib.build(ds, exclude=['STAT'])
    buildStatTable(vf, [
        {'tag': 'slnt', 'name': 'Slant', 'values': [{'value': 0, 'name': 'Upright', 'flags': 2}, {'value': -PENTE, 'name': 'Tilt'}]},
        {'tag': 'HAUT', 'name': 'Hauteur', 'values': [{'value': HAUT_MIN, 'name': 'Bas'}, {'value': 0, 'name': 'Normal', 'flags': 2}, {'value': HAUT_MAX, 'name': 'Haut'}]},
    ] + [{'tag': tag, 'name': nom, 'values': [{'value': 0, 'name': 'Normal', 'flags': 2}, {'value': 100, 'name': tag.capitalize()}]} for tag, nom in GLITCHS],
        elidedFallbackName=2, macNames=False)
    av = newTable('avar'); av.segments = {ax.axisTag: {-1.0: -1.0, 0.0: 0.0, 1.0: 1.0} for ax in vf['fvar'].axes}; vf['avar'] = av
    _finitions(vf); vf['name'].setName(FAMILLE, 25, 3, 1, 0x409)
    os.makedirs(os.path.join(sortie, 'variable'), exist_ok=True); os.makedirs(os.path.join(sortie, 'woff2'), exist_ok=True)
    out = os.path.join(sortie, 'variable', f'{FAMILLE}[{AXES}].ttf'); vf.save(out)
    w = TTFont(out); w.flavor = 'woff2'; w.save(os.path.join(sortie, 'woff2', f'{FAMILLE}[{AXES}].woff2'))
    return out


def fixes(sortie, chemin_var):
    """Regular et Italic, tirées de la variable à hauteur normale."""
    os.makedirs(os.path.join(sortie, 'ttf'), exist_ok=True); sorties = []
    for italique in (False, True):
        f = instancer.instantiateVariableFont(TTFont(chemin_var), {'slnt': -PENTE if italique else 0, 'HAUT': 0, **{t: 0 for t, _ in GLITCHS}})
        for nomg in f.getGlyphOrder():                 # le grain de la bande ne sert qu'à la variable : on l'enlève des fixes
            g = f['glyf'][nomg]
            if g.numberOfContours and g.numberOfContours > 0:
                pen = TTGlyphPen(None); rp = RecordingPen(); g.draw(rp, f['glyf']); conts = []; cont = []
                for op, a_ in rp.value:
                    cont.append((op, a_))
                    if op in ('closePath', 'endPath'): conts.append(cont); cont = []
                for cont in conts[:-1]:
                    for op, a_ in cont: getattr(pen, op)(*a_)
                f['glyf'][nomg] = pen.glyph()
        for k in ('STAT', 'avar'):
            if k in f: del f[k]
        n = _noms(italique, False); nt = f['name']
        nt.names = [r for r in nt.names if r.nameID not in (25,) and r.nameID < 256]
        for nid, cle in ((1, 'familyName'), (2, 'styleName'), (3, 'uniqueFontIdentifier'), (4, 'fullName'), (6, 'psName')):
            nt.setName(n[cle], nid, 3, 1, 0x409)
        f['OS/2'].fsSelection = (1 << 7) | ((1 << 0) if italique else (1 << 6))
        f['head'].macStyle = 2 if italique else 0
        f['post'].italicAngle = -PENTE if italique else 0
        f['hhea'].caretSlopeRise = 1000 if italique else 1; f['hhea'].caretSlopeRun = round(1000 * TAN) if italique else 0
        ital = {'value': 1, 'name': 'Italic'} if italique else {'value': 0, 'name': 'Roman', 'flags': 2, 'linkedValue': 1}
        buildStatTable(f, [{'tag': 'wght', 'name': 'Weight', 'values': [{'value': 400, 'name': 'Regular', 'flags': 2}]},
                           {'tag': 'ital', 'name': 'Italic', 'values': [ital]}], elidedFallbackName=2, macNames=False)
        out = os.path.join(sortie, 'ttf', n['psName'] + '.ttf'); f.save(out)
        w = TTFont(out); w.flavor = 'woff2'; w.save(os.path.join(sortie, 'woff2', n['psName'] + '.woff2')); sorties.append(out)
    return sorties
