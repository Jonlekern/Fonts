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


# Le noir que chaque lettre doit porter au moins : les capitales en part du H, les minuscules en part du n,
# les chiffres en part du 0. Sans mention, le plancher commun.
PLANCHER = 0.50
PLANCHERS = {'C': 0.62, 'E': 0.65, 'F': 0.58, 'G': 0.65, 'S': 0.68, 'c': 0.55, 'h': 0.80, 'two': 0.62, 'five': 0.62}


@pytest.mark.parametrize('poids', (300, 500, 900))
def test_pas_de_lettre_fantome(poids):
    """Aucune lettre n'est faite que de filets. Celles qui n'ont pas de fût à droite (C, E, F, G, L, S, c, 2, 5)
    portent leur noir au bout de leurs bras."""
    from glyphes import nom, NOMS_CHIFFRES
    for lettres, ref in (('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'H'), ('abcdefghijklmnopqrstuvwxyz', 'n'), (NOMS_CHIFFRES, 'zero')):
        r = _noir(ref, poids)
        for g in lettres:
            g = nom(g)
            part = _noir(g, poids) / r
            assert part >= PLANCHERS.get(g, PLANCHER), (g, poids, round(part, 2))


# Les bras libres vers la droite : (glyphe, hauteur de la lettre, côté du bras).
BRAS = [('C', 700, 'haut'), ('C', 700, 'bas'), ('E', 700, 'haut'), ('E', 700, 'bas'), ('F', 700, 'haut'), ('G', 700, 'haut'),
        ('L', 700, 'bas'), ('S', 700, 'haut'), ('Z', 700, 'bas'), ('two', 700, 'bas'), ('five', 700, 'haut'),
        ('c', 480, 'haut'), ('c', 480, 'bas'), ('e', 480, 'bas'), ('r', 480, 'haut'), ('s', 480, 'haut'), ('z', 480, 'bas')]


@pytest.mark.parametrize('poids', (500, 900))
def test_les_bras_finissent_en_coin(poids):
    """Un bras qui finit libre vers la droite y porte du noir : près de son bout, il est bien plus épais qu'un filet."""
    from glyphes import corps
    from formes import coupe
    from mesures import mesures
    filet = mesures(poids)['barre']
    for g, h, cote in BRAS:
        p = corps(poids)[g][0]                                   # le corps de la lettre, sans sa signature
        bord = coupe(p, -500, h - 4, 3000, h + 14) if cote == 'haut' else coupe(p, -500, -14, 3000, 4)
        bout = bord.bounds[2]                                    # là où finit le bras
        y0, y1 = (h * 0.7, h + 20) if cote == 'haut' else (-20, h * 0.3)
        epais = abs(coupe(p, bout - 64, y0, bout - 56, y1).area) / 8
        assert epais >= 1.8 * filet, (g, cote, poids, round(epais / filet, 2))


def test_bras_a_plat():
    """Les bras en coin gardent leur bord extérieur à plat : sur la ligne de base et à la hauteur de la lettre
    (les rondes dépassent de 10, comme partout)."""
    from glyphes import dessine
    plats = (('E', 0, 700), ('F', 0, 700), ('L', 0, None), ('Z', 0, 700), ('z', 0, 480), ('two', 0, None), ('five', None, 700),
             ('C', -10, 710), ('G', None, 710), ('S', None, 710), ('c', -10, 490), ('s', None, 490))
    for poids in (300, 400, 650, 900):
        for g, bas, haut in plats:
            cs, _ = dessine(g, poids)
            ys = [p[1] for c in cs[:1] for s in c for p in s[1:]]
            if bas is not None:
                assert abs(min(ys) - bas) < 0.01, (g, poids, min(ys))
            if haut is not None:
                assert abs(max(ys) - haut) < 0.01, (g, poids, max(ys))
