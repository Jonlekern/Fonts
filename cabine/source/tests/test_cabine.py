# Les contrôles de Cabine : jeu de caractères, axes, mêmes points partout, chiffres de chasse fixe.
import os, sys, glob
import pytest
from fontTools.ttLib import TTFont

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
RACINE = os.path.dirname(os.path.dirname(ICI))
VAR = os.path.join(RACINE, 'fonts', 'variable', 'Cabine[HAUT,slnt].ttf')
FIXES = sorted(glob.glob(os.path.join(RACINE, 'fonts', 'ttf', '*.ttf')))


def test_deux_fixes():
    assert [os.path.basename(f) for f in FIXES] == ['Cabine-Italic.ttf', 'Cabine-Regular.ttf']


def test_axes():
    axes = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in TTFont(VAR)['fvar'].axes}
    assert axes == {'slnt': (-14, 0, 0), 'HAUT': (-100, 0, 40)}


@pytest.mark.parametrize('chemin', FIXES + [VAR])
def test_jeu(chemin):
    cmap = TTFont(chemin).getBestCmap()
    voulu = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789éèêëàâçùûüîïôœæÉÈÀÇŒÆßäöüÄÖÜñ.,:;!?«»“”’-–—()&@€£$%§'
    assert not [c for c in voulu if ord(c) not in cmap]


def test_minuscules_comme_capitales():
    cmap = TTFont(VAR).getBestCmap()
    assert all(cmap[ord(c)] == cmap[ord(c.upper())] for c in 'abcdefghijklmnopqrstuvwxyzéàç')


def test_chiffres_chasse_fixe():
    h = TTFont(VAR)['hmtx']
    assert len({h[g][0] for g in ('zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine')}) == 1


def test_hauteur_garde_la_largeur():
    from fontTools.varLib.instancer import instantiateVariableFont
    a = TTFont(VAR)['hmtx']; b = instantiateVariableFont(TTFont(VAR), {'slnt': 0, 'HAUT': -100})['hmtx']
    assert all(a[g][0] == b[g][0] for g in ('A', 'O', 'S', 'M'))
