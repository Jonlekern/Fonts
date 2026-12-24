# Les contrôles de Alti Dante : python3 -m pytest source/tests
# On contrôle les fichiers de fonts/ttf : la fonte en couleur et ses plaques doivent rester la même fonte.
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(ICI))
sys.dont_write_bytecode = True
import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
import jeu, six, plaques, fabrique

CLE = 'altidante'
NOM = six.FAMILLE[CLE]
PS = NOM.replace(' ', '')
P = plaques.TOUTES[CLE]
COUCHES = list(P.COUCHES)                                    # du dessous au dessus
TTF = os.path.join(ICI, '..', '..', 'fonts', 'ttf')
WOFF2 = os.path.join(ICI, '..', '..', 'fonts', 'woff2')
COULEUR = os.path.join(TTF, PS + '-Regular.ttf')
PLAQUE = {c: os.path.join(TTF, '%s%s-Regular.ttf' % (PS, fabrique.NOMS_COUCHES[c])) for c in COUCHES}
TOUTES = [COULEUR] + list(PLAQUE.values())
BOUTS = ('plaque.debut', 'plaque.fin')


def ecrit(chemin, texte, traits=None):
    """Les glyphes et les avances d'un texte composé avec la fonte."""
    f = TTFont(chemin, lazy=True)
    font = hb.Font(hb.Face(open(chemin, 'rb').read())); buf = hb.Buffer(); buf.add_str(texte); buf.guess_segment_properties()
    hb.shape(font, buf, traits or {})
    ordre = f.getGlyphOrder()
    return [ordre[i.codepoint] for i in buf.glyph_infos], [p.x_advance for p in buf.glyph_positions]


def dessin(police, nom):
    stylo = DecomposingRecordingPen(police.getGlyphSet()); police.getGlyphSet()[nom].draw(stylo)
    return stylo.value


def test_les_fichiers():
    for chemin in TOUTES:
        assert os.path.exists(chemin), chemin
        assert os.path.exists(os.path.join(WOFF2, os.path.basename(chemin)[:-4] + '.woff2')), chemin


@pytest.mark.parametrize('chemin', TOUTES)
def test_le_jeu(chemin):
    f = TTFont(chemin)
    assert f.getBestCmap() == jeu.CMAP                       # tout le jeu, dans chaque fichier
    assert not [n for n in jeu.GLYPHES if plaques.a_tirages(n) and n + '.t2' not in f.getGlyphOrder()]     # deux tirages par lettre


def test_les_noms():
    f = TTFont(COULEUR)['name']
    assert f.getDebugName(1) == NOM and f.getDebugName(6) == PS + '-Regular'
    for c, chemin in PLAQUE.items():
        n = TTFont(chemin)['name']
        assert n.getDebugName(1) == '%s %s' % (NOM, fabrique.NOMS_COUCHES[c])
        assert n.getDebugName(16) == NOM and n.getDebugName(17) == fabrique.NOMS_COUCHES[c]


def test_les_plaques_ont_les_memes_chasses():
    couleur = TTFont(COULEUR)
    for chemin in PLAQUE.values():
        f = TTFont(chemin)
        for nom in couleur.getBestCmap().values():
            assert f['hmtx'][nom][0] == couleur['hmtx'][nom][0], (chemin, nom)
        for cle in ('hhea', 'OS/2'):
            a, b = f[cle], couleur[cle]
            assert (getattr(a, 'ascent', 0), getattr(a, 'descent', 0)) == (getattr(b, 'ascent', 0), getattr(b, 'descent', 0))
        assert (f['OS/2'].sTypoAscender, f['OS/2'].sTypoDescender, f['OS/2'].usWinAscent, f['OS/2'].usWinDescent) == (
            couleur['OS/2'].sTypoAscender, couleur['OS/2'].sTypoDescender, couleur['OS/2'].usWinAscent, couleur['OS/2'].usWinDescent)


@pytest.mark.parametrize('texte', ['LAFLEURSTUDIO création graphique', 'AVATAR Type LTo', 'ÉÈÀÇ éèàç ÄÖÜ äöü ß', '1111 2026 (0) « ? »', 'ANANAS aaaa'])
def test_les_plaques_composent_pareil(texte):
    # mêmes glyphes, mêmes avances : empilées, les plaques tombent pile l'une sur l'autre
    voulu = ecrit(COULEUR, texte)
    for chemin in PLAQUE.values():
        assert ecrit(chemin, texte) == voulu, chemin


