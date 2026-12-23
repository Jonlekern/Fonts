# La fabrique de Flaquard : la police variable (Remous, Fonte, Italique) et les deux fixes (Regular, Italic).
import os, math, unicodedata
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
from fontTools import varLib
from fontTools.varLib import instancer
import remous
from remous import ORDRE, CMAP, CHASSES

FAMILLE = 'Flaquard'
PS = 'Flaquard'
VERSION = '1.000'
LICENCE = 'Free for personal use. Commercial use requires prior written permission from LaFleurStudio'
PENTE = 12.0; TAN = math.tan(math.radians(PENTE))
REMO_MIN, REMO_MAX = 35, 100       # le Remous commence déjà liquide : pas de version sage
ASC, DESC = 1160, -420
AXES = 'FOND,REMO,slnt'

# les lettres et les chiffres existent en deux tirages, qui alternent dans un mot
DOUBLES = [n for n in ORDRE if n in CMAP.values() and unicodedata.category(chr(remous._NOM_DE[n]))[0] in 'LN']
GLYPHES = [(n, n, 'a') for n in ORDRE] + [(n + '.b', n, 'b') for n in DOUBLES]      # nom, glyphe d'Overshoot, tirage


def _glyphe(src, version, fond, remo, pente):
    pen = TTGlyphPen(None); t = TAN * pente
    for p in remous.lettre(src, fond, remo / 100, version):
        pts = [(round(x + t * (y - 365)), round(y)) for x, y in p[::-1]]          # Overshoot tourne dans l'autre sens que TrueType
        pen.qCurveTo(*pts, None); pen.closePath()
    return pen.glyph()


def code_fea():
    """Le crénage d'Overshoot, repris tel quel (les deux tirages d'une lettre se crènent pareil), et l'alternance."""
    st = remous._F['GPOS'].table.LookupList.Lookup[0].SubTable[0]
    alts = lambda n: [n] + ([n + '.b'] if n in DOUBLES else [])
    c1 = {}; c2 = {}
    for g in st.Coverage.glyphs: c1.setdefault(st.ClassDef1.classDefs.get(g, 0), []).extend(alts(g))
    for g, c in st.ClassDef2.classDefs.items(): c2.setdefault(c, []).extend(alts(g))
    L = [f"@g{i} = [{' '.join(v)}];" for i, v in c1.items()] + [f"@d{i} = [{' '.join(v)}];" for i, v in c2.items()] + ['feature kern {']
    for i, r in enumerate(st.Class1Record):
        for j, v in enumerate(r.Class2Record):
            k = v.Value1.XAdvance if v.Value1 else 0
            if k and i in c1 and j in c2: L.append(f'  pos @g{i} @d{j} {k};')
    L += ['} kern;', f"@a = [{' '.join(DOUBLES)}];", f"@b = [{' '.join(n + '.b' for n in DOUBLES)}];", 'feature calt {', "  sub @a @a' by @b;", '} calt;']
    return 'languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n' + '\n'.join(L)


def _noms(italique):
    ps = f'{PS}-{"Italic" if italique else "Regular"}'
    return {'copyright': '© 2026 LaFleurStudio. All rights reserved.', 'familyName': FAMILLE,
            'styleName': 'Italic' if italique else 'Regular', 'uniqueFontIdentifier': f'{VERSION};LFST;{ps}',
            'fullName': FAMILLE + (' Italic' if italique else ''), 'version': f'Version {VERSION}',
            'psName': ps, 'manufacturer': 'LaFleurStudio', 'designer': 'Jonathan Kern',
            'vendorURL': 'https://jonlekern.github.io/Fonts/', 'licenseDescription': LICENCE,
            'licenseInfoURL': 'https://github.com/Jonlekern/Fonts/blob/main/flaquard/LICENCE.txt'}


