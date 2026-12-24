# Les contrôles d'Époque : jeu de caractères, axes, mêmes points partout.
import os, sys, glob
import pytest
from fontTools.ttLib import TTFont

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
RACINE = os.path.dirname(os.path.dirname(ICI))
VAR = os.path.join(RACINE, 'fonts', 'variable', 'Epoque[VITE,wght].ttf')
FIXES = sorted(glob.glob(os.path.join(RACINE, 'fonts', 'otf', '*.otf')))


def test_quatorze_fixes():
    assert len(FIXES) == 14


def test_axes():
    axes = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in TTFont(VAR)['fvar'].axes}
    assert axes == {'wght': (300, 400, 900), 'VITE': (0, 0, 100)}


@pytest.mark.parametrize('chemin', FIXES + [VAR])
def test_jeu(chemin):
    cmap = TTFont(chemin).getBestCmap()
    voulu = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789éèêëàâçùûüîïôœæÉÈÀÇŒÆßäöüÄÖÜñ.,:;!?«»“”’-–—()&@€£$%§'
    assert not [c for c in voulu if ord(c) not in cmap]


def test_memes_points():
    from glyphes import table, dessine
    for n in table():
        formes = set()
        for poids in (300, 400, 650, 900):
            for vitesse in (0.0, 1.0):
                cs, _ = dessine(n, poids, vitesse)
                formes.add(tuple(tuple(s[0] for s in c) for c in cs))
        assert len(formes) == 1, n


def test_chiffres_chasse_fixe():
    for chemin in FIXES:
        h = TTFont(chemin)['hmtx']
        assert len({h[g][0] for g in ('zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine')}) == 1



def _noir(n, poids):
    """L'encre d'une lettre, rapportée à sa chasse."""
    from glyphes import tous
    p, ch, _ = tous(poids)[n]
    return abs(p.area) / ch


@pytest.mark.parametrize('poids', (300, 500, 900))
def test_pas_de_lettre_fantome(poids):
    """C, E, F, L et c n'ont qu'un fût, à gauche (un filet) : ce sont leurs bras qui portent le noir.
    Aucune ne doit descendre sous la plus légère des autres capitales."""
    h, n = _noir('H', poids), _noir('n', poids)
    for g in 'CEFL':
        assert _noir(g, poids) >= 0.50 * h, (g, poids, round(_noir(g, poids) / h, 2))
    assert _noir('c', poids) >= 0.50 * n, ('c', poids, round(_noir('c', poids) / n, 2))


def test_bras_a_plat():
    """Les bras en coin gardent leur bord extérieur à plat : sur la ligne de base et à la hauteur des capitales."""
    from glyphes import dessine
    for poids in (300, 400, 650, 900):
        for g, haut in (('E', 700), ('F', 700), ('L', None)):
            cs, _ = dessine(g, poids)
            ys = [p[1] for c in cs[:1] for s in c for p in s[1:]]
            assert abs(min(ys)) < 0.01, (g, poids, min(ys))
            if haut:
                assert abs(max(ys) - haut) < 0.01, (g, poids, max(ys))
