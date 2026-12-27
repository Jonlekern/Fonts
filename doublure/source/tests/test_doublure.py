"""Les contrôles de Doublure : python3 -m pytest source/tests  (sur la police fabriquée)"""
import os, sys, itertools
import pytest, uharfbuzz as hb
from fontTools.ttLib import TTFont
from shapely.geometry import LineString
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(ICI)); P = os.path.join(ICI, '..', '..', 'fonts', 'ttf', 'Doublure-Regular.ttf')
import jeu, capitales, chiffres
from formes import plat, F
f = TTFont(P); cm = f.getBestCmap(); hf = hb.Font(hb.Face(hb.Blob.from_file_path(P)))
def compose(t, **k): b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(hf, b, k); return [(f.getGlyphName(i.codepoint), p.x_advance, p.x_offset, p.y_offset) for i, p in zip(b.glyph_infos, b.glyph_positions)]
def test_textes(): assert all(ord(c) in cm for c in "Voilà l’été, où ça ? Größe ŒUVRE œuvre Łódź Đakovo Þór İstanbul « » “ ” 0123456789 & @ § © ® ™ € £ ¥ ½ ¼ ¾ № ‰ † ‡ … – —")
def test_minuscules(): assert all(cm[ord(c)] == cm[ord(c.upper())] for c in 'abcdefghijklmnopqrstuvwxyzàçéîñõøœæþđł') and cm[ord('ß')] == 'uni1E9E'
def test_contours():
    g = f['glyf']; vide = [n for n in f.getGlyphOrder() if g[n].numberOfContours == 0]; assert vide == ['space', 'uni00A0']
    assert all(f['hmtx'][n][0] > 0 for n in f.getGlyphOrder() if jeu_acc(n) is False)
def jeu_acc(n): return n in [jeu.nom(chr(m)) for m in __import__('signes').ACCENTS] or n in ('caron.alt', 'caron.cap')
@pytest.mark.parametrize('c', 'BDEFHIKLPRT14')
def test_filet_droit(c):
    """le filet garde 28 unités du haut en bas d'un fût fendu"""
    g = plat({**capitales.CAPITALES, **{str(i): x for i, x in enumerate(chiffres.CHIFFRES)}}[c]()); x = {'T': 310, '1': 151, '4': 406}.get(c, 151)
    for y in (12, 200, 450, 688):
        l = g.intersection(LineString([(x-60, y), (x+60, y)])); d = sorted(p.bounds for p in getattr(l, 'geoms', [l])); assert len(d) == 2 and abs(d[1][0]-d[0][2]-F) < 1, (c, y)
def test_filet_partout():
    """aucun morceau n'est à moins de 24 du suivant : le filet ne se bouche nulle part"""
    for c, fn in capitales.CAPITALES.items():
        for a, b in itertools.combinations(plat(fn()).geoms, 2): assert a.distance(b) > 24, (c, a.distance(b))
def test_morceaux():
    """pas de miette : le plus petit morceau d'une lettre reste une vraie lame"""
    for c, fn in {**capitales.CAPITALES, **dict(enumerate(chiffres.CHIFFRES))}.items():
        assert min(p.area for p in plat(fn()).geoms) > 9000, c
def test_tableau(): assert len({a for _, a, _, _ in compose('0123456789', tnum=True)}) == 1
def test_crenage(): assert sum(a for _, a, _, _ in compose('AVTALY')) < sum(a for _, a, _, _ in compose('AVTALY', kern=False))
def test_accent_vole(): n, _, x, y = compose('H\u0301')[-1]; assert n == 'acutecomb' and x != 0 and y == jeu.YH
def test_noms(): n = f['name']; assert n.getDebugName(1) == 'Doublure' and 'Open Font License' in n.getDebugName(13) and f['OS/2'].fsType == 0
def test_hauteurs(): o = f['OS/2']; assert o.usWinAscent >= f['head'].yMax and o.usWinDescent >= -f['head'].yMin and o.sTypoAscender == f['hhea'].ascent
