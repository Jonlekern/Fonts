# Les contrôles de Flaquard : python3 -m pytest source/tests
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(ICI))
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from shapely.geometry import LinearRing
import remous, fabrique

FONTS = os.path.join(ICI, '..', '..', 'fonts')
VAR = os.path.join(FONTS, 'variable', 'Flaquard[FOND,REMO,slnt].ttf')


def test_axes():
    ax = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in TTFont(VAR)['fvar'].axes}
    assert ax == {'REMO': (35, 35, 100), 'FOND': (0, 100, 100), 'slnt': (-12, 0, 0)}


def test_meme_jeu_qu_overshoot():
    f = TTFont(VAR); src = TTFont(remous.SOURCE)
    assert f.getBestCmap().keys() == src.getBestCmap().keys()
    assert all(f['hmtx'][n][0] == src['hmtx'][n][0] for n in src.getGlyphOrder() if n not in ('.notdef', 'multiply'))          # mêmes chasses : les mots gardent leur longueur


def test_rien_que_des_courbes_souples():
    g = TTFont(VAR)['glyf']
    for n in ('H', 'e', 'bracketleft', 'A.b'):
        assert g[n].numberOfContours > 0 and not any(fl & 1 for fl in g[n].flags)           # tous les points sont hors courbe


def test_aucune_lettre_ne_se_recoupe_remous_a_fond():
    for n, src, v in fabrique.GLYPHES:
        for fond in (0, 1):
            cs = remous.lettre(src, fond, 1.0, v)
            assert all(LinearRing(remous.courbe(p)).is_simple for p in cs), (n, fond)


def test_deux_tirages_qui_alternent():
    f = TTFont(VAR); g = f['glyf']
    assert list(g['E'].coordinates) != list(g['E.b'].coordinates)
    font = hb.Font(hb.Face(open(VAR, 'rb').read())); buf = hb.Buffer(); buf.add_str('EEEE'); buf.guess_segment_properties(); hb.shape(font, buf)
    assert [f.getGlyphOrder()[i.codepoint] for i in buf.glyph_infos] == ['E', 'E.b', 'E', 'E.b']


def test_crenage_d_overshoot():
    def avance(chemin, texte):
        font = hb.Font(hb.Face(open(chemin, 'rb').read())); buf = hb.Buffer(); buf.add_str(texte); buf.guess_segment_properties(); hb.shape(font, buf)
        return [p.x_advance for p in buf.glyph_positions]
    for mot in ('AVATAR', 'Type', 'LTo'):
        assert avance(VAR, mot) == avance(remous.SOURCE, mot)


def test_fixes():
    for nom, pente in (('Regular', 0), ('Italic', -12)):
        f = TTFont(os.path.join(FONTS, 'ttf', f'Flaquard-{nom}.ttf'))
        assert 'fvar' not in f and f['post'].italicAngle == pente and f['name'].getDebugName(1) == 'Flaquard'
