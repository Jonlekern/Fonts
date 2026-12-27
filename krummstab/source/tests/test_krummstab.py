"""Les règles de Krummstab, vérifiées avec HarfBuzz sur les vrais fichiers (construits par build_all.py)."""
import os, itertools
import numpy as np
import pytest
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.recordingPen import DecomposingRecordingPen

ICI = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get('KRUMMSTAB', os.path.normpath(os.path.join(ICI, '..', '..', 'fonts')))
VAR = os.path.join(FONTS, 'variable', 'Krummstab[TORS].ttf')
FIXES = [os.path.join(FONTS, 'ttf', f'Krummstab-{s}.ttf') for s in ('Regular', 'Krumm', 'GanzKrumm')]


def pose(texte, features=None, tors=0, langue=None):
    font = hb.Font(hb.Face(hb.Blob.from_file_path(VAR))); font.set_variations({'TORS': tors})
    buf = hb.Buffer(); buf.add_str(texte); buf.guess_segment_properties()
    if langue: buf.language = langue
    hb.shape(font, buf, features or {})
    return [(font.glyph_to_string(i.codepoint), i.cluster, p.x_advance, p.x_offset, p.y_offset) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


def debut(texte, features=None): return ''.join(texte[c] for n, c, *_ in pose(texte, features) if '.deb' in n)
def noms(texte, features=None, **k): return [n for n, *_ in pose(texte, features, **k)]


@pytest.mark.parametrize('texte,attendu', [
    ('Le matin.', 'L'), ('Il pleut. On reste.', 'IO'), ('Oui ! Non ? Peut-être… Jamais.', 'ONPJ'), ('« Bonjour », dit-il.', 'B'), ('Elle rit, M. Rossier regarde.', 'E'),
    ('C. F. Ramuz écrit.', 'C'), ('Am 1. August feiern wir.', 'A'), ('Das ist z. B. Bern. Dann gehen wir.', 'DD'), ('Mr. Smith is here. He waits.', 'MH'), ('ZÜRICH ET BERNE', 'Z'),
    ('À Genève. Ça va. Été.', 'ÀÇÉ'), ('le McDonald de Jean-Pierre', ''), ('il dit : Oui.', ''), ('il dit « Non ».', ''), ('Österreich. Übung.', 'ÖÜ'),
])
def test_la_lettre_qui_ouvre_la_phrase(texte, attendu): assert debut(texte) == attendu


def test_capitales_sobres_dans_un_mot_en_capitales():
    n = noms('LAFLEURSTUDIO')
    assert n[0] == 'L.deb' and n[1] == 'A.sob' and n[2] == 'F.sob' and not any('.deb' in x for x in n[1:])
    assert noms('la LaFleur')[3:6] == ['L', 'a', 'F']


def test_sans_les_regles():
    assert noms('Le BON', {'calt': False}) == ['L', 'e', 'space', 'B', 'O', 'N']


def test_trema_petit_e_et_points():
    assert noms('ü') == ['udieresis'] and noms('ü', {'ss01': True}) == ['udieresis.tr'] and noms('ü', langue='tr') == ['udieresis.tr'] and noms('ü', langue='de') == ['udieresis']


def test_variantes():
    assert noms('das', {'ss02': True}) == ['d', 'a.ss02', 's'] and noms('ich') == ['i', 'c_h'] and noms('das Moos ist', {'ss03': True}).count('longs') == 1
    assert noms('hasten', {'ss03': True})[2] == 'longs' and noms('la B', {'ss04': True})[-1] == 'B.deb' and noms('la B', {'ss05': True})[-1] == 'B.sob'
    assert len({a for _, _, a, *_ in pose('0123456789', {'tnum': True})}) == 1


@pytest.mark.parametrize('c', '✝✞✟✚✢☦☨☩♰†‡')
def test_les_croix(c):
    f = TTFont(VAR); assert ord(c) in f.getBestCmap()
    if c not in '†‡':
        assert len(noms(c + '\ufe0f')) == 1 and noms(c + '\ufe0f') == noms(c)            # la croix du clavier emoji


def test_le_texte_ne_bouge_pas():
    """La chasse et le crénage ne changent pas quand on tord."""
    t = 'LAFLEURSTUDIO création graphique. Où va la crosse, Jakob ? Zürich 1291'
    assert [x[2] for x in pose(t, tors=0)] == [x[2] for x in pose(t, tors=50)] == [x[2] for x in pose(t, tors=100)]


def test_le_mot_double_accent():
    p = pose('q\u0301'); assert p[1][0] == 'acutecomb' and p[1][2] == 0


# ------------------------------------------------ rien ne se touche
def _bandes(f, pas=8, y0=-300, y1=1000):
    gs = f.getGlyphSet(); nb = (y1 - y0) // pas; out = {}
    for n in f.getGlyphOrder():
        pen = DecomposingRecordingPen(gs); gs[n].draw(pen); G, D = np.full(nb, 1e4), np.full(nb, -1e4); p = None; dep = None
        def seg(pts):
            t = np.linspace(0, 1, 40)[:, None]; q = [np.array(x, float) for x in pts]
            while len(q) > 1: q = [a * (1 - t) + b * t for a, b in zip(q, q[1:])]
            i = ((q[0][:, 1] - y0) // pas).astype(int).clip(0, nb - 1); np.minimum.at(G, i, q[0][:, 0]); np.maximum.at(D, i, q[0][:, 0])
        for op, a in pen.value:
            if op == 'moveTo': p = dep = a[0]
            elif op == 'lineTo': seg([p, a[0]]); p = a[0]
            elif op == 'qCurveTo':
                l = list(a)
                for k in range(len(l) - 1):
                    e = l[-1] if k == len(l) - 2 else ((l[k][0] + l[k+1][0]) / 2, (l[k][1] + l[k+1][1]) / 2); seg([p, l[k], e]); p = e
            elif op == 'closePath': seg([p, dep])
        out[n] = (G, D)
    return out


@pytest.mark.parametrize('chemin', FIXES)
def test_les_paires_ne_se_touchent_pas(chemin):
    f = TTFont(chemin); B = _bandes(f); font = hb.Font(hb.Face(hb.Blob.from_file_path(chemin)))
    mins = 'abcdefghijklmnopqrstuvwxyzßäöüàâçéèêëîïôùûñåøæœ'; caps = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜÀÉÇ'
    paires = [a + b for a, b in itertools.chain(itertools.product(mins, mins), itertools.product(caps, mins), itertools.product(caps, caps), itertools.product('0123456789', repeat=2), itertools.product(mins + caps, '.,!?’)»'), itertools.product('(«„', mins + caps))]
    mal = []
    for p in paires:
        for t in (p, 'a ' + p) if p[0] in caps else (p,):
            buf = hb.Buffer(); buf.add_str(t); buf.guess_segment_properties(); hb.shape(font, buf, {})
            if len(buf.glyph_infos) != len(t): continue
            (i, j), pa = buf.glyph_infos[-2:], buf.glyph_positions[-2]
            d = np.min(B[font.glyph_to_string(j.codepoint)][0] + pa.x_advance - B[font.glyph_to_string(i.codepoint)][1])
            if d < 8: mal.append((t, round(float(d))))
    assert not mal, f'{len(mal)} paires : {mal[:40]}'


@pytest.mark.parametrize('chemin', FIXES)
def test_un_accent_ne_touche_jamais_sa_lettre(chemin):
    from shapely.geometry import MultiPoint
    from shapely import segmentize
    from shapely.geometry import LineString
    from scipy.spatial import cKDTree
    f = TTFont(chemin); gf = f['glyf']; pts = {}
    def serre(n):
        if n not in pts:
            c, fin, _ = gf[n].getCoordinates(gf); out = []; d = 0
            for e in fin: l = [tuple(p) for p in c[d:e+1]]; out.append(np.array(segmentize(LineString(l + l[:1]), 6).coords)); d = e + 1
            pts[n] = np.vstack(out)
        return pts[n]
    mal = []
    for n in f.getGlyphOrder():
        g = gf[n]
        if not g.isComposite() or len(g.components) < 2: continue
        a, b = g.components[:2]; d = cKDTree(serre(a.glyphName) + (a.x, a.y)).query(serre(b.glyphName) + (b.x, b.y))[0].min()
        if d < 14: mal.append((n, round(float(d))))
    assert not mal, mal


def test_le_point_garde_son_air():
    """« Krummstab.zip », « a.b » : le point ne disparaît pas contre la lettre qui suit."""
    seul = pose('.')[0][2]
    assert not [c for c in 'abcdefghijklmnopqrstuvwxyz' if pose('n.' + c)[1][2] < seul]


def test_le_s_de_debut_ne_repousse_pas_la_suite():
    """La crosse du haut du S et ses épines restent au-dessus de la lettre suivante : le blanc entre le ventre du S et elle ne s'ouvre pas."""
    B = _bandes(TTFont(FIXES[0])); y = np.arange(-300, 1000, 8)[:len(B['S.deb'][0])]; z = (y > 20) & (y < 460)
    for c in 'aeioptuhkl':
        s, l = pose('S' + c); assert s[0] == 'S.deb'
        assert np.min((B[l[0]][0] + s[2] - B['S.deb'][1])[z]) < 140, c


def test_les_epines():
    """Chaque crosse de début de phrase porte ses épines, et chaque pointe garde de l'air, à toutes les torsions."""
    import sys; sys.path.insert(0, os.path.join(ICI, '..'))
    import capitales, contour, plume
    from shapely.geometry import Point
    T = [capitales.lettres(q, 'debut') for q in plume.DOSES]; rondes = ('C', 'E', 'G', 'O', 'Q', 'OE', 'Oslash')
    for n in T[0]:
        tr = [list(t[n][0]) for t in T]; ep = [i for i, t in enumerate(tr[0]) if isinstance(t, plume.Epine)]
        assert len(ep) == (4 if n in rondes else 6 if n == 'S' else 8), n
        d = contour.denses(tr)
        for k in range(len(plume.DOSES)):
            sans = contour.encre([x for i, x in enumerate(d) if i not in ep], k)
            for i in ep: assert sans.distance(Point(tr[k][i].pts[8:10].mean(0))) > 30, (n, k)
    assert not any(isinstance(t, plume.Epine) for x in capitales.lettres(0.0).values() for t in x[0])
