"""Les contrôles d'une graisse, sur les deux familles fabriquées : MASSWERK=Veit python3 -m pytest source/tests  (Wenzel si on ne dit rien)"""
import math, os, sys
import pytest, uharfbuzz as hb
from fontTools.ttLib import TTFont
from shapely.affinity import translate
from shapely.geometry import Polygon
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(ICI)); TTF = os.path.join(ICI, '..', '..', 'fonts', 'ttf')
import jeu
from fabrique import NOM, SORTES, UPM, GRILLE, TEXTE
from graisses import GRAISSE, GRAISSES, CLASSE, T, TB
from formes import plat
F = {k: TTFont(os.path.join(TTF, f'{NOM}{SORTES[k].strip()}-{GRAISSE}.ttf')) for k in SORTES}; J = jeu.Jeu(); K = GRILLE/UPM      # K : combien d'unités de fonte pour une unité de dessin
HB = {c: hb.Font(hb.Face(hb.Blob.from_file_path(F[c].reader.file.name))) for c in F}
toutes = pytest.mark.parametrize('c', list(SORTES)); MAJ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'; MIN = MAJ.lower()
def compose(c, t, **k): b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(HB[c], b, k); return [(F[c].getGlyphName(i.codepoint), p.x_advance, p.x_offset, p.y_offset) for i, p in zip(b.glyph_infos, b.glyph_positions)]
def noms(c, t, **k): return [n for n, *_ in compose(c, t, **k)]
def morceaux(g): g = plat(g); return list(getattr(g, 'geoms', [g]))
VU = {}
def ecart(t):
    """la distance entre deux encres, telles qu'elles se composent, en unités de dessin"""
    c = compose('pierre', t)
    for n in (c[0][0], c[1][0]):
        if n not in VU: g = J.forme[n]; VU[n] = translate(g, F['pierre']['hmtx'][n][1]/K-g.bounds[0])
    return VU[c[0][0]].distance(translate(VU[c[1][0]], c[0][1]/K))

@toutes
def test_textes(c): cm = F[c].getBestCmap(); assert all(ord(x) in cm for x in "Voilà l’été, où ça ? Größe ẞ ŒUVRE œuvre Łódź Đakovo Þór İstanbul ılık « » “ ” 0123456789 & @ § ¶ © ® ™ € £ ¥ ¢ µ ½ ¼ ¾ № ‰ † ‡ … – — ⚜ ✿ ✠ ❖ H₂O m² Příliš žluťoučký kůň Āēīōū Ģģ Ķķ Ļļ Ņņ")
def test_meme_place():
    """les deux familles se superposent : mêmes caractères, mêmes largeurs, même composition"""
    a, b = F['vitrail'], F['pierre']; assert a.getBestCmap() == b.getBestCmap() and all(a['hmtx'][n] == b['hmtx'][n] for n in b.getGlyphOrder())
    for t in ('LAFLEURSTUDIO création graphique', 'AVATAR Wolf Týr', '1924 & 2026', 'Ça va ? H₂O', 'R\u0301A'): assert compose('vitrail', t) == compose('pierre', t), t
def test_vitrail():
    """la fonte en couleur : le verre dessous, la pierre dessus, dans la couleur du texte"""
    f = F['vitrail']; c = f['COLR'].ColorLayers; assert f['COLR'].version == 0 and set(c) == set(J.verre) and len(f['CPAL'].palettes) == 2 and all(len(p) == 1 for p in f['CPAL'].palettes)
    for n, l in c.items(): assert [(x.name, x.colorID) for x in l] == [(n+'.verre', 0), (n+'.pierre', TEXTE)] and all(f['hmtx'][x.name][0] == f['hmtx'][n][0] and f['glyf'][x.name].numberOfContours for x in l), n
    assert all(jeu.nom(x) in J.verre for x in 'ABDOPRabdeghnopq0689&ŒæœÂéàöñ')
