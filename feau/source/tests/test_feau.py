"""Les contrôles : python3 -m pytest source/tests  (sur les trois graisses et les quatre familles fabriquées)"""
import os, sys
import pytest, uharfbuzz as hb
from fontTools.ttLib import TTFont
from shapely.affinity import translate
from shapely.geometry import Polygon
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(ICI)); TTF = os.path.join(ICI, '..', '..', 'fonts', 'ttf')
import jeu
from fabrique import NOM, SORTES, UPM, TEXTE
from formes import plat, segments
from atelier import GRAISSES
class Jeux(dict):
    """le dessin d'une graisse, fait seulement quand un test le demande"""
    def __missing__(s, g): s[g] = jeu.Jeu(GRAISSES[g][1]); return s[g]
CLES = [(s, k) for s in GRAISSES for k in SORTES]; F = {(s, k): TTFont(os.path.join(TTF, f'{NOM}{SORTES[k].strip()}-{s}.ttf')) for s, k in CLES}; J = Jeux()
HB = {c: hb.Font(hb.Face(hb.Blob.from_file_path(F[c].reader.file.name))) for c in CLES}
graisses = pytest.mark.parametrize('s', list(GRAISSES)); toutes = pytest.mark.parametrize('c', CLES, ids='-'.join); MAJ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def compose(c, t, **k): b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(HB[c], b, k); return [(F[c].getGlyphName(i.codepoint), p.x_advance, p.x_offset, p.y_offset) for i, p in zip(b.glyph_infos, b.glyph_positions)]
def noms(c, t, **k): return [n for n, *_ in compose(c, t, **k)]
def morceaux(g): g = plat(g); return list(getattr(g, 'geoms', [g]))
VU = {}
def ecart(s, t):
    """la distance entre deux encres, telles qu'elles se composent"""
    c = compose((s, 'uni'), t)
    for n in (c[0][0], c[1][0]):
        if (s, n) not in VU: g = plat(J[s].forme[n]); VU[s, n] = translate(g, F[s, 'uni']['hmtx'][n][1]-g.bounds[0])
    return VU[s, c[0][0]].distance(translate(VU[s, c[1][0]], c[0][1]))

@toutes
def test_textes(c): cm = F[c].getBestCmap(); assert all(ord(x) in cm for x in "Voilà l’été, où ça ? Größe ẞ ŒUVRE œuvre Łódź Đakovo Þór İstanbul ılık « » “ ” 0123456789 & @ § © ® ™ € £ ¥ ½ ¼ ¾ № ‰ † ‡ … – — ⚜ ❦ H₂O m²")
@toutes
def test_meme_place(c):
    """les quatre familles se superposent : mêmes caractères, mêmes largeurs, même composition"""
    a, b = F[c], F[c[0], 'uni']; assert a.getBestCmap() == b.getBestCmap() and {n: a['hmtx'][n][0] for n in b.getGlyphOrder()} == {n: x[0] for n, x in b['hmtx'].metrics.items()}
    for t in ('LAFLEURSTUDIO création graphique', 'RARE Qatar AVTALY', '1924 & 2026', 'Ça va ? H₂O', 'R\u0301A'): assert compose(c, t) == compose((c[0], 'uni'), t), t
@graisses
def test_or(s):
    """l'or est aux grandes lettres, aux chiffres, au & et aux ornements ; les minuscules et la ponctuation n'en ont pas"""
    o = J[s].or_; assert all(jeu.nom(c) in o for c in MAJ+'ÆŒÐĐĦØÞŁẞÉÇÀĽĘ&⚜❦') and all(n in o and n+'.calme' not in o for n in jeu.CHI)
    assert not [c for c in MAJ.lower()+'æœðđħøþłßéçà.,;:!?«»()-@€' if jeu.nom(c) in o]
