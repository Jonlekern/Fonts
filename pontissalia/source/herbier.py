"""L'herbier : Pontissalia Herbier, une plante par lettre. Une commande : python3 source/herbier.py  (sortie : fonts/ttf et fonts/woff2)"""
import os, sys, string, unicodedata
from concurrent.futures import ProcessPoolExecutor
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
import jeu, plantes
from espace import bords, etale, LOIN
from fabrique import net, LICENCE, NOTDEF
from formes import plat, segments
from lettres import GRAISSES

FAMILLE, VERSION = 'Pontissalia Herbier', '1.001'
SOURCE = 'Twenty-six plants from absinthe recipes, one for each letter, redrawn in the style of Pontissalia after engravings in old botany books.'
ASC, DESC, FIN = 1040, -230, 4.096                   # la même hauteur de ligne que Pontissalia ; une plante fait 1000 de haut
BORD, AIR, SERRE, MOT = 32, 58, -110, 300             # le blanc de chaque côté, le blanc entre deux plantes, le crénage le plus fort, l'espace
EN_PLUS = {'Æ': 'A', 'Œ': 'O', 'Ø': 'O', 'Đ': 'D', 'Ð': 'D', 'Ħ': 'H', 'Ł': 'L', 'ẞ': 'S', 'ß': 'S', 'ı': 'I'}
EMOJI = {0x1F377: 'verre', 0x1F37E: 'bouteille'}                                  # repris de Pontissalia 68 : sans eux, un téléphone mettrait les siens


def plante(c): g = getattr(plantes, c)(); return c, segments(g), bords(plat(g))


def cmap():
    """les minuscules et les lettres accentuées donnent la plante de leur capitale"""
    m = {0x20: 'space', 0xA0: 'uni00A0', 0x202F: 'uni202F', **EMOJI}
    for k in list(range(0x41, 0x17F))+list(range(0x1E80, 0x1EF4))+[0x218, 0x219, 0x21A, 0x21B, 0x1E9E]:
        c = chr(k); b = EN_PLUS.get(c) or EN_PLUS.get(c.upper()) or unicodedata.normalize('NFD', c)[0].upper()
        if b in string.ascii_uppercase and c not in 'ſẛ' and c.isalpha() and not unicodedata.decomposition(c).startswith('<'): m[k] = b
    return m


def crenage(B, L):
    """deux silhouettes qui s'emboîtent se rapprochent, jusqu'au blanc voulu"""
    D = np.array([np.where(np.isnan(B[c][1]), LOIN, np.nanmax(B[c][1])+BORD-B[c][1]) for c in L]); G = np.array([np.where(np.isnan(B[c][0]), LOIN, B[c][0]-np.nanmin(B[c][0])+BORD) for c in L]); D = etale(D)
    return {(a, b): round(v*FIN) for i, a in enumerate(L) for j, b in enumerate(L) if (v := float(np.clip(AIR-(D[i]+G[j]).min(), SERRE, 0))) <= -6}