def master(fond, remo, pente, fea):
    gl = {n: _glyphe(src, v, fond, remo, pente) for n, src, v in GLYPHES}
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder([n for n, _, _ in GLYPHES]); fb.setupCharacterMap(dict(CMAP)); fb.setupGlyf(gl)
    fb.setupHorizontalMetrics({n: (CHASSES[src], gl[n].xMin if gl[n].numberOfContours else 0) for n, src, _ in GLYPHES})
    fb.setupHorizontalHeader(ascent=ASC, descent=DESC)
    fb.setupNameTable(_noms(False), mac=False)
    fb.setupOS2(sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0, usWinAscent=ASC, usWinDescent=-DESC, sxHeight=599, sCapHeight=730,
                usWeightClass=400, achVendID='LFST', fsType=4, fsSelection=(1 << 7) | (1 << 6), version=4, ulCodePageRange1=1, sFamilyClass=0)
    fb.setupPost(italicAngle=0, underlinePosition=-180, underlineThickness=100)
    f = fb.font
    addOpenTypeFeaturesFromString(f, fea)
    f['OS/2'].recalcUnicodeRanges(f); f['OS/2'].recalcCodePageRanges(f); f['OS/2'].recalcAvgCharWidth(f)
    return f


def _finitions(f):
    prep = newTable('prep'); prep.program = ttProgram.Program()
    prep.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); f['prep'] = prep
    gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 15}; f['gasp'] = gasp


def variable(sortie):
    fea = code_fea(); ds = DesignSpaceDocument()
    for tag, nom, lo, de, hi in (('REMO', 'Remous', REMO_MIN, REMO_MIN, REMO_MAX), ('FOND', 'Fonte', 0, 100, 100), ('slnt', 'Slant', -PENTE, 0, 0)):
        a = AxisDescriptor(); a.tag = tag; a.name = nom; a.minimum, a.default, a.maximum = lo, de, hi; ds.addAxis(a)
    for nom, fond, remo, pente in (('base', 1, REMO_MIN, 0), ('remous', 1, REMO_MAX, 0), ('dur', 0, REMO_MIN, 0), ('penche', 1, REMO_MIN, 1)):
        s = SourceDescriptor(); s.font = master(fond, remo, pente, fea); s.name = nom
        s.location = {'Remous': remo, 'Fonte': fond * 100, 'Slant': -PENTE * pente}; ds.addSource(s)
    for nom, pente in (('Regular', 0), ('Italic', 1)):
        i = InstanceDescriptor(); i.styleName = nom; i.familyName = FAMILLE; i.postScriptFontName = f'{PS}-{nom}'
        i.location = {'Remous': REMO_MIN, 'Fonte': 100, 'Slant': -PENTE * pente}; ds.addInstance(i)
    vf, _, _ = varLib.build(ds, exclude=['STAT'])
    buildStatTable(vf, [
        {'tag': 'REMO', 'name': 'Remous', 'values': [{'value': REMO_MIN, 'name': 'Normal', 'flags': 2}, {'value': REMO_MAX, 'name': 'Remous'}]},
        {'tag': 'FOND', 'name': 'Fonte', 'values': [{'value': 0, 'name': 'Dur'}, {'value': 100, 'name': 'Fondu', 'flags': 2}]},
        {'tag': 'slnt', 'name': 'Slant', 'values': [{'value': 0, 'name': 'Upright', 'flags': 2}, {'value': -PENTE, 'name': 'Tilt'}]},
    ], elidedFallbackName=2, macNames=False)
    av = newTable('avar'); av.segments = {ax.axisTag: {-1.0: -1.0, 0.0: 0.0, 1.0: 1.0} for ax in vf['fvar'].axes}; vf['avar'] = av
    _finitions(vf); vf['name'].setName(PS, 25, 3, 1, 0x409)
    os.makedirs(os.path.join(sortie, 'variable'), exist_ok=True); os.makedirs(os.path.join(sortie, 'woff2'), exist_ok=True)
    out = os.path.join(sortie, 'variable', f'{PS}[{AXES}].ttf'); vf.save(out)
    w = TTFont(out); w.flavor = 'woff2'; w.save(os.path.join(sortie, 'woff2', f'{PS}[{AXES}].woff2'))
    return out


def fixes(sortie, chemin_var):
    """Regular et Italic, tirées de la variable (Remous 35, Fonte 100)."""
    os.makedirs(os.path.join(sortie, 'ttf'), exist_ok=True); sorties = []
    for italique in (False, True):
        f = instancer.instantiateVariableFont(TTFont(chemin_var), {'slnt': -PENTE if italique else 0, 'REMO': REMO_MIN, 'FOND': 100})
        for k in ('STAT', 'avar'):
            if k in f: del f[k]
        n = _noms(italique); nt = f['name']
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