def test_la_couleur_empile_les_plaques():
    # chaque couche de la fonte en couleur est le glyphe de la plaque, au trait près
    couleur = TTFont(COULEUR)
    seules = {c: TTFont(chemin) for c, chemin in PLAQUE.items()}
    couches = couleur['COLR'].ColorLayers
    for nom in couleur.getBestCmap().values():
        vues = {l.name.rsplit('.', 1)[1]: l for l in couches.get(nom, [])}
        assert list(vues) == [c for c in COUCHES if c in vues]                          # du dessous au dessus
        for c in COUCHES:
            trace = dessin(seules[c], nom)
            if c in vues:
                assert vues[c].colorID == P.ENCRES[c]
                assert dessin(couleur, vues[c].name) == trace, (nom, c)
            else:
                assert not trace, (nom, c)                                              # pas d'encre sur cette plaque


def test_les_encres():
    cpal = TTFont(COULEUR)['CPAL']
    hexa = lambda c: '#%02x%02x%02x' % (c.red, c.green, c.blue)
    assert [hexa(c) for c in cpal.palettes[0]] == list(P.PALETTE)
    assert len(cpal.palettes) == (2 if P.SOMBRE else 1)
    assert plaques.TEXTE in P.ENCRES.values()                # une plaque suit la couleur du texte
    assert P.DEC[0] < 0 < P.DEC[1]                           # la plaque rouge est décalée vers le haut, à gauche


def test_deux_tirages_qui_alternent():
    lettres = lambda texte: [g for g in ecrit(COULEUR, texte)[0] if g not in BOUTS]
    assert lettres('EEEE') == ['E', 'E.t2', 'E', 'E.t2']
    assert lettres('LAFLEURSTUDIO') == ['L', 'A', 'F', 'L.t2', 'E', 'U', 'R', 'S', 'T', 'U.t2', 'D', 'I', 'O']
    assert lettres('ANANAS') == ['A', 'N', 'A.t2', 'N.t2', 'A', 'S']
    assert lettres('1111') == ['one', 'one.t2', 'one', 'one.t2']
    for c in COUCHES:
        f = TTFont(PLAQUE[c])
        if dessin(f, 'E'):
            assert dessin(f, 'E') != dessin(f, 'E.t2'), c


def test_petites_capitales():
    f = TTFont(COULEUR)
    assert f['OS/2'].sCapHeight == round(100 * P.ECH) and f['OS/2'].sxHeight < f['OS/2'].sCapHeight
    for a, b in zip('abcdefghijklmnopqrstuvwxyz', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
        assert 0 < f['hmtx'][a][0] < f['hmtx'][b][0], a


def test_le_crenage():
    f = TTFont(COULEUR)
    assert 'kern' in {r.FeatureTag for r in f['GPOS'].table.FeatureList.FeatureRecord}
    sans = lambda mot: ecrit(COULEUR, mot, {'kern': False, 'calt': False})[1]
    avec = lambda mot: ecrit(COULEUR, mot, {'calt': False})[1]
    assert [m for m in ('AV', 'LT', 'To', 'Aa', 'aA', 'r.') if avec(m) != sans(m)]


def test_la_ligne_contient_tout():
    for chemin in TOUTES:
        f = TTFont(chemin); g = f['glyf']
        haut = max(g[n].yMax for n in f.getGlyphOrder() if g[n].numberOfContours)
        bas = min(g[n].yMin for n in f.getGlyphOrder() if g[n].numberOfContours)
        assert f['OS/2'].usWinAscent >= haut and f['OS/2'].usWinDescent >= -bas, chemin
        assert f['hhea'].ascent >= haut - 10, chemin


@pytest.mark.skipif(CLE != 'waggis', reason='la plaque de Waggis')
def test_les_bouts_de_plaque():
    sans_tirage = lambda gs: [g.replace('.t2', '') for g in gs]
    assert sans_tirage(ecrit(COULEUR, 'AB CD')[0]) == ['plaque.debut', 'A', 'B', 'plaque.fin', 'space', 'plaque.debut', 'C', 'D', 'plaque.fin']
    assert sans_tirage(ecrit(COULEUR, 'AB CD', {'ss01': True})[0]) == ['plaque.debut', 'A', 'B', 'space.ss01', 'C', 'D', 'plaque.fin']
    assert sans_tirage(ecrit(COULEUR, 'É')[0]) == ['plaque.debut', 'Eacute', 'plaque.fin']


@pytest.mark.skipif(CLE != 'globi', reason='la coquille de Globi')
def test_la_coquille():
    assert ecrit(COULEUR, 'OO')[0] == ['O', 'O.t2']
    assert ecrit(COULEUR, 'Oo', {'ss01': True})[0] == ['O.ss01', 'o.ss01']
