"""Les contrôles de Toteninsel : python3 -m pytest source/tests  (sur les cinq graisses fabriquées)"""
import os, sys
import numpy as np, pytest, uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(ICI)); TTF = os.path.join(ICI, '..', '..', 'fonts', 'ttf')
import jeu
from formes import plat
from lettres import GRAISSES
P = {s: os.path.join(TTF, f'Toteninsel-{s}.ttf') for s in GRAISSES}; F = {s: TTFont(p) for s, p in P.items()}; J = {s: jeu.Jeu(T) for s, (_, T) in GRAISSES.items()}
HB = {s: hb.Font(hb.Face(hb.Blob.from_file_path(p))) for s, p in P.items()}
tous = pytest.mark.parametrize('s', list(GRAISSES))
def compose(s, t, **k): b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(HB[s], b, k); return [(F[s].getGlyphName(i.codepoint), p.x_advance, p.x_offset, p.y_offset) for i, p in zip(b.glyph_infos, b.glyph_positions)]
def morceaux(g): g = plat(g); return list(getattr(g, 'geoms', [g]))

@tous
def test_textes(s): cm = F[s].getBestCmap(); assert all(ord(c) in cm for c in "Voilà l’été, où ça ? Größe ŒUVRE œuvre Łódź Đakovo Þór İstanbul « » “ ” 0123456789 & @ § © ® ™ € £ ¥ ½ ¼ ¾ № ‰ † ‡ … – —")
@tous
def test_minuscules(s): cm = F[s].getBestCmap(); assert all(cm[ord(c)] == cm[ord(c.upper())] for c in 'abcdefghijklmnopqrstuvwxyzàçéîñõøœæþđł') and cm[ord('ß')] == 'uni1E9E'
@tous
def test_contours(s):
    g = F[s]['glyf']; vide = [n for n in F[s].getGlyphOrder() if g[n].numberOfContours == 0]; assert vide == ['space', 'uni00A0']
    assert all(F[s]['hmtx'][n][0] > 0 for n in F[s].getGlyphOrder() if n not in J[s].sorte or J[s].sorte[n] != 'acc')
def test_meme_jeu(): a = [F[s].getGlyphOrder() for s in GRAISSES]; assert all(set(x) == set(a[0]) for x in a) and len({tuple(sorted(F[s].getBestCmap().items())) for s in GRAISSES}) == 1
@tous
def test_miettes(s):
    """pas de miette ni de dent : chaque morceau d'une lettre, d'un chiffre ou d'un signe est un vrai bout de ruban"""
    T = GRAISSES[s][1]
    for n, g in J[s].forme.items(): assert min(p.area for p in morceaux(g)) > min(.45*T*T, 2600), n
@tous
def test_fente(s):
    """la fente ne se bouche nulle part, dans aucune lettre ni aucun chiffre"""
    T = GRAISSES[s][1]; G = 15+.11*T
    for n, g in J[s].forme.items():
        if J[s].sorte[n] not in ('cap', 'chi'): continue
        m = morceaux(g)
        for i, a in enumerate(m):
            for b in m[i+1:]: assert a.distance(b) > .9*G, (n, a.distance(b))
@tous
def test_trous(s):
    """aucun contre-poinçon minuscule"""
    for n, g in J[s].forme.items():
        for p in morceaux(g):
            for t in p.interiors: assert Polygon(t).area > 300, (n, Polygon(t).area)
@tous
def test_epaisseur(s):
    """la hampe du I fait l'épaisseur annoncée"""
    b = J[s].forme['I'].bounds; assert abs(b[2]-b[0]-GRAISSES[s][1]) < .01 and F[s]['OS/2'].usWeightClass == GRAISSES[s][0]
def test_ordre(): e = [GRAISSES[s][1] for s in GRAISSES]; assert e == sorted(e) and [GRAISSES[s][0] for s in GRAISSES] == [100, 300, 400, 700, 900]
@tous
def test_tableau(s): assert len({a for _, a, _, _ in compose(s, '0123456789', tnum=True)}) == 1
@tous
def test_crenage(s): assert sum(a for _, a, _, _ in compose(s, 'AVTALY')) < sum(a for _, a, _, _ in compose(s, 'AVTALY', kern=False))
@tous
def test_encres(s):
    """deux lettres voisines ne se touchent jamais"""
    from shapely.affinity import translate
    f = F[s]; lettres = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'; gs = f.getGlyphSet(); d = {}
    for c in lettres: d[c] = translate(plat(J[s].forme[c]), f['hmtx'][c][1]-plat(J[s].forme[c]).bounds[0])
    for a in lettres:
        for b in lettres: av = compose(s, a+b)[0][1]; assert d[a].distance(translate(d[b], av)) > 30, (a, b)
@tous
def test_accent_vole(s): n, _, x, y = compose(s, 'H\u0301')[-1]; assert n == 'acutecomb' and x != 0 and y == jeu.YH
@tous
def test_noms(s):
    n = F[s]['name']; assert (n.getDebugName(16) or n.getDebugName(1)) == 'Toteninsel' and (n.getDebugName(17) or n.getDebugName(2)) == s and 'personal use' in n.getDebugName(13) and F[s]['OS/2'].fsType == 0
    assert (F[s]['head'].macStyle & 1) == (s == 'Bold') and bool(F[s]['OS/2'].fsSelection & 32) == (s == 'Bold')
@tous
def test_hauteurs(s): o = F[s]['OS/2']; assert o.usWinAscent >= F[s]['head'].yMax and o.usWinDescent >= -F[s]['head'].yMin and o.sTypoAscender == F[s]['hhea'].ascent
def test_lignes(): assert len({(F[s]['hhea'].ascent, F[s]['hhea'].descent, F[s]['OS/2'].usWinAscent, F[s]['OS/2'].usWinDescent) for s in GRAISSES}) == 1
