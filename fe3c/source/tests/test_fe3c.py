"""Les contrôles de Fe3C : python3 -m pytest source/tests  (sur les trois graisses fabriquées, avec et sans rivets)"""
import math, os, sys
import pytest, uharfbuzz as hb
from fontTools.ttLib import TTFont
from shapely.affinity import translate
from shapely.geometry import Polygon
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(ICI)); TTF = os.path.join(ICI, '..', '..', 'fonts', 'ttf')
import jeu
from fabrique import FIN, FAMILLES
from formes import plat, segments
from lettres import GRAISSES as FERS
GRAISSES = {(s if r else 'Lisse '+s): FERS[s] for r in (True, False) for s in FERS}; RIVES, LISSES = list(FERS), ['Lisse '+s for s in FERS]
P = {s: os.path.join(TTF, ('Fe3CLisse-' if s in LISSES else 'Fe3C-')+s.split()[-1]+'.ttf') for s in GRAISSES}; F = {s: TTFont(p) for s, p in P.items()}; J = {s: jeu.Jeu(T, s in RIVES) for s, (_, T) in GRAISSES.items()}
HB = {s: hb.Font(hb.Face(hb.Blob.from_file_path(p))) for s, p in P.items()}
tous, rives, lisses = (pytest.mark.parametrize('s', list(l)) for l in (GRAISSES, RIVES, LISSES)); MAJ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def compose(s, t, **k): b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(HB[s], b, k); return [(F[s].getGlyphName(i.codepoint), p.x_advance/FIN, p.x_offset/FIN, p.y_offset/FIN) for i, p in zip(b.glyph_infos, b.glyph_positions)]
def morceaux(g): g = plat(g); return list(getattr(g, 'geoms', [g]))

def ecart(s, t, d):
    """la distance entre deux encres, telles qu'elles se composent"""
    c = compose(s, t)
    for n in (c[0][0], c[1][0]):
        if n not in d: g = plat(J[s].forme[n]); d[n] = translate(g, F[s]['hmtx'][n][1]/FIN-g.bounds[0])
    return d[c[0][0]].distance(translate(d[c[1][0]], c[0][1]))

@tous
def test_textes(s): cm = F[s].getBestCmap(); assert all(ord(c) in cm for c in "Voilà l’été, où ça ? Größe ẞ ŒUVRE œuvre Łódź Đakovo Þór İstanbul ılık « » “ ” 0123456789 Fe₃C & @ § © ® ™ € £ ¥ ½ ¼ ¾ № ‰ † ‡ … – —")
@tous
def test_deux_dessins(s):
    """une majuscule et sa minuscule ont chacune leur dessin, à la même hauteur"""
    cm = F[s].getBestCmap()
    for a, b in zip(MAJ+'ÆŒØÞŁÉÇÑ', MAJ.lower()+'æœøþłéçñ'): assert cm[ord(a)] != cm[ord(b)] and abs(plat(J[s].forme[cm[ord(a)]]).symmetric_difference(plat(J[s].forme[cm[ord(b)]])).area) > 2000, a
    for c in MAJ.lower(): b = J[s].forme[c].bounds; assert 698 < b[3] < 706 and -30 < b[1] < 2, c
@tous
def test_contours(s):
    g = F[s]['glyf']; assert [n for n in F[s].getGlyphOrder() if g[n].numberOfContours == 0] == ['space', 'uni00A0']
    assert all(F[s]['hmtx'][n][0] > 0 for n in F[s].getGlyphOrder() if J[s].sorte.get(n) != 'acc')
def test_meme_jeu(): a = [F[s].getGlyphOrder() for s in GRAISSES]; assert all(set(x) == set(a[0]) for x in a) and len({tuple(sorted(F[s].getBestCmap().items())) for s in GRAISSES}) == 1
@tous
def test_un_seul_fer(s):
    """chaque lettre et chaque chiffre tient en une seule pièce, comme une vraie grille"""
    for c in J[s].LETTRES: assert len(morceaux(J[s].forme[jeu.nom(c)])) == 1, c
    for c in jeu.CHIFFRES: assert len(morceaux(J[s].forme[c])) == 1, c
@tous
def test_miettes(s):
    for n, g in J[s].forme.items(): assert min(p.area for p in morceaux(g)) > 1200, n
@rives
def test_rivets(s):
    """les rivets sont de vrais trous, et aucun autre vide n'est plus petit qu'eux"""
    r = 11.5+.12*(GRAISSES[s][1]-54); a = math.pi*r*r
    for n, k in dict(A=4, B=3, D=2, E=4, F=3, H=6, O=8, X=1, a=4, h=4, e=3).items(): t = [Polygon(i).area for i in morceaux(J[s].forme[n])[0].interiors]; assert sum(abs(x-a) < .06*a for x in t) == k, (n, t)
    for n, g in J[s].forme.items():
        if J[s].sorte[n] in ('cap', 'chi'): assert all(Polygon(t).area > .9*a for p in morceaux(g) for t in p.interiors), n
@lisses
def test_sans_rivets(s):
    """la version lisse : plus aucun trou de rivet, et sinon exactement la même lettre"""
    v = s.split()[1]; a = math.pi*(11.5+.12*(GRAISSES[s][1]-54))**2; f, g = F[s], F[v]
    assert f.getGlyphOrder() == g.getGlyphOrder() and f.getBestCmap() == g.getBestCmap()
    for n, h in J[s].forme.items():
        d = plat(h).difference(plat(J[v].forme[n]).buffer(.05)); assert plat(J[v].forme[n]).difference(plat(h).buffer(.05)).area < 1, n
        assert all(abs(p.area-a) < .08*a for p in getattr(d, 'geoms', [d]) if p.area > 5) if not d.is_empty else True, n
        assert not [t for p in morceaux(h) for t in p.interiors if abs(Polygon(t).area-a) < .06*a], n
