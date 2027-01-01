"""Les contrôles de Pontissalia : python3 -m pytest source/tests  (sur les quatre graisses fabriquées)"""
import os, sys
import pytest, uharfbuzz as hb
from fontTools.ttLib import TTFont
from shapely.geometry import Polygon
from shapely.affinity import translate
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(ICI)); TTF = os.path.join(ICI, '..', '..', 'fonts', 'ttf')
import jeu
from formes import plat, boite, et, K
from lettres import GRAISSES
P = {s: os.path.join(TTF, f'Pontissalia-{s}.ttf') for s in GRAISSES}; F = {s: TTFont(p) for s, p in P.items()}; J = {s: jeu.Jeu(T) for s, (_, T) in GRAISSES.items()}
HB = {s: hb.Font(hb.Face(hb.Blob.from_file_path(p))) for s, p in P.items()}
tous = pytest.mark.parametrize('s', list(GRAISSES))
def compose(s, t, **k): b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(HB[s], b, k); return [(F[s].getGlyphName(i.codepoint), p.x_advance, p.x_offset, p.y_offset) for i, p in zip(b.glyph_infos, b.glyph_positions)]
def morceaux(g): g = plat(g); return list(getattr(g, 'geoms', [g]))
Q = F['68']['head'].unitsPerEm/1000                                             # la grille du fichier, plus fine que celle du dessin
SEULES = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒØÐĐĦŁÞẞ'

@tous
def test_textes(s): cm = F[s].getBestCmap(); assert all(ord(c) in cm for c in "Voilà l’été, où ça ? Größe ŒUVRE œuvre Łódź Đakovo Þór İstanbul « » “ ” 0123456789 & @ § © ® ™ € £ ¥ ½ ¼ ¾ № ‰ † ‡ … – —🍷🍾")
@tous
def test_minuscules(s): cm = F[s].getBestCmap(); assert all(cm[ord(c)] == cm[ord(c.upper())] for c in 'abcdefghijklmnopqrstuvwxyzàçéîñõøœæþđł') and cm[ord('ß')] == 'uni1E9E'
@tous
def test_emoji(s):
    """le verre et la bouteille, avec ou sans le signe « en couleur » que les téléphones ajoutent"""
    for c, n in (('🍷', 'verre'), ('🍾', 'bouteille')):
        for v in ('', '\ufe0e', '\ufe0f'): assert [g for g, *_ in compose(s, c+v)] == [n]
    v, b = J[s].forme['verre'].bounds, J[s].forme['bouteille'].bounds; assert b[3] > v[3] > 700 and abs(v[1]) < 1 and abs(b[1]) < 1
@tous
def test_arobase(s):
    """le A perce le rond en haut et en bas, et le rond reste ouvert en bas à droite"""
    g = J[s].forme['at']; b = g.bounds; assert b[3] > 760 and b[1] < -60; d = et(g, boite(600, 40, 660, 180)).bounds; assert d is None or d[2]-d[0] < 1
@tous
def test_contours(s):
    g = F[s]['glyf']; assert [n for n in F[s].getGlyphOrder() if g[n].numberOfContours == 0 and n != 'uni202F'] == ['space', 'uni00A0']      # uni202F : ajoutée par outils/endless_nameless.py
    assert all(F[s]['hmtx'][n][0] > 0 for n in F[s].getGlyphOrder() if n not in J[s].sorte or J[s].sorte[n] != 'acc')
def test_meme_jeu(): a = [F[s].getGlyphOrder() for s in GRAISSES]; assert all(set(x) == set(a[0]) for x in a) and len({tuple(sorted(F[s].getBestCmap().items())) for s in GRAISSES}) == 1
@tous
def test_un_morceau(s):
    """chaque lettre, chaque chiffre est d'un seul tenant : pas de miette"""
    for c in SEULES: assert len(morceaux(J[s].forme[jeu.nom(c)])) == 1, c
    for c in jeu.CHIFFRES: assert len(morceaux(J[s].forme[c])) == 1, c