def fabrique(sortie):
    L = string.ascii_uppercase
    with ProcessPoolExecutor() as ex: R = {c: (s, b) for c, s, b in ex.map(plante, L)}
    J = jeu.Jeu(GRAISSES['68'][1]); R.update({n: (segments(J.forme[n]), bords(plat(J.forme[n]))) for n in EMOJI.values()}); T = list(R)
    gl, ch = {}, {}; pen = TTGlyphPen(None); r = lambda v: round(v*FIN)
    for c in NOTDEF: pen.moveTo((r(c[0][0]), r(c[0][1]))); [pen.lineTo((r(x), r(y))) for x, y in c[1:]]; pen.closePath()
    gl['.notdef'], ch['.notdef'] = pen.glyph(), r(380)
    for n, e in (('space', MOT), ('uni00A0', MOT), ('uni202F', 180)): gl[n], ch[n] = TTGlyphPen(None).glyph(), r(e)
    for c, (S, (g, d)) in R.items():
        x0, x1 = float(np.nanmin(g)), float(np.nanmax(d)); pen = TTGlyphPen(None); cu = Cu2QuPen(pen, .9, reverse_direction=False); C = [s for s in (net(q, BORD-x0) for q in S) if len(s) > 1]
        for s in C:
            cu.moveTo(s[0][1])
            for v, _, q in s: getattr(cu, v)(*q)
            cu.closePath()
        gl[c], ch[c] = pen.glyph(), r(x1-x0+2*BORD)
    fb = FontBuilder(round(1000*FIN), isTTF=True); fb.setupGlyphOrder(list(gl)); fb.setupCharacterMap(cmap(), uvs=[(c, v, None) for c in EMOJI for v in (0xFE0E, 0xFE0F)]); fb.setupGlyf(gl); glyf = fb.font['glyf']
    for n in T:                                       # les pleins tournent dans le sens des aiguilles, les vides dans l'autre
        q = glyf[n]; P = np.array(q.coordinates, float); k0 = 0; A = []
        for k1 in q.endPtsOfContours: u = P[k0:k1+1]; w = np.roll(u, -1, 0); A.append((u[:, 0]*w[:, 1]-w[:, 0]*u[:, 1]).sum()/2); k0 = k1+1
        if max(A, key=abs) > 0:
            k0 = 0
            for k1 in q.endPtsOfContours: q.coordinates[k0:k1+1] = q.coordinates[k0:k1+1][::-1]; q.flags[k0:k1+1] = q.flags[k0:k1+1][::-1]; k0 = k1+1
        q.recalcBounds(glyf)
    haut, bas = max(glyf[n].yMax for n in T), min(glyf[n].yMin for n in T); ps = 'PontissaliaHerbier-Regular'
    fb.setupHorizontalMetrics({n: (ch[n], glyf[n].xMin if glyf[n].numberOfContours else 0) for n in gl}); fb.setupHorizontalHeader(ascent=r(ASC), descent=r(DESC))
    fb.setupNameTable({'copyright': '© 2027 LaFleurStudio. All rights reserved.', 'familyName': FAMILLE, 'styleName': 'Regular', 'uniqueFontIdentifier': f'{VERSION};LFST;{ps}', 'fullName': f'{FAMILLE} Regular', 'version': 'Version '+VERSION, 'psName': ps, 'manufacturer': 'LaFleurStudio', 'designer': 'Jonathan Kern',
                       'description': SOURCE, 'vendorURL': 'https://jonlekern.github.io/Fonts/', 'licenseDescription': LICENCE, 'licenseInfoURL': 'https://github.com/Jonlekern/Fonts/blob/main/pontissalia/LICENCE.txt'}, mac=False)
    fb.setupOS2(sTypoAscender=r(ASC), sTypoDescender=r(DESC), sTypoLineGap=0, usWinAscent=max(haut, r(ASC)), usWinDescent=-bas, sxHeight=r(1000), sCapHeight=r(1000), usWeightClass=400, achVendID='LFST', fsType=0, fsSelection=(1 << 7) | (1 << 6), version=4, ulCodePageRange1=1, sFamilyClass=0)
    fb.setupPost(italicAngle=0, underlinePosition=r(-160), underlineThickness=r(60)); f = fb.font; f['head'].fontRevision = float(VERSION)
    K = crenage({c: b for c, (_, b) in R.items()}, L); addOpenTypeFeaturesFromString(f, '\n'.join(['languagesystem DFLT dflt;', 'languagesystem latn dflt;', 'feature kern {']+[f'  pos {a} {b} {v};' for (a, b), v in K.items()]+['} kern;', f'table GDEF {{ GlyphClassDef [{" ".join(T)} space uni00A0 uni202F], , , ; }} GDEF;']))
    f['OS/2'].panose.bFamilyType = 5                  # une police d'images
    f['OS/2'].recalcUnicodeRanges(f); f['OS/2'].recalcCodePageRanges(f); f['OS/2'].recalcAvgCharWidth(f)
    p = newTable('prep'); p.program = ttProgram.Program(); p.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); f['prep'] = p; g = newTable('gasp'); g.version = 1; g.gaspRange = {0xFFFF: 15}; f['gasp'] = g
    for d in ('ttf', 'woff2'): os.makedirs(os.path.join(sortie, d), exist_ok=True)
    t = os.path.join(sortie, 'ttf', ps+'.ttf'); f.save(t); w = TTFont(t); w.flavor = 'woff2'; q = os.path.join(sortie, 'woff2', ps+'.woff2'); w.save(q); return t, q, len(K), {n: len(glyf[n].coordinates) for n in L}


if __name__ == '__main__':
    t, q, k, n = fabrique(os.path.join(ICI, '..', 'fonts'))
    for p in (t, q): print(os.path.normpath(p), os.path.getsize(p))
    print(k, 'paires ; points :', n)