def test_verre_dedans():
    """le verre ne dépasse jamais de la lettre, et il se glisse sous la pierre : pas de fente entre les deux"""
    from shapely.ops import unary_union
    for n, v in J.verre.items():
        v, p = plat(v), J.forme[n]; x0, y0, x1, y1 = p.bounds; a, b, c, d = v.bounds; assert a > x0-1 and b > y0-1 and c < x1+1 and d < y1+1, n
@toutes
def test_contours(c):
    g = F[c]['glyf']; assert {n for n in F[c].getGlyphOrder() if g[n].numberOfContours == 0} == {'space', 'uni00A0'} and F[c].getGlyphOrder()[1] == 'space'
    assert all(F[c]['hmtx'][n][0] > 0 for n in F[c].getGlyphOrder() if J.sorte.get(n) != 'acc')
def test_hauteurs():
    """tout s'aligne ; les pointes et les fleurons des grasses dépassent d'un rien de plus"""
    g = max(0, T-124)*.1
    for x in MAJ: b = J.forme[jeu.nom(x)].bounds; assert 1398 < b[3] < 1640+g and b[1] > (-200 if x == 'Q' else -50-g), (x, b)
    for x in 'acemnorsuvwxz': b = J.forme[x].bounds; assert 898 < b[3] < 942+g and b[1] > -42-g, (x, b)
def test_miettes():
    for D in (J.pierre, J.verre):
        for n, g in D.items(): assert min(abs(c.area) for c in g.contours) > 120 and min(p.area for p in morceaux(g) if p.area > 1) > 180, n        # moins d'une unité : l'arrondi du calcul, pas un morceau
        for n, g in D.items(): assert all(Polygon(t).area > 120 for p in morceaux(g) for t in p.interiors), (n, min(Polygon(t).area for p in morceaux(g) for t in p.interiors))
def test_encres():
    """deux lettres voisines ne se touchent jamais"""
    for a in MAJ+MIN:
        for b in MAJ+MIN:
            if a.islower() and b.isupper(): continue
            assert ecart(a+b) > 52, (a, b, ecart(a+b))
def test_encres_chiffres():
    for a in '0123456789':
        for b in '0123456789': assert ecart(a+b) > 52, (a, b)
    for t in ('e₃', '₃C', 'H₂', '₂O', 'm²', '1.', '7,', 'f’', '’A', 'T.', 'V,', '(j', 'g)', 'f)', '(A', '«A', '¿Q'): assert ecart(t) > 44, (t, ecart(t))
def test_encres_accents():
    for t in ('Tä', 'Vî', 'fï', 'fî', 'Tö', 'Wü', 'Yé', 'ďa', 'ťa', 'ľu', 'Ľu', 'Fî', 'îl', 'dï', 'ïf', 'KÖ', 'ÎÏ', 'ïî', 'gj', 'jj', 'gg', 'ąj', 'ęj', 'Qj', 'çg'): assert ecart(t) > 36, (t, ecart(t))
def test_crenage(): assert sum(a for _, a, *_ in compose('pierre', 'LTLYTAVA')) < sum(a for _, a, *_ in compose('pierre', 'LTLYTAVA', kern=False))
@toutes
def test_tableau(c): assert len({a for _, a, *_ in compose(c, '0123456789', tnum=True)}) == 1
@toutes
def test_sans_fleurons(c): assert noms(c, 'AHIYB', ss01=True) == ['A.nu', 'H.nu', 'I.nu', 'Y.nu', 'B'] and noms(c, 'AHIYB') == list('AHIYB')
@toutes
def test_accent_vole(c):
    n, _, x, y = compose(c, 'x\u0301')[-1]; assert n == 'acutecomb' and x != 0 and abs(y-jeu.YX*K) < 1
    n, _, x, y = compose(c, 'B\u0301')[-1]; assert n == 'acutecomb' and x != 0 and abs(y-jeu.YH*K) < 1
    assert noms(c, 'i\u030C')[0] in ('dotlessi', 'uni01D0') and noms(c, 'i\u0328\u0301')[0] == 'dotlessi' and noms(c, 'A\u0302\u0301')[0] == 'Acircumflex' and noms(c, 'ij') == ['i', 'j'] and noms(c, 'H\u0302')[0] == 'H.nu'