@graisses
def test_couleur(s):
    """la fonte en couleur : le fer prend la couleur du texte, l'or celle de la palette ; une lettre sans or reste une lettre simple"""
    f = F[s, 'couleur']; c = f['COLR'].ColorLayers; assert f['COLR'].version == 0 and set(c) == set(J[s].or_) and len(f['CPAL'].palettes) == 2 and all(len(p) == 1 for p in f['CPAL'].palettes)
    for n, l in c.items(): assert [(x.name, x.colorID) for x in l] == [(n+'.fer', TEXTE), (n+'.or', 0)] and all(f['hmtx'][x.name][0] == f['hmtx'][n][0] and f['glyf'][x.name].numberOfContours for x in l), n
    g = f.getGlyphOrder(); assert g[1] == 'space' and f['glyf']['space'].numberOfContours == 0
@graisses
def test_uni(s):
    """en une couleur, on lit encore l'or : un filet de blanc le détache du fer"""
    for n, d in J[s].or_.items():
        u, o, f = plat(J[s].uni[n]), plat(d), plat(J[s].fer[n]); assert o.difference(u.buffer(.5)).area < 5, n
        r = u.difference(o.buffer(.5)); assert r.is_empty or r.distance(o) > 12, n
        assert u.difference(o.union(f).buffer(.5)).area < 5, n
@toutes
def test_contours(c):
    g = F[c]['glyf']; v = {n for n in F[c].getGlyphOrder() if g[n].numberOfContours == 0}; assert v == ({'space', 'uni00A0'} if c[1] != 'or' else {'space', 'uni00A0'} | {n for n in J[c[0]].forme if n not in J[c[0]].or_})
    assert all(F[c]['hmtx'][n][0] > 0 for n in F[c].getGlyphOrder() if J[c[0]].sorte.get(n) != 'acc')
def test_meme_jeu(): assert len({tuple(F[s, 'uni'].getGlyphOrder()) for s in GRAISSES}) == 1
@graisses
def test_deux_dessins(s):
    for a, b in zip(MAJ+'ÆŒØÞŁÉÇÑ', MAJ.lower()+'æœøþłéçñ'): assert abs(plat(J[s].forme[jeu.nom(a)]).symmetric_difference(plat(J[s].forme[jeu.nom(b)])).area) > 900, a
    for c in MAJ+MAJ.lower(): b = J[s].forme[jeu.nom(c)].bounds; assert 1398 < b[3] < 1402 and -2 < b[1] < 2, (c, b)
@graisses
def test_un_seul_fer(s):
    """une minuscule et un chiffre calme tiennent en une seule pièce de fer"""
    for n in [jeu.nom(c) for c in MAJ.lower()+'æœðđħøþłß']+[n+'.calme' for n in jeu.CHI]+['a.d', 'a.g', 'a.gd', 'r.d']: assert len(morceaux(J[s].fer[n])) == 1, n
@graisses
def test_miettes(s):
    for D in (J[s].fer, J[s].or_, J[s].uni):
        for n, g in D.items(): assert min(p.area for p in morceaux(g)) > 250, (n, min(p.area for p in morceaux(g)))
@graisses
def test_vides(s):
    """aucun blanc trop petit pour se lire dans une lettre calme"""
    for n in [jeu.nom(c) for c in MAJ.lower()]+[n+'.calme' for n in jeu.CHI]: assert all(Polygon(t).area > 900 for p in morceaux(J[s].fer[n]) for t in p.interiors), n
@graisses
def test_epaisseur(s): b = J[s].fer['i'].bounds; assert abs(b[2]-b[0]-GRAISSES[s][1]*jeu.ECH) < .01 and all(F[s, k]['OS/2'].usWeightClass == GRAISSES[s][0] for k in SORTES)
@graisses
def test_encres(s):
    """deux lettres voisines ne se touchent jamais, dorées, calmes ou mêlées"""
    for a in MAJ+MAJ.lower():
        for b in MAJ+MAJ.lower():
            if a.islower() and b.isupper(): continue
            assert ecart(s, a+b) > 44, (a, b, ecart(s, a+b))
@graisses
def test_encres_chiffres(s):
    for a in '0123456789':
        for b in '0123456789': assert ecart(s, a+b) > 44, (a, b)
    for t in ('e₃', '₃C', 'H₂', '₂O', 'm²'): assert ecart(s, t) > 70, t
