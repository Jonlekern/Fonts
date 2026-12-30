"""Les contrôles, sur les huit fontes fabriquées : python3 -m pytest source/tests"""
import json, math, os, sys
import pytest, uharfbuzz as hb
from fontTools.ttLib import TTFont
from shapely.geometry import LineString, Point, Polygon
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(ICI)); TTF = os.path.join(ICI, '..', '..', 'fonts', 'ttf')
import formes, jeu
from fabrique import NOM, SORTES, ECLAIRAGES, UPM, PALETTES, COUCHES, REVIENT, Fonte
from lumiere import ANNEAU, BORD, morceaux
J = jeu.Jeu(); P = json.load(open(os.path.join(ICI, '..', 'places.json')))
F = {(s, e): TTFont(os.path.join(TTF, f'{NOM}{SORTES[s].strip()}-{e}.ttf')) for s in SORTES for e in ECLAIRAGES}
HB = {c: hb.Font(hb.Face(hb.Blob.from_file_path(F[c].reader.file.name))) for c in F}
toutes = pytest.mark.parametrize('c', list(F), ids='-'.join); MAJ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'; LUSTRE = ('encre', 'Lustre')
def compose(c, t, langue=None, **k):
    b = hb.Buffer(); b.add_str(t); b.guess_segment_properties()
    if langue: b.language = langue
    hb.shape(HB[c], b, k); return [(F[c].getGlyphName(i.codepoint), p.x_advance) for i, p in zip(b.glyph_infos, b.glyph_positions)]
def noms(c, t, **k): return [n for n, _ in compose(c, t, **k)]
def base(n): return n.split('.')[0]

@toutes
def test_textes(c): cm = F[c].getBestCmap(); assert all(ord(x) in cm for x in "Voilà l’été, où ça ? Größe ẞ ŒUVRE œuvre Łódź Đakovo Þór İstanbul ılık « » “ ” „ ‚ 0123456789 & @ § ¶ © ® ™ € £ ¥ ¢ µ ½ ¼ ¾ № ‰ † ‡ … – — ■ □ H₂O m² Příliš žluťoučký kůň Āēīōū Ģģ Ķķ Ļļ Ņņ ĽŤĎ ‹›×÷±−")
@toutes
def test_une_ligne_un_cadratin(c): h = F[c]['hhea']; o = F[c]['OS/2']; assert h.ascent-h.descent == UPM == o.sTypoAscender-o.sTypoDescender and h.lineGap == o.sTypoLineGap == 0
@toutes
def test_boites(c):
    """toutes les boîtes ont le même haut et le même bas, et laissent le même air à gauche et à droite"""
    g = F[c]['glyf']; h = F[c]['hmtx']; vus = {n for n in F[c].getGlyphOrder() if base(n) in J.lar and n.split('.')[-1] in (base(n), 'b', 'c')}
    assert {(g[n].yMin, g[n].yMax) for n in vus} == {(-208, 1808)} and all(abs(g[n].xMin-16) <= 1 and abs(h[n][0]-g[n].xMax-16) <= 1 for n in vus), [(n, g[n].xMin, h[n][0]-g[n].xMax) for n in vus if abs(g[n].xMin-16) > 1][:5]
def test_memes_largeurs():
    a = F[LUSTRE]; k = a.getBestCmap()
    for c in F: m = F[c].getBestCmap(); assert m.keys() == k.keys() and all(F[c]['hmtx'][m[u]][0] == a['hmtx'][k[u]][0] for u in k), c
@toutes
def test_chiffres_alignes(c): assert len({a for _, a in compose(c, '0123456789')}) == 1
@pytest.mark.parametrize('s', list(SORTES))
def test_revient(s):
    """une lettre qui revient dans les sept suivantes prend toujours la lumière suivante"""
    c = (s, 'Lustre'); tours = set(F[c].getGlyphOrder())
    for t in ('LAFLEURSTUDIO', 'BALLON', 'ballon', 'Ballon', 'COMMISSION', 'ANANAS', '2000', '1999', 'ÉTÉ', 'ENTRÉE ET CÉLÉRI', *[x*4 for x in MAJ+MAJ.lower()], *[x+'O'*k+x for x in MAJ if x != 'O' for k in range(7)]):
        r = noms(c, t)
        for i, n in enumerate(r):
            p = [m for m in r[max(0, i-7):i] if base(m) == base(n)]
            if p and base(n)+'.c' in tours: assert n not in p[-2:], (t, r)          # trois de suite, trois lumières
    assert [n[-2:] for n in noms(c, 'ANANAS')][::2] == ['A', '.b', '.c'] and [n[-2:] for n in noms(c, 'ananas')][::2] == ['.b', '.c', 'A']