@toutes
def test_noms(c):
    n = F[c]['name']; f = NOM+SORTES[c]; g = f if GRAISSE == 'Wenzel' else f+' '+GRAISSE
    assert n.getDebugName(1) == g and n.getDebugName(2) == 'Regular' and (n.getDebugName(16) or n.getDebugName(1)) == f and n.getDebugName(6) == f.replace(' ', '')+'-'+GRAISSE and 'personal use' in n.getDebugName(13)
    assert GRAISSE in n.getDebugName(4) and F[c]['OS/2'].usWeightClass == CLASSE and F[c]['OS/2'].fsType == 0 and F[c]['head'].unitsPerEm == GRILLE
@toutes
def test_six_graisses(c):
    """les six se tiennent : mêmes caractères, mêmes lignes, et chacune plus épaisse que la précédente"""
    from fontTools.pens.areaPen import AreaPen
    S = [TTFont(os.path.join(TTF, f'{NOM}{SORTES[c].strip()}-{g}.ttf')) for g in GRAISSES]; k = [f['OS/2'].usWeightClass for f in S]
    assert k == sorted(set(k)) and len({tuple(sorted(f.getBestCmap().items())) for f in S}) == 1 and len({(f['hhea'].ascent, f['hhea'].descent, f['OS/2'].sTypoLineGap, f['OS/2'].sCapHeight, f['OS/2'].sxHeight) for f in S}) == 1
    if c == 'pierre':
        for x in 'ABCDEFGHIKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789':
            a = []
            for f in S: s = f.getGlyphSet(); p = AreaPen(s); s[f.getBestCmap()[ord(x)]].draw(p); a.append(abs(p.value))
            assert a == sorted(a), (x, a)
def test_lignes():
    assert len({(f['hhea'].ascent, f['hhea'].descent, f['OS/2'].sTypoAscender, f['OS/2'].sTypoDescender) for f in F.values()}) == 1
    for f in F.values(): assert f['OS/2'].usWinAscent >= f['head'].yMax and f['OS/2'].usWinDescent >= -f['head'].yMin and f['hhea'].ascent >= f['head'].yMax
def test_crochets_soudes():
    for a, b in zip('ÇŞçşĮįŲųĄąĘę', 'CScsIiUuAaEe'): assert len(morceaux(J.pierre[jeu.nom(a)])) <= len(morceaux(J.pierre[jeu.nom(b)])), a
def test_marches():
    """aucun petit zigzag dans un contour : pas de trait minuscule entre deux autres"""
    from fontTools.pens.recordingPen import RecordingPen
    mal = []; f = F['vitrail']; s = f.getGlyphSet()
    for n in f.getGlyphOrder():
        if f['glyf'][n].isComposite(): continue
        p = RecordingPen(); s[n].draw(p); a = d = None
        for v, q in p.value:
            if v == 'moveTo': a = d = q[0]
            elif v == 'closePath':
                if 0 < math.dist(a, d) < 5*K: mal.append((n, a, d))
            else:
                if v == 'lineTo' and math.dist(a, q[0]) < 5*K: mal.append((n, a, q[0]))
                a = q[-1]
    assert not mal, mal
def test_fidele():
    """la fonte dit la même chose que le dessin : seul l'arrondi à l'unité les sépare (et les trous d'épingle, rebouchés)"""
    from fontTools.pens.areaPen import AreaPen
    s = F['pierre'].getGlyphSet()
    for n in J.pierre: p = AreaPen(s); s[n].draw(p); a = J.forme[n].area; assert abs(abs(p.value)/K**2-a) < .4*J.forme[n].length+130, (n, p.value, a)