@lisses
def test_meme_place(s):
    """on passe d'une version à l'autre sans que le texte bouge"""
    v = s.split()[1]; assert {n: x[0] for n, x in F[s]['hmtx'].metrics.items()} == {n: x[0] for n, x in F[v]['hmtx'].metrics.items()}
    for t in ('GRAPHIQUE CARACTÈRES', 'Undervelier', 'LAFLEURSTUDIO création', 'Fe₃C H₂O 6,67 %', 'AVTALY 1966'): assert compose(s, t) == compose(v, t), t
@tous
def test_epaisseur(s): b = J[s].forme['i'].bounds; assert abs(b[2]-b[0]-GRAISSES[s][1]) < .01 and F[s]['OS/2'].usWeightClass == GRAISSES[s][0]
def test_ordre(): e = [FERS[s][1] for s in FERS]; assert e == sorted(e) and [FERS[s][0] for s in FERS] == [300, 400, 700]
@tous
def test_tableau(s): assert len({a for _, a, _, _ in compose(s, '0123456789', tnum=True)}) == 1
@tous
def test_capitales_simples(s): assert [n for n, *_ in compose(s, 'FERÉ', ss01=True)] == [n for n, *_ in compose(s, 'feré')]
@tous
def test_crenage(s): assert sum(a for _, a, _, _ in compose(s, 'AVTALYavtaly')) < sum(a for _, a, _, _ in compose(s, 'AVTALYavtaly', kern=False))
@tous
def test_encres(s):
    """deux lettres voisines ne se touchent jamais, forgées, simples ou mêlées"""
    d = {}
    for a in MAJ+MAJ.lower():
        for b in MAJ+MAJ.lower():
            if a.islower() and b.isupper(): continue
            assert ecart(s, a+b, d) > 34, (a, b)
@tous
def test_petits_chiffres(s):
    """les indices respirent comme les lettres"""
    d = {}
    for t in ('e₃', '₃C', 'H₂', '₂O', 'm²'): assert ecart(s, t, d) > 52, t
@tous
def test_pieds_courts(s):
    """deux pieds face à face : le premier se fait court, tout seul ; sinon rien ne change"""
    for a, b in ('RA', 'MA', 'AM', 'ra', 'aa', 'RÄ', 'ÀM', 'rà'): x, y = [n for n, *_ in compose(s, a+b)]; assert x == jeu.nom(a)+'.court' and '.court' not in y, a+b
    for t in ('RE', 'AB', 'MU', 'AR', 'ma', 'R', 'A'): assert not any(n.endswith('.court') for n, *_ in compose(s, t)), t
    assert [n for n, *_ in compose(s, 'R\u0301A')][0] == 'Racute.court' and [n for n, *_ in compose(s, 'RA', ss01=True)] == ['r.court', 'a'] and [n for n, *_ in compose(s, 'RA', calt=False)] == ['R', 'A']
@tous
def test_accent_vole(s):
    for t, y in (('H\u0301', True), ('h\u0301', False)): n, _, x, dy = compose(s, t)[-1]; assert n == 'acutecomb' and x != 0 and dy == jeu.YH[y]
@tous
def test_noms(s):
    n = F[s]['name']; s, r = s.split()[-1], s in RIVES; assert (n.getDebugName(16) or n.getDebugName(1)) == FAMILLES[r] and (n.getDebugName(17) or n.getDebugName(2)) == s and 'personal use' in n.getDebugName(13) and n.getDebugName(6) == FAMILLES[r].replace(' ', '')+'-'+s
@tous
def test_gras(s): g = s.endswith('Bold'); assert F[s]['OS/2'].fsType == 0 and (F[s]['head'].macStyle & 1) == g and bool(F[s]['OS/2'].fsSelection & 32) == g
@tous
def test_hauteurs(s): o = F[s]['OS/2']; assert o.usWinAscent >= F[s]['head'].yMax and o.usWinDescent >= -F[s]['head'].yMin and o.sTypoAscender == F[s]['hhea'].ascent
def test_lignes(): assert len({(F[s]['hhea'].ascent, F[s]['hhea'].descent, F[s]['OS/2'].usWinAscent, F[s]['OS/2'].usWinDescent) for s in GRAISSES}) == 1
@tous
def test_grille_fine(s): assert F[s]['head'].unitsPerEm == 1000*FIN and F[s]['OS/2'].sCapHeight == 700*FIN
@tous
def test_crochets_soudes(s):
    """la cédille et l'ogonek naissent dans le fer : pas de bord plat qui dépasse de la lettre"""
    for c in 'ÇŞçşĮįŲų':
        g = J[s].forme[jeu.nom(c)]; assert len(morceaux(g)) == 1, c
        for k in segments(g):
            a = None
            for v, p in k:
                if v == 'lineTo' and a and a[1] == p[0][1] and 4 < a[1] < 60: assert False, (c, a, p)
                if p: a = p[-1]
@tous
def test_cornes_lisses(s):
    """le creux d'une corne est une seule courbe : aucun petit morceau que l'arrondi ferait plier"""
    for k in segments(J[s].forme['I']):
        a = None
        for v, p in k:
            if v == 'curveTo' and a: assert math.dist(a, p[-1]) > 9, (a, p)
            if p: a = p[-1]
