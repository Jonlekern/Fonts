"""Les règles d'Échoppe, vérifiées avec HarfBuzz sur les vrais fichiers (construits par build_all.py)."""
import os, sys, itertools
import numpy as np
import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen

ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, '..')); sys.dont_write_bytecode = True
FONTS = os.environ.get('ECHOPPE', os.path.normpath(os.path.join(ICI, '..', '..', 'fonts')))
FICHIERS = [os.path.join(FONTS, 'ttf', f + '-Regular.ttf') for f in ('Echoppe', 'EchoppeCouleur')]
CAPS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
_F = {}


def pose(texte, features=None, chemin=FICHIERS[0]):
    f = _F.setdefault(chemin, hb.Font(hb.Face(hb.Blob.from_file_path(chemin)))); buf = hb.Buffer(); buf.add_str(texte); buf.guess_segment_properties(); hb.shape(f, buf, features or {})
    return [(f.glyph_to_string(i.codepoint), p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


def noms(texte, features=None): return [n for n, *_ in pose(texte, features)]


# ------------------------------------------------ les outils
def test_les_outils_alternent():
    n = noms('LAFLEURSTUDIO'); assert n[0] == 'L' and n[3] == 'L.t2' and n[5] == 'U' and n[9] == 'U.t2'
    assert noms('ANANAS') == ['A', 'N', 'A.t2', 'N.t2', 'A', 'S'] and noms('LL') == ['L', 'L.t2'] and noms('L et L') == ['L', 'space', 'e', 't', 'space', 'L.t2']


@pytest.mark.parametrize('c', CAPS)
def test_chaque_capitale_a_deux_outils(c): assert noms(c + c) == [c, c + '.t2'] and noms(c * 3)[2] == c


def test_les_lettres_accentuees_suivent_la_meme_alternance():
    assert noms('ÉE') == ['Eacute', 'E.t2'] and noms('EÉ') == ['E', 'Eacute.t2'] and noms('ÆA') == ['AE', 'A.t2']
    assert noms('ÂA') == ['Acircumflex', 'A']                          # le compas gênerait l'accent : Â a déjà le second outil


def test_la_portee():
    assert noms('AiiiiiA')[-1] == 'A.t2' and noms('AiiiiiiA')[-1] == 'A'


def test_variantes():
    assert noms('LÉL', {'ss01': True}) == ['L.ss01', 'Eacute.ss01', 'L.ss01'] and noms('LL', {'ss02': True}) == ['L.t2', 'L'] and noms('LL', {'calt': False}) == ['L', 'L']
    assert noms('zéžz', {'ss04': True}) == ['z.ss04', 'eacute', 'zcaron.ss04', 'z.ss04'] and noms('Haus Wasser', {'ss03': True}).count('longs') == 2 and noms('das', {'ss03': True})[-1] == 's'
    assert len({a for _, a, *_ in pose('0123456789', {'tnum': True})}) == 1 and len({a for _, a, *_ in pose('+−×÷=<>', {'kern': False})}) == 1


def test_accents_combinants():
    assert noms('i\u0304\u0301')[0] in ('imacron', 'dotlessi')
    p = pose('q\u0301'); assert p[1][0] == 'acutecomb' and p[1][1] == 0 and p[1][3] == 0


def test_le_blanc_entre_la_lettre_et_son_outil():
    """Le même papier partout : 19 unités entre une capitale et son outil, au moins 26 entre l'outil et un accent."""
    import jeu
    J = jeu.Jeu()
    for n in J.lettre:
        if J.outil[n] is None: continue
        b = J.L[J.accent[n.split('.')[0]][0]] if n.split('.')[0] in J.accent else J.lettre[n]
        assert 18.2 < b.distance(J.outil[n]) < 20, n
        if n.split('.')[0] in J.accent: assert J.accent[n.split('.')[0]][1].distance(J.outil[n]) > 25.9, n


# ------------------------------------------------ les contours
def test_contours_propres():
    """Que des droites, pas de croisement, pas d'arête minuscule."""
    from shapely.geometry import Polygon
    f = TTFont(FICHIERS[0]); g = f['glyf']
    for n in f.getGlyphOrder():
        if g[n].numberOfContours <= 0: continue
        c, fins, flags = g[n].getCoordinates(g); assert all(x & 1 for x in flags), n; d = 0
        for e in fins:
            q = np.array(c[d:e + 1]); d = e + 1; assert Polygon(q).is_valid, n; assert np.hypot(*(q - np.roll(q, 1, 0)).T).min() >= 4.9, n


def test_la_couleur():
    f = TTFont(FICHIERS[1]); co = f['COLR'].ColorLayers; caps = [n for n in f.getGlyphOrder() if n + '.outil' in f.getGlyphOrder()]
    assert len(caps) > 100 and all([(l.name, l.colorID) for l in co[n]] == [(n + '.lettre', 0xFFFF), (n + '.outil', 0)] for n in caps) and len(f['CPAL'].palettes) == 2
    a = TTFont(FICHIERS[0]); assert all(a['hmtx'][n] == f['hmtx'][n] for n in a.getGlyphOrder())


# ------------------------------------------------ rien ne se touche
def _bandes(f, pas=8, y0=-300, y1=1010):
    gs = f.getGlyphSet(); nb = (y1 - y0) // pas; out = {}
    for n in f.getGlyphOrder():
        pen = DecomposingRecordingPen(gs); gs[n].draw(pen); G, D = np.full(nb, 1e4), np.full(nb, -1e4); p = dep = None
        def seg(a, b):
            t = np.linspace(0, 1, 60); x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; i = ((y - y0) // pas).astype(int).clip(0, nb - 1); np.minimum.at(G, i, x); np.maximum.at(D, i, x)
        for op, a in pen.value:
            if op == 'moveTo': p = dep = a[0]
            elif op == 'lineTo': seg(p, a[0]); p = a[0]
            elif op == 'closePath': seg(p, dep)
        out[n] = (G, D)
    return out


MINS = 'abcdefghijklmnopqrstuvwxyzßäöüàâçéèêëîïôùûñåøæœžčšłđħðþ'; HAUTES = CAPS + 'ÄÖÜÀÉÇÂÎÅØÆŒŽŁĐÞ'


@pytest.mark.parametrize('nom,paires,mini', [
    ('minuscules', list(itertools.product(MINS, MINS)), 16), ('capitale et minuscule', list(itertools.product(HAUTES, MINS)), 16), ('minuscule et capitale', list(itertools.product(MINS, HAUTES)), 16),
    ('capitales', list(itertools.product(HAUTES, HAUTES)), 16), ('chiffres', list(itertools.product('0123456789', repeat=2)), 16),
    ('ponctuation', list(itertools.product(MINS + HAUTES + '0123456789', '.,;:!?’”)»-…')) + list(itertools.product('(«„“‘’-', MINS + HAUTES + '0123456789')), 14)])
def test_les_paires_ne_se_touchent_pas(nom, paires, mini):
    B = _F.setdefault('bandes', None) or _bandes(TTFont(FICHIERS[0])); _F['bandes'] = B; mal = []
    for a, b in paires:
        for t in ((a + b, a + b + b) if b in CAPS else (a + b,)):
            p = pose(t); (n, av, *_), (m, *_) = p[-2:]; d = float(np.min(B[m][0] + av - B[n][1]))
            if d < mini: mal.append((t, round(d)))
    assert not mal, f'{len(mal)} paires : {mal[:40]}'


def test_les_mots_se_separent():
    """Aucune lettre ne mange l'espace qui la précède ou qui la suit."""
    B = _F.get('bandes') or _bandes(TTFont(FICHIERS[0])); mal = []
    for a, b in itertools.product(MINS + HAUTES, repeat=2):
        p = pose(a + ' ' + b); d = float(np.nanmin([B[p[2][0]][0].min()])) + p[0][1] + p[1][1] - float(B[p[0][0]][1].max())
        if d < 150: mal.append((a + ' ' + b, round(d)))
    assert not mal, mal[:40]