@graisses
def test_pieds(s):
    """deux crosses de pied face à face : l'une se fait droite, toute seule ; sinon rien ne change"""
    c = (s, 'couleur'); q = {'RA': 'R.d A', 'AA': 'A.d A', 'LA': 'L A.g', 'QA': 'Q A.g', 'LAA': 'L A.gd A', 'RAA': 'R.d A.d A', 'la': 'l a.g', 'ra': 'r.d a', 'La': 'L a.g', 'RÀ': 'R.d Agrave', 'LÀ': 'L Agrave.g', 'AJ': 'A.d J', 'ŘA': 'Rcaron.d A', 'RE': 'R E', 'AB': 'A B', 'EA': 'E A', 'R': 'R', 'A': 'A'}
    for t, r in q.items(): assert ' '.join(noms(c, t)) == r, (t, noms(c, t))
    assert noms(c, 'RA', ss01=True) == ['r.d', 'a'] and noms(c, 'RA', calt=False) == ['R', 'A'] and noms(c, 'R\u0301A')[0] == 'Racute.d'
@graisses
def test_sans_or(s): c = (s, 'couleur'); assert noms(c, 'FERÉ ẞ', ss01=True) == noms(c, 'feré ß') and all(n.endswith('.calme') for n in noms(c, '0123456789&', ss01=True)) and all(n.endswith('.calme.tf') for n in noms(c, '0123456789', ss01=True, tnum=True))
@graisses
def test_tableau(s): assert len({a for k in ({}, {'ss01': True}) for _, a, *_ in compose((s, 'uni'), '0123456789', tnum=True, **k)}) == 1
@graisses
def test_crenage(s): assert sum(a for _, a, *_ in compose((s, 'uni'), 'LTLYTAVA')) < sum(a for _, a, *_ in compose((s, 'uni'), 'LTLYTAVA', kern=False))
@graisses
def test_accent_vole(s):
    for t in ('H\u0301', 'h\u0301'): n, _, x, y = compose((s, 'fer'), t)[-1]; assert n == 'acutecomb' and x != 0 and y == round(jeu.YH)
@toutes
def test_noms(c):
    n = F[c]['name']; f = NOM+SORTES[c[1]]; assert (n.getDebugName(16) or n.getDebugName(1)) == f and (n.getDebugName(17) or n.getDebugName(2)) == c[0] and 'personal use' in n.getDebugName(13) and n.getDebugName(6) == f.replace(' ', '')+'-'+c[0]
    g = c[0] == 'Bold'; assert F[c]['OS/2'].fsType == 0 and (F[c]['head'].macStyle & 1) == g and bool(F[c]['OS/2'].fsSelection & 32) == g and F[c]['head'].unitsPerEm == UPM
def test_lignes():
    assert len({(f['hhea'].ascent, f['hhea'].descent, f['OS/2'].sTypoAscender, f['OS/2'].sTypoDescender) for f in F.values()}) == 1
    for f in F.values(): assert f['OS/2'].usWinAscent >= f['head'].yMax and f['OS/2'].usWinDescent >= -f['head'].yMin and f['hhea'].ascent >= f['head'].yMax
@graisses
def test_crochets_soudes(s):
    for c in 'ÇŞçşĮįŲųĄąĘę': assert len(morceaux(J[s].fer[jeu.nom(c)])) == len(morceaux(J[s].fer[jeu.nom({'Ç':'C','Ş':'S','ç':'c','ş':'s','Į':'I','į':'i','Ų':'U','ų':'u','Ą':'A','ą':'a','Ę':'E','ę':'e'}[c])])), c
@graisses
def test_marches(s):
    """aucun petit zigzag dans un contour : pas de trait minuscule entre deux autres"""
    import math
    for D in (J[s].fer, J[s].or_):
        for n, g in D.items():
            if n in J[s].compo or n.endswith('.tf'): continue
            for k in segments(g):
                a = None
                for v, p in k:
                    if v == 'lineTo' and a: assert not 1.6 < math.dist(a, p[0]) < 5, (n, a, p)
                    if p: a = p[-1]
