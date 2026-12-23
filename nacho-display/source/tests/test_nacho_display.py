import os, glob
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VAR = os.path.join(RACINE, 'fonts', 'variable', 'NachoDisplay[DANS,GRIF,HAUT,TREM,slnt].ttf')
FIXES = sorted(glob.glob(os.path.join(RACINE, 'fonts', 'ttf', '*.ttf')))


def test_axes():
    axes = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in TTFont(VAR)['fvar'].axes}
    assert axes == {'slnt': (-12, 0, 0), 'HAUT': (-100, 0, 40), 'TREM': (0, 0, 100), 'DANS': (0, 0, 100), 'GRIF': (0, 0, 100)}


def test_que_des_droites():
    """Pas une courbe : tous les points sont sur le contour."""
    glyf = TTFont(VAR)['glyf']
    for n in glyf.keys():
        g = glyf[n]
        if g.numberOfContours > 0:
            assert all(f & 1 for f in g.flags), n


def test_minuscules_differentes():
    f = TTFont(VAR); cmap = f.getBestCmap(); glyf = f['glyf']
    for c in 'abcdefghijklmnopqrstuvwxyz':
        assert cmap[ord(c)] != cmap[ord(c.upper())]
        assert list(glyf[cmap[ord(c)]].coordinates) != list(glyf[cmap[ord(c.upper())]].coordinates)


def test_curseurs_gardent_la_largeur():
    a = TTFont(VAR)['hmtx']
    for axe, v in (('TREM', 100), ('DANS', 100), ('GRIF', 100), ('HAUT', -100), ('slnt', -12)):
        b = instantiateVariableFont(TTFont(VAR), {axe: v})['hmtx']
        assert all(a[g][0] == b[g][0] for g in ('A', 'O', 'S', 'M', 'a')), axe


def test_chiffres_alignes():
    f = TTFont(VAR); cmap = f.getBestCmap()
    assert len({f['hmtx'][cmap[ord(c)]][0] for c in '0123456789'}) == 1


def test_diablotins_et_fixes():
    assert len(FIXES) == 2
    for chemin in FIXES + [VAR]:
        cmap = TTFont(chemin).getBestCmap()
        assert ord('{') in cmap and ord('}') in cmap and ord('é') in cmap


def test_regle_de_la_danse():
    """Dans un mot, on alterne les deux versions de chaque lettre. Un espace ou un chiffre remet à zéro."""
    import uharfbuzz as hb
    data = open(VAR, 'rb').read(); font = hb.Font(hb.Face(data)); ordre = TTFont(VAR).getGlyphOrder()
    def noms(texte):
        buf = hb.Buffer(); buf.add_str(texte); buf.guess_segment_properties(); hb.shape(font, buf)
        return [ordre[i.codepoint] for i in buf.glyph_infos]
    assert noms('MANCHO') == ['M', 'A.bas', 'N', 'C.bas', 'H', 'O.bas']
    assert noms('NA CH')[:2] == ['N', 'A.bas'] and noms('NA CH')[3:] == ['C', 'H.bas']
    assert noms('A1B') == ['A', 'one', 'B']
    glyf = TTFont(VAR)['glyf']
    assert glyf['H'].yMax == 714 and glyf['A.bas'].yMax == 682          # la place exacte de l'enseigne
    for n in 'EILRST':                                                  # les deux versions n'ont ni le même pied ni la même hauteur
        assert (glyf[n].yMin, glyf[n].yMax) != (glyf[n + '.bas'].yMin, glyf[n + '.bas'].yMax)
