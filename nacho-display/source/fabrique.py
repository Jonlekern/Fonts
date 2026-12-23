# La fabrique de Nacho Display : la police variable (Italique, Hauteur et trois curseurs sauvages) et les deux fixes (Regular, Italic).
import os, math
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
from fontTools import varLib
from fontTools.varLib import instancer
from glyphes import GLYPHES, CMAP, COURTES, familles, crenage_paire, NOMS_CHIFFRES
from formes import H

FAMILLE = 'Nacho Display'
PS = 'NachoDisplay'              # le nom sans espace, pour les fichiers et le nom PostScript
VERSION = '1.000'
LICENCE = 'Free for personal use. Commercial use requires prior written permission from LaFleurStudio'
PENTE = 12.0                       # degrés, à Italique plein
TAN = math.tan(math.radians(PENTE))
HAUT_MIN, HAUT_MAX = -100, 40      # le curseur Hauteur
ASC, DESC = 1160, -300
def echelle(h): return 1 + 0.45 * h / 100          # −100 : la lettre fait 55 % de sa hauteur ; +40 : 118 %

# les trois curseurs sauvages (0 à 100)
TREM = 34            # Tremble : chaque sommet part dans une direction au hasard, jusqu'à tant d'unités
DANS_ANGLE = 11.0    # Danse : chaque lettre penche d'un côté ou de l'autre, jusqu'à tant de degrés…
DANS_SAUT = 60       # … et saute ou descend, jusqu'à tant d'unités
GRIF = 0.12          # Griffes : un sommet sur deux s'écarte du centre de la lettre, l'autre s'en rapproche
GLITCHS = (('TREM', 'Tremble'), ('DANS', 'Danse'), ('GRIF', 'Griffes'))
AXES = 'DANS,GRIF,HAUT,TREM,slnt'


def _ops(p):
    """Le contour en unités entières, sans point en double."""
    rp = RecordingPen(); p.draw(rp); out = []; cur = []
    R = lambda q: (round(q[0]), round(q[1]))
    for op, a in rp.value:
        if op == 'moveTo': cur = [('moveTo', (R(a[0]),))]
        elif op == 'lineTo':
            q = R(a[0])
            if q != cur[-1][1][-1]: cur.append(('lineTo', (q,)))
        elif op in ('closePath', 'endPath'):
            if cur[-1][0] == 'lineTo' and cur[-1][1][-1] == cur[0][1][0]: cur.pop()
            if len(cur) > 2: out.extend(cur); out.append(('closePath', ()))
            cur = []
    return out


def glyphes_de_base():
    """Chaque glyphe en TrueType, droit, à hauteur normale."""
    out = {}
    for n, (p, ch) in GLYPHES.items():
        pen = TTGlyphPen(None)
        for op, a in _ops(p): getattr(pen, op)(*a)
        g = pen.glyph()
        if g.numberOfContours:
            g.flags[0] |= 0x40
        out[n] = (g, ch)
    return out


def glitch(nom, g, ch, quoi):
    """Les points d'un glyphe de base, déplacés par un curseur sauvage poussé à fond."""
    import random, zlib
    pts = [tuple(p) for p in g.coordinates]
    if not g.numberOfContours:
        return pts
    rnd = random.Random(zlib.crc32((quoi + nom).encode()))
    xs = [x for x, _ in pts]; ys = [y for _, y in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    if quoi == 'TREM':
        out = []
        for x, y in pts:
            a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0.45, 1) * TREM
            out.append((x + r * math.cos(a), y + r * math.sin(a)))
        return out
    if quoi == 'DANS':
        a = math.radians(rnd.choice((-1, 1)) * rnd.uniform(0.5, 1) * DANS_ANGLE); c, s_ = math.cos(a), math.sin(a)
        dy = rnd.choice((-1, 1)) * rnd.uniform(0.4, 1) * DANS_SAUT
        return [(cx + (x - cx) * c - (y - cy) * s_, cy + (x - cx) * s_ + (y - cy) * c + dy) for x, y in pts]
    if quoi == 'GRIF':
        out = []; d = 0
        for f in g.endPtsOfContours:
            for k, i in enumerate(range(d, f + 1)):
                x, y = pts[i]; e = GRIF if k % 2 == 0 else -GRIF * 0.55
                out.append((x + (x - cx) * e, y + (y - cy) * e))
            d = f + 1
        return out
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
    hautes = ' '.join(h for h, _ in COURTES); courtes = ' '.join(c for _, c in COURTES)
    L += [f'@hautes = [{hautes}];', f'@courtes = [{courtes}];',
          'feature calt {', "  sub @hautes @hautes' by @courtes;", '} calt;']      # la danse : dans un mot, on alterne les deux versions de chaque lettre
    return 'languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n' + '\n'.join(L)


