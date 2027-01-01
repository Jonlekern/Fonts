"""Les contrôles de l'herbier : python3 -m pytest source/tests/test_herbier.py  (sur la police fabriquée)"""
import os, re, sys, string
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pytest, uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.svgLib.path import parse_path
from shapely.geometry import Polygon
from shapely.affinity import translate
from shapely.strtree import STRtree
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(ICI)); T = os.path.join(ICI, '..', '..', 'fonts', 'ttf', 'PontissaliaHerbier-Regular.ttf')
import plantes
from formes import plat
F = TTFont(T); HB = hb.Font(hb.Face(hb.Blob.from_file_path(T))); CM = F.getBestCmap(); L = string.ascii_uppercase; Q = F['head'].unitsPerEm/1000; GS = F.getGlyphSet()
toutes = pytest.mark.parametrize('c', list(L))
def contours(c):
    """les contours du fichier, courbes en 8 pas, en unités du dessin"""
    p = DecomposingRecordingPen(GS); GS[c].draw(p); R, s = [], []
    for op, a in p.value:
        if op == 'moveTo': s = [a[0]]
        elif op == 'lineTo': s.append(a[0])
        elif op == 'qCurveTo':
            P = list(a)
            if P[-1] is None: P = P[:-1]; s = [((P[-1][0]+P[0][0])/2, (P[-1][1]+P[0][1])/2)]; P.append(s[0])
            for i in range(len(P)-1):
                b = P[i]; e = P[i+1] if i == len(P)-2 else ((P[i][0]+P[i+1][0])/2, (P[i][1]+P[i+1][1])/2); o = s[-1]
                s += [((1-t)**2*o[0]+2*t*(1-t)*b[0]+t*t*e[0], (1-t)**2*o[1]+2*t*(1-t)*b[1]+t*t*e[1]) for t in (k/8 for k in range(1, 9))]
        else: R.append([(x/Q, y/Q) for x, y in s])
    return R
C = {c: contours(c) for c in L}
def dessin(c): return plat(getattr(plantes, c)(), 30)
def signe(s): return sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(s, s[1:]+s[:1]))/2
def encre(c):
    """la plante telle que le fichier la dessine : les pleins moins les vides"""
    G = None
    for s in sorted(C[c], key=lambda s: -abs(signe(s))): p = Polygon(s).buffer(0); G = p if G is None else G.union(p) if signe(s) < 0 else G.difference(p)
    return G
E = {c: encre(c) for c in L}
@pytest.fixture(scope='module')
def dessins():
    with ProcessPoolExecutor() as ex: return dict(zip(L, ex.map(dessin, L)))
M = {c: list(getattr(E[c], 'geoms', [E[c]])) for c in L}
def avance(t): b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(HB, b); return [p.x_advance/Q for p in b.glyph_positions]

def test_lettres(): assert all(CM[ord(c)] == c == CM[ord(c.lower())] for c in L) and all(CM[ord(a)] == b for a, b in zip('àéîöçñøłßŒÆÉȘẞ', 'AEIOCNOLSOAESS'))
def test_rien_d_autre(): assert set(F.getGlyphOrder()) <= {'.notdef', 'space', 'uni00A0', 'uni202F', 'verre', 'bouteille', *L} and not any(ord(c) in CM for c in '0123456789.,!?×')
def test_emoji():
    """le verre et la bouteille sont dans la police, avec ou sans le signe « en couleur » : le téléphone ne met jamais les siens"""
    for c, n in (('🍷', 'verre'), ('🍾', 'bouteille')):
        for v in ('', '\ufe0e', '\ufe0f'):
            b = hb.Buffer(); b.add_str(c+v); b.guess_segment_properties(); hb.shape(HB, b); assert [F.getGlyphName(i.codepoint) for i in b.glyph_infos] == [n]
        assert F['glyf'][n].yMin == 0 and F['glyf'][n].yMax > 700*Q
def test_page_sans_emoji():
    """sur la page, les deux signes sont des dessins : les seuls caractères sont ceux qu'on copie, invisibles sous leur dessin"""
    t = open(os.path.join(ICI, '..', '..', 'index.html'), encoding='utf-8').read()
    for c, n in (('🍷', 'verre'), ('🍾', 'bouteille')):
        assert t.count(c) == 1 == t.count(f'<b class="copie"><i>{c}\ufe0e</i><svg class="signe"') and t.count(f'<use href="#{n}-700"/>') == 4
        for s, w in (('45', 300), ('55', 400), ('68', 700), ('74', 900)):
            P = TTFont(os.path.join(ICI, '..', '..', 'fonts', 'ttf', f'Pontissalia-{s}.ttf')); k = P['head'].unitsPerEm/1000; g = P['glyf'][n]; m = re.search(rf'<symbol id="{n}-{w}" viewBox="(\S+) -1000 (\S+) 1000"><path d="([^"]+)"', t); q = BoundsPen(None); parse_path(m[3], q); x0 = float(m[1]); b = q.bounds
            assert np.allclose((b[0]-x0, -b[3], b[2]-x0, -b[1], float(m[2])), (g.xMin/k, g.yMin/k, g.xMax/k, g.yMax/k, P['hmtx'][n][0]/k), atol=.6)
def test_toutes_differentes(): assert len({(len(C[c]), round(E[c].area)) for c in L}) == 26
@toutes
def test_debout(c): x0, y0, x1, y1 = E[c].bounds; assert abs(y0) < .3 and 975 < y1 < 1030 and 490 < x1-x0 < 860                # les pieds au sol, toutes à la même hauteur
@toutes
def test_miettes(c): assert min(p.area for p in M[c]) > 100
@toutes
def test_trous(c): assert all(Polygon(t).area > 22 for p in M[c] for t in p.interiors)
@toutes
def test_sens(c): s = [signe(k) for k in C[c]]; assert max(s, key=abs) < 0 and len(s) == sum(1+len(p.interiors) for p in M[c])     # le plein tourne comme les aiguilles, chaque contour sert une fois
@toutes
def test_fidele(c, dessins):
    """le fichier rend le dessin : un dixième d'unité d'écart en moyenne, le long des contours"""
    g = dessins[c]; b = g.bounds; g = translate(g, E[c].bounds[0]-b[0]); assert E[c].symmetric_difference(g).area < .1*g.length
@toutes
def test_blanc_entre_les_brins(c):
    """deux morceaux voisins gardent leur filet de papier"""
    t = STRtree(M[c]); d = [p.distance(M[c][j]) for i, p in enumerate(M[c]) for j in t.query(p.buffer(6)) if j != i]; assert not d or min(d) > 3, min(d)
@toutes
def test_voisines(c):
    """deux plantes côte à côte ne se touchent jamais, et ne s'éloignent pas trop"""
    for a in L: d = E[c].distance(translate(E[a], avance(c+a)[0])); assert 40 < d < 130, (c, a, d)
def test_noms(): n = F['name']; assert n.getDebugName(1) == 'Pontissalia Herbier' and n.getDebugName(2) == 'Regular' and n.getDebugName(6) == 'PontissaliaHerbier-Regular' and 'personal use' in n.getDebugName(13) and F['OS/2'].fsType == 0
def test_ligne(): o, h = F['OS/2'], F['hhea']; p = TTFont(os.path.join(os.path.dirname(T), 'Pontissalia-68.ttf')); assert o.usWinAscent >= F['head'].yMax and o.sTypoAscender == h.ascent and h.ascent-h.descent == p['hhea'].ascent-p['hhea'].descent and p['head'].unitsPerEm == F['head'].unitsPerEm