def test_trois_places():
    for x in REVIENT:
        m = [tuple(a) for a in P[jeu.nom(x)]['melange']]; assert len(set(m)) == 3 and min(math.dist(a, b) for a in m for b in m if a != b) > 85, (x, m)
@pytest.mark.parametrize('ecl', [e for e, c in ECLAIRAGES.items() if c])
def test_ombre_vraie(ecl):
    """depuis l'ampoule, on voit en ligne droite chaque tache de lumière ; l'ampoule ne touche ni la lettre ni la boîte"""
    f = Fonte(ecl); f.lueurs()
    for n, a in f.a.items():
        if not a: continue
        s = f.src[n]; L = f.J.forme[s]; B = f.J.boite[s].buffer(-BORD, join_style=2); assert Point(a).distance(B.exterior) > ANNEAU+6 and (L.is_empty or Point(a).distance(L) > ANNEAU+6), (n, a)
        for D in (f.lumiere, f.vive):
            assert D[n].is_valid and B.buffer(.01).contains(D[n]) and D[n].intersection(L).area == 0, n
            for q in morceaux(D[n]): p = q.representative_point(); assert L.is_empty or not LineString([a, p]).intersects(L.buffer(-.5)), (n, a, p)
def test_lettres_entieres():
    """aucune capitale n'est en morceaux"""
    for x in jeu.SIMPLES+'0123456789': n = jeu.nom(x) if not x.isdigit() else jeu.SIGNES[x]; k = len(morceaux(J.forme[n])); assert k == (2 if x == '0' else 1), (x, k)
def test_formes_distinctes():
    """deux signes différents n'ont pas le même dessin"""
    vu = {}
    for n, r in J.rects.items():
        k = (J.lar[n], J.forme[n].wkt, J.air[n]); assert n.startswith('uni25') or k not in vu, (n, vu.get(k)); vu[k] = n
def test_dedans():
    for n, f in J.forme.items():
        if not f.is_empty: b, k = f.bounds, J.boite[n].bounds; assert b[0]-k[0] > 40 and k[2]-b[2] > 40 and b[1]-k[1] > 38 and k[3]-b[3] > 38, (n, b, k)
@pytest.mark.parametrize('e', list(ECLAIRAGES))
def test_couleurs(e):
    f = F['couleur', e]; assert f['COLR'].version == 0 and len(f['CPAL'].palettes) == len(PALETTES) and all(len(p) == len(COUCHES) for p in f['CPAL'].palettes); g = f['glyf']
    for n, l in f['COLR'].ColorLayers.items(): assert all(f['hmtx'][x.name][0] == f['hmtx'][n][0] and g[x.name].numberOfContours for x in l), n
    assert set(f['COLR'].ColorLayers) >= set(f.getBestCmap().values())-{'space', 'uni00A0', 'uni202F'}
@toutes
def test_espaces_fines(c):
    m = dict(compose(c, 'A B')); w = m['space']; assert compose(c, 'A !')[1][1] < w and compose(c, 'A !', kern=False)[1][1] == w and compose(c, '« A')[0][1] < compose(c, '« A', kern=False)[0][1]
    assert compose(c, 'A\u202f!')[1][1] == compose(c, 'A !')[1][1]          # la fine insécable tapée au clavier = l'espace que la fonte resserre toute seule
@toutes
def test_turc(c): assert base(noms(c, 'i', langue='tr')[0]) == base(F[c].getBestCmap()[0x130]) and base(noms(c, 'i')[0]) == 'I' and base(noms(c, 'ı', langue='tr')[0]) == 'I'
@toutes
def test_noms(c):
    n = F[c]['name']; f = NOM+SORTES[c[0]]; assert n.getDebugName(1) == (f if c[1] == 'Lustre' else f+' '+c[1]) and n.getDebugName(2) == 'Regular' and (n.getDebugName(16) or n.getDebugName(1)) == f and n.getDebugName(6) == f.replace(' ', '')+'-'+c[1] and 'personal use' in n.getDebugName(13) and n.getDebugName(9) == 'Jonathan Kern'
@toutes
def test_contours(c):
    """des contours fermés, sans croisement, sans miette"""
    f = F[c]; g = f['glyf']; vides = {n for n in f.getGlyphOrder() if g[n].numberOfContours == 0}; assert vides == {'space', 'uni00A0', 'uni202F'}
    for n in f.getGlyphOrder():
        if n in vides: continue
        co, fin, _ = g[n].getCoordinates(g); d = 0
        for e in fin:
            p = [tuple(x) for x in co[d:e+1]]; d = e+1; q = Polygon(p); assert len(p) >= 3 and abs(q.area) > 200 and q.is_valid, (n, len(p), q.area)
