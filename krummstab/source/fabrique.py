"""La fabrique de Krummstab : une police variable (le curseur Torsion) et trois coupes fixes."""
import os, math
from multiprocessing import Pool
import numpy as np
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.cu2qu import curves_to_quadratic
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
from fontTools.designspaceLib import DesignSpaceDocument, AxisDescriptor, SourceDescriptor, InstanceDescriptor
from fontTools import varLib
from fontTools.varLib import instancer
import plume, contour, minuscules, capitales, signes, jeu, espace
from regles import code_fea

FAMILLE = 'Krummstab'; PS = 'Krummstab'; VERSION = '1.000'
LICENCE = 'Free for personal use. Commercial use requires prior written permission from LaFleurStudio'
ASC, DESC = 970, -300
CRANS = (0, 50, 100)                                              # les trois positions dessinées
COUPES = (('Regular', 0, 'Krummstab'), ('Krumm', 50, 'Krummstab Krumm'), ('Ganz Krumm', 100, 'Krummstab Ganz Krumm'))
D = plume.DOSES; K = range(len(D))

_T = {}
def tables():
    if not _T:
        _T.update(min=[minuscules.lettres(q) for q in D], cap=[capitales.lettres(q) for q in D], sob=[capitales.lettres(q, 'sobre') for q in D], deb=[capitales.lettres(q, 'debut') for q in D],
                  sig=[{k: (v, 0) for k, v in signes.signes(q).items()} for q in D], acc=[{k: (v, 0) for k, v in signes.marques(q).items()} for q in D])
    return _T


def _dessine(a):
    """Un glyphe dessiné : ses contours en courbes, aux trois positions."""
    nom, r = a; T = tables(); contour.SOUCIS.clear()
    par = [list(t[r[2]][0]) for t in T[r[1]]]
    if r[0] == 'fondu':
        for k in K: par[k] += [plume.Trace([(x + r[4], y) for x, y in t.pts], t.plume, plume.raide(-40)) for t in T['acc'][k][r[3]][0]]
    return nom, contour.glyphe(par, nom), list(contour.SOUCIS)


def dessins(R):
    """Tous les glyphes dessinés (en parallèle)."""
    J = [(n, r) for n, r in R.items() if r[0] != 'compose']
    with Pool(min(4, os.cpu_count() or 1)) as p: S = p.map(_dessine, J, chunksize=4)
    soucis = [x for s in S for x in s[2]]
    assert not soucis, soucis
    return {n: s for n, s, _ in S}


def quadratique(segs, dx):
    """Les contours en TrueType, avec les mêmes points aux trois positions : pour chaque contour, la liste des (x, y, sur la courbe) par position."""
    out = []
    for c in segs:
        fin = lambda s, k: s[1][k] if s[0] == 'L' else s[1][k][2]
        pts = [[] for _ in K]
        prec = [fin(c[-1], k) for k in K]
        for s in c:
            if s[0] == 'C':
                qs = curves_to_quadratic([[tuple(prec[k]), tuple(s[1][k][0]), tuple(s[1][k][1]), tuple(s[1][k][2])] for k in K], [0.5] * len(D))
                for k in K: pts[k] += [(x, y, 0) for x, y in qs[k][1:-1]]
            for k in K: pts[k].append((*fin(s, k), 1))
            prec = [fin(s, k) for k in K]
        out.append([[(round(x + dx), round(y), o) for x, y, o in p] for p in pts])
    return out


def _glyphe(contours, k):
    pen = TTGlyphPen(None)
    for c in contours:
        p = c[k]
        i0 = next(i for i, q in enumerate(p) if q[2]); p = p[i0:] + p[:i0]
        pen.moveTo(p[0][:2]); off = []
        for x, y, o in p[1:]:
            if o:
                if off: pen.qCurveTo(*off, (x, y)); off = []
                else: pen.lineTo((x, y))
            else: off.append((x, y))
        if off: pen.qCurveTo(*off, p[0][:2])
        pen.closePath()
    g = pen.glyph(dropImpliedOnCurves=False)
    return g


def _compose(pieces):
    g = Glyph(); g.numberOfContours = -1; g.components = []
    for nom, x, y in pieces:
        c = GlyphComponent(); c.glyphName = nom; c.x, c.y = round(x), round(y); c.flags = 0x204 if not g.components else 0x4
        g.components.append(c)
    return g


NOTDEF = [[(60, 0), (60, 700), (440, 700), (440, 0)], [(110, 50), (390, 50), (390, 650), (110, 650)]]