def _noms(italique, variable):
    ps = f'{PS}-{"Italic" if italique else "Regular"}'
    return {'copyright': '© 2026 LaFleurStudio. All rights reserved.', 'familyName': FAMILLE,
            'styleName': 'Italic' if italique else 'Regular', 'uniqueFontIdentifier': f'{VERSION};LFST;{ps}',
            'fullName': FAMILLE + (' Italic' if italique else ''), 'version': f'Version {VERSION}',
            'psName': ps, 'manufacturer': 'LaFleurStudio', 'designer': 'Jonathan Kern',
            'vendorURL': 'https://jonlekern.github.io/Fonts/', 'licenseDescription': LICENCE,
            'licenseInfoURL': 'https://github.com/Jonlekern/Fonts/blob/main/nacho-display/LICENCE.txt'}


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
    for nom, pente in (('Regular', 0), ('Italic', 1)):
        i = InstanceDescriptor(); i.styleName = nom; i.familyName = FAMILLE; i.postScriptFontName = f'{PS}-{nom}'
        i.location = {'Slant': -PENTE * pente, 'Hauteur': 0, **zero}; ds.addInstance(i)
    vf, _, _ = varLib.build(ds, exclude=['STAT'])
    buildStatTable(vf, [
        {'tag': 'slnt', 'name': 'Slant', 'values': [{'value': 0, 'name': 'Upright', 'flags': 2}, {'value': -PENTE, 'name': 'T'}]},
        {'tag': 'HAUT', 'name': 'Hauteur', 'values': [{'value': HAUT_MIN, 'name': 'B'}, {'value': 0, 'name': 'Normal', 'flags': 2}, {'value': HAUT_MAX, 'name': 'H'}]},
    ] + [{'tag': tag, 'name': nom, 'values': [{'value': 0, 'name': 'Normal', 'flags': 2}, {'value': 100, 'name': tag[:2].capitalize()}]} for tag, nom in GLITCHS],
        elidedFallbackName=2, macNames=False)
    av = newTable('avar'); av.segments = {ax.axisTag: {-1.0: -1.0, 0.0: 0.0, 1.0: 1.0} for ax in vf['fvar'].axes}; vf['avar'] = av
    _finitions(vf); vf['name'].setName(PS, 25, 3, 1, 0x409)
    os.makedirs(os.path.join(sortie, 'variable'), exist_ok=True); os.makedirs(os.path.join(sortie, 'woff2'), exist_ok=True)
    out = os.path.join(sortie, 'variable', f'{PS}[{AXES}].ttf'); vf.save(out)
    w = TTFont(out); w.flavor = 'woff2'; w.save(os.path.join(sortie, 'woff2', f'{PS}[{AXES}].woff2'))
    return out


def fixes(sortie, chemin_var):
    """Regular et Italic, tirées de la variable à hauteur normale."""
    os.makedirs(os.path.join(sortie, 'ttf'), exist_ok=True); sorties = []
    for italique in (False, True):
        f = instancer.instantiateVariableFont(TTFont(chemin_var), {'slnt': -PENTE if italique else 0, 'HAUT': 0, **{t: 0 for t, _ in GLITCHS}})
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