@tous
def test_miettes(s):
    for n, g in J[s].forme.items(): assert min(p.area for p in morceaux(g)) > 500, (n, min(p.area for p in morceaux(g)))
@tous
def test_trous(s):
    """aucun contre-poinçon minuscule"""
    for n, g in J[s].forme.items():
        for p in morceaux(g):
            for t in p.interiors: assert Polygon(t).area > 300, (n, Polygon(t).area)
@tous
def test_nombre_de_trous(s):
    """la fente compte pour un trou : A, O, Q en ont deux, B deux, H un seul (la fente)"""
    T = lambda c: sum(len(p.interiors) for p in morceaux(J[s].forme[jeu.nom(c)])); assert {c: T(c) for c in 'ABDHOPQREFLZ48'.replace('4', '').replace('8', '')} == dict(A=2, B=2, D=1, H=1, O=2, P=1, Q=2, R=1, E=0, F=0, L=0, Z=0)
    U = lambda n: sum(len(p.interiors) for p in morceaux(J[s].forme[n])); assert [U(n) for n in jeu.CHIFFRES] == [1, 0, 0, 0, 2, 0, 1, 0, 2, 1]
@tous
def test_lourd_en_bas(s):
    """la règle : le fût est plus large au sol qu'en haut, et le fût de gauche plus gras que celui de droite"""
    w = lambda c, y, a=-200, b=900: (lambda q: q[2]-q[0])(et(J[s].forme[c], boite(a, y, b, y+2)).bounds)
    assert w('I', 2) > 1.5*w('I', 690); m = J[s].forme['H'].bounds[2]/2; assert w('H', 300, -200, m) > w('H', 300, m, 900)
def test_ordre(): e = [GRAISSES[s][1].a for s in GRAISSES]; assert e == sorted(e) and [GRAISSES[s][0] for s in GRAISSES] == [300, 400, 700, 900] and all(F[s]['OS/2'].usWeightClass == GRAISSES[s][0] for s in GRAISSES)
@tous
def test_tableau(s): assert len({a for x in '0123456789' for y in '0123456789' for _, a, _, _ in compose(s, x+y, tnum=True)}) == 1
@tous
def test_crenage(s): assert sum(a for _, a, _, _ in compose(s, 'AVTALY')) < sum(a for _, a, _, _ in compose(s, 'AVTALY', kern=False))
@tous
def test_encres(s):
    """deux signes voisins ne se touchent jamais"""
    f = F[s]; lettres = SEULES+'0123456789.,:;!?’‘“”-&ÄÏÇĄĘŤĽ'; cm = f.getBestCmap(); d = {}
    for c in lettres: n = cm[ord(c)]; g = plat(J[s].forme[n]); d[c] = translate(g, f['hmtx'][n][1]/Q-g.bounds[0])
    for a in lettres:
        for b in lettres: av = compose(s, a+b)[0][1]/Q; z = d[a].distance(translate(d[b], av)); assert z > 20, (a, b, z)
@tous
def test_accent_vole(s): n, _, x, y = compose(s, 'H\u0301')[-1]; assert n == 'acutecomb' and x != 0 and abs(y-jeu.YH*Q) < 1
@tous
def test_noms(s):
    n = F[s]['name']; assert n.getDebugName(16) == 'Pontissalia' and n.getDebugName(17) == s and n.getDebugName(1) == f'Pontissalia {s}' and 'personal use' in n.getDebugName(13) and F[s]['OS/2'].fsType == 0
@tous
def test_hauteurs(s): o = F[s]['OS/2']; assert o.usWinAscent >= F[s]['head'].yMax and o.usWinDescent >= -F[s]['head'].yMin and o.sTypoAscender == F[s]['hhea'].ascent
def test_lignes(): assert len({(F[s]['hhea'].ascent, F[s]['hhea'].descent, F[s]['OS/2'].usWinAscent, F[s]['OS/2'].usWinDescent) for s in GRAISSES}) == 1