class Fonte:
    """Tout ce qui se calcule une seule fois : dessins, espacement, crénage, ancres."""
    def __init__(self):
        self.R = R = jeu.recettes(list(signes.signes(1.0)))
        self.segs = dessins(R)
        encre = {n: [contour.aplat(s, k, 6) for k in K] for n, s in self.segs.items()}
        for n, r in R.items():
            if r[0] == 'compose':
                if r[2] is None: encre[n] = encre[r[1]]; continue
                dx = [self.pose_accent(n, k) for k in K]
                encre[n] = [encre[r[1]][k] + [c + np.array(dx[k]) for c in encre[r[2]][k]] for k in K]
        self.encre = encre
        sorte = {}
        for n, r in R.items():
            t = R[r[1]][1] if r[0] == 'compose' else r[1]
            sorte[n] = {'min': 'min', 'cap': 'cap', 'sob': 'cap', 'deb': 'deb', 'sig': 'sig', 'acc': 'sig'}[t]
        self.sorte = sorte
        self.corps = {n: jeu.corps(n, R) for n in R}
        self.E = E = espace.Espace(encre, sorte, self.corps)
        for n in R:
            if self.corps[n] != n: E.ajuste(n, self.corps[n])
        marques = [n for n, r in R.items() if r[0] == 'dessin' and r[1] == 'acc' and n not in jeu.CHASSANTS]
        self.marques = marques
        large = max(E.pose[n][1] for n in espace.CALCUL)
        for n in espace.CALCUL: ox, c = E.pose[n]; E.pose[n] = (ox + (large - c) / 2, large)
        # les chiffres de tableau : une seule chasse
        ch = max(E.pose[n][1] for n in jeu.CHIFFRES)
        for n in jeu.CHIFFRES: ox, c = E.pose[n]; E.pose[n + '.tf'] = (ox + (ch - c) / 2, ch)
        self.pose = {n: (round(a), round(b)) for n, (a, b) in E.pose.items()}
        for n in marques: self.pose[n] = (0, 0)
        self.quad = {n: quadratique(s, self.pose[n][0]) for n, s in self.segs.items()}
        self.ordre = ['.notdef', 'space', 'uni00A0'] + sorted(R, key=lambda n: (self.sorte[n] == 'sig', n))
        porteurs = [n for n in R if self.corps[n] == n and n not in marques and n not in jeu.CHASSANTS and n not in espace.CALCUL]
        self.porteurs = porteurs
        self.kern = E.crenage(porteurs)
        self.fea_kern = None

    # ------------------------------------------------ les accents
    def suit(self, y, k): return D[k] * float(plume.derive(y))

    def ancre(self, lettre, k, dessous=False):
        """L'ancre d'une lettre (avant espacement), à la position k. lettre : son nom de dessin."""
        l = lettre.split('.')[0]
        if dessous: return jeu.BAS[l] + self.suit(signes.YB, k), signes.YB
        x, dy = jeu.HAUT[l]
        return x + self.suit(690 if dy > 60 else signes.YM, k), signes.YM + dy

    def pose_accent(self, n, k):
        """De combien déplacer l'accent dessiné en 0 pour le poser sur sa lettre."""
        _, base, m, x, dy, haut = self.R[n]
        if not haut: return (x, dy)
        return (x + self.suit(690 if dy > 60 else signes.YM, k) - self.suit(signes.YM, k), dy)

    # ------------------------------------------------ un master
    def master(self, k):
        gl = {}; la = {}; R = self.R
        pen = TTGlyphPen(None)
        for c in NOTDEF:
            pen.moveTo(c[0]); [pen.lineTo(p) for p in c[1:]]; pen.closePath()
        gl['.notdef'] = pen.glyph(); la['.notdef'] = (500, 60)
        for n in ('space', 'uni00A0'): gl[n] = TTGlyphPen(None).glyph(); la[n] = (espace.MOT, 0)
        for n in self.ordre[3:]:
            r = R[n]; ox, ch = self.pose[n]
            if r[0] == 'compose':
                if r[2] is None: gl[n] = _compose([(r[1], ox - self.pose[r[1]][0], 0)]); la[n] = (ch, 0); continue
                x, y = self.pose_accent(n, k)
                gl[n] = _compose([(r[1], ox - self.pose[r[1]][0], 0), (r[2], ox + x, y)])
            else: gl[n] = _glyphe(self.quad[n], k)
            la[n] = (ch, 0)
        fb = FontBuilder(1000, isTTF=True)
        fb.setupGlyphOrder(self.ordre); fb.setupCharacterMap({0x20: 'space', 0xA0: 'uni00A0', **{c: n for c, n in jeu.CMAP.items() if n in gl}}, uvs=[(c, v, None) for c in jeu.CROIX for v in (0xFE0E, 0xFE0F)]); fb.setupGlyf(gl)
        gt = fb.font['glyf']
        for n in self.ordre:
            g = gt[n]
            if g.numberOfContours: g.recalcBounds(gt); la[n] = (la[n][0], g.xMin)
        fb.setupHorizontalMetrics(la); fb.setupHorizontalHeader(ascent=ASC, descent=DESC)
        fb.setupNameTable(noms('Regular', FAMILLE), mac=False)
        fb.setupOS2(sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0, usWinAscent=ASC, usWinDescent=-DESC, sxHeight=512, sCapHeight=704, usWeightClass=400, achVendID='LFST', fsType=4,
                    fsSelection=(1 << 7) | (1 << 6), version=4, ulCodePageRange1=1, sFamilyClass=0)
        fb.setupPost(italicAngle=0, underlinePosition=-150, underlineThickness=60)
        f = fb.font
        addOpenTypeFeaturesFromString(f, code_fea(self, k))
        f['OS/2'].recalcUnicodeRanges(f); f['OS/2'].recalcCodePageRanges(f); f['OS/2'].recalcAvgCharWidth(f)
        return f


def noms(style, famille):
    ps = f'{PS}-{style.replace(" ", "")}'
    regular = style == 'Regular'
    return {'copyright': '© 2026 LaFleurStudio. All rights reserved.', 'familyName': famille, 'styleName': 'Regular', 'uniqueFontIdentifier': f'{VERSION};LFST;{ps}', 'fullName': famille if not regular else FAMILLE + ' Regular',
            'version': f'Version {VERSION}', 'psName': ps, 'manufacturer': 'LaFleurStudio', 'designer': 'Jonathan Kern', 'vendorURL': 'https://jonlekern.github.io/Fonts/', 'licenseDescription': LICENCE,
            'licenseInfoURL': 'https://github.com/Jonlekern/Fonts/blob/main/krummstab/LICENCE.txt'}


def _finitions(f):
    prep = newTable('prep'); prep.program = ttProgram.Program()
    prep.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); f['prep'] = prep
    gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 15}; f['gasp'] = gasp


def variable(F, sortie):
    ds = DesignSpaceDocument()
    a = AxisDescriptor(); a.tag = 'TORS'; a.name = 'Torsion'; a.minimum, a.default, a.maximum = 0, 0, 100; ds.addAxis(a)
    g = AxisDescriptor(); g.tag = 'wght'; g.name = 'Weight'; g.minimum = g.default = g.maximum = 400; ds.addAxis(g)      # une seule graisse : l'axe dit seulement que c'est la normale
    for k, v in enumerate(CRANS):
        s = SourceDescriptor(); s.font = F.master(k); s.location = {'Torsion': v, 'Weight': 400}; s.name = f'torsion{v}'; ds.addSource(s)
    for style, v, _ in COUPES:
        i = InstanceDescriptor(); i.styleName = style; i.familyName = FAMILLE; i.postScriptFontName = f'{PS}-{style.replace(" ", "")}'; i.location = {'Torsion': v, 'Weight': 400}; ds.addInstance(i)
    vf, _, _ = varLib.build(ds, exclude=['STAT'])
    buildStatTable(vf, [{'tag': 'TORS', 'name': 'Torsion', 'values': [{'value': 0, 'name': 'Regular', 'flags': 2}, {'value': 50, 'name': 'Krumm'}, {'value': 100, 'name': 'Ganz Krumm'}]}, {'tag': 'wght', 'name': 'Weight', 'values': [{'value': 400, 'name': 'Regular', 'flags': 2}]}], elidedFallbackName=2, macNames=False)
    av = newTable('avar'); av.segments = {t: {-1.0: -1.0, 0.0: 0.0, 1.0: 1.0} for t in ('TORS', 'wght')}; vf['avar'] = av
    _finitions(vf); vf['name'].setName(PS, 25, 3, 1, 0x409)
    for d in ('variable', 'woff2', 'ttf'): os.makedirs(os.path.join(sortie, d), exist_ok=True)
    out = os.path.join(sortie, 'variable', f'{PS}[TORS].ttf'); vf.save(out)
    w = TTFont(out); w.flavor = 'woff2'; w.save(os.path.join(sortie, 'woff2', f'{PS}[TORS].woff2'))
    return out


def fixes(sortie, chemin_var):
    """Les trois coupes fixes, tirées de la variable."""
    out = []
    for style, v, fam in COUPES:
        f = instancer.instantiateVariableFont(TTFont(chemin_var), {'TORS': v, 'wght': 400})
        for t in ('STAT', 'avar'):
            if t in f: del f[t]
        n = noms(style, fam); nt = f['name']; nt.names = [r for r in nt.names if r.nameID != 25 and (r.nameID < 256 or r.nameID in _noms_ss(f))]
        for nid, cle in ((1, 'familyName'), (2, 'styleName'), (3, 'uniqueFontIdentifier'), (4, 'fullName'), (6, 'psName')): nt.setName(n[cle], nid, 3, 1, 0x409)
        nt.setName(FAMILLE, 16, 3, 1, 0x409); nt.setName(style, 17, 3, 1, 0x409)          # les trois coupes : une seule famille dans les menus
        p = os.path.join(sortie, 'ttf', n['psName'] + '.ttf'); f.save(p); out.append(p)
        w = TTFont(p); w.flavor = 'woff2'; w.save(os.path.join(sortie, 'woff2', n['psName'] + '.woff2'))
    return out


def _noms_ss(f):
    """Les noms des variantes (ss01…), à garder dans les coupes fixes."""
    return {fr.Feature.FeatureParams.UINameID for fr in f['GSUB'].table.FeatureList.FeatureRecord if getattr(fr.Feature, 'FeatureParams', None) is not None and hasattr(fr.Feature.FeatureParams, 'UINameID')}
