# Le remous de Flaquard : on part des lettres d'Overshoot Storm, et on les rend liquides.
# 1. Chaque contour devient une courbe souple : des points posés à intervalle régulier, tous « hors courbe ».
# 2. La Fonte : on lisse ces points le long du contour, les coins fondent.
# 3. Le Remous : on déplace chaque point avec de grandes ondes tirées au hasard, lettre par lettre.
# Le nombre de points ne change jamais : tout s'interpole, donc tout devient un curseur.
import os, math, zlib, random, unicodedata
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import LinearRing

ICI = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(ICI, '..', '..', 'overshoot', 'fonts', 'otf', 'Overshoot-Storm.otf')
PAS = 24           # un point tous les 24 unités (plus serré sur les petits contours, pour garder leurs détails)
FOND = 60          # Fonte à 100 : lissage sur tant d'unités
AMP = 135          # Remous à 100 : déplacement d'environ tant d'unités
ONDES = (700, 1400)  # longueur des ondes, en unités : assez grandes pour tordre la lettre sans la froisser

_F = TTFont(SOURCE); _GS = _F.getGlyphSet()
ORDRE = _F.getGlyphOrder(); CMAP = dict(_F.getBestCmap()); CHASSES = {n: _F['hmtx'][n][0] for n in ORDRE}
CHASSES['.notdef'] = 600
DECALE = {'multiply': (666 - CHASSES['multiply']) / 2}; CHASSES['multiply'] = 666      # le × à la largeur des autres signes de calcul
_NOM_DE = {}
for _u, _n in CMAP.items(): _NOM_DE.setdefault(_n, _u)


def lettre_de_base(nom):
    """É, È, Ê se tordent comme le E : on tire le hasard sur la lettre nue."""
    u = _NOM_DE.get(nom.split('.')[0]) or _NOM_DE.get(nom)
    if u is None: return nom
    b = unicodedata.normalize('NFD', chr(u))[0]
    return CMAP.get(ord(b), nom)


def contours(nom, pas=8):
    """Les contours du glyphe d'Overshoot, courbes aplaties en petits segments."""
    rp = DecomposingRecordingPen(_GS); _GS[nom].draw(rp); out = []; cur = []; p0 = None
    for o, a in rp.value:
        if o == 'moveTo': cur = [a[0]]; p0 = a[0]
        elif o == 'lineTo': cur.append(a[0]); p0 = a[0]
        elif o == 'curveTo':
            (x1, y1), (x2, y2), (x3, y3) = a; x0, y0 = p0
            for i in range(1, pas + 1):
                t = i / pas; u = 1 - t
                cur.append((u**3*x0 + 3*u*u*t*x1 + 3*u*t*t*x2 + t**3*x3, u**3*y0 + 3*u*u*t*y1 + 3*u*t*t*y2 + t**3*y3))
            p0 = a[2]
        elif o in ('closePath', 'endPath'):
            if len(cur) > 2: out.append(cur)
            cur = []
    if nom == '.notdef' and not out:                                   # Overshoot n'a pas de dessin pour le caractère manquant : un cadre
        out = [[(60, 0), (540, 0), (540, 730), (60, 730)], [(160, 100), (160, 630), (440, 630), (440, 100)]]
    dx = DECALE.get(nom, 0)
    return [[(x + dx, y) for x, y in c] for c in out] if dx else out


def regulier(c):
    c = np.array(list(c) + [c[0]], float); d = np.hypot(*np.diff(c, axis=0).T); s = np.concatenate([[0], np.cumsum(d)]); L = s[-1]
    n = max(12, round(L / min(PAS, max(9, L / 45)))); t = np.arange(n) * L / n
    return np.stack([np.interp(t, s, c[:, 0]), np.interp(t, s, c[:, 1])], 1), L / n, min(FOND, L / 30)      # les points, leur écart, et la fonte permise : un petit contour (un trou, un point, un accent) fond moins


def lisse(p, sigma_pts):
    if sigma_pts < 0.05: return p
    n = len(p); k = np.arange(n); k = np.minimum(k, n - k); g = np.exp(-0.5 * (k / sigma_pts) ** 2); g /= g.sum()
    return np.real(np.fft.ifft(np.fft.fft(p, axis=0) * np.fft.fft(g)[:, None], axis=0))


def champ(graine):
    """Un champ lisse : quatre grandes ondes de travers, tirées au hasard pour cette lettre."""
    r = random.Random(zlib.crc32(graine.encode())); ondes = []
    for _ in range(4):
        lam = r.uniform(*ONDES); a = r.uniform(0, math.tau)
        ondes.append((math.cos(a) * math.tau / lam, math.sin(a) * math.tau / lam, r.uniform(0, math.tau), r.uniform(0, math.tau), r.uniform(0.5, 1)))
    def f(p):
        dx = sum(w * np.sin(kx * p[:, 0] + ky * p[:, 1] + f1) for kx, ky, f1, f2, w in ondes)
        dy = sum(w * np.sin(kx * p[:, 0] + ky * p[:, 1] + f2) for kx, ky, f1, f2, w in ondes)
        return np.stack([dx, dy], 1) / 1.6
    return f


def courbe(p, k=5):
    """La courbe telle que TrueType la dessine quand tous les points sont hors courbe : elle passe par les milieux."""
    n = len(p); out = []
    for i in range(n):
        a = (p[i - 1] + p[i]) / 2; b = (p[i] + p[(i + 1) % n]) / 2
        for j in range(k):
            t = j / k; out.append(tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * p[i] + t * t * b))
    return out


def _propre(cs):
    """Vrai si aucun contour ne se recoupe ni n'en croise un autre."""
    rs = [LinearRing(courbe(p)) for p in cs]
    if not all(r.is_simple for r in rs): return False
    return not any(rs[i].intersects(rs[j]) for i in range(len(rs)) for j in range(i))


_CHOIX = {}


def _tirage(nom, version):
    """Le tirage retenu pour ce glyphe : le premier dont la lettre reste propre avec le Remous à fond. Sinon on calme le jeu."""
    cle = (nom, version)
    if cle not in _CHOIX:
        base = lettre_de_base(nom); src = [regulier(c) for c in contours(nom)]; trouve = None
        for force in (1, 0.85, 0.7, 0.55, 0.4):
            for essai in range(12):
                g = f'{base}/{version}/{essai}'; f = champ(g)
                if all(_propre([lisse(p, fo * fm / pas) + force * AMP * f(lisse(p, fo * fm / pas)) for p, pas, fm in src]) for fo in (0, 1)):
                    trouve = (g, force); break
            if trouve: break
        _CHOIX[cle] = trouve or (f'{base}/{version}/0', 0.3)
    return _CHOIX[cle]


def lettre(nom, fond=1.0, remo=1.0, version='a'):
    """Les contours du glyphe : pour chacun, ses points de contrôle (tableau n × 2)."""
    g, force = _tirage(nom, version); f = champ(g); out = []
    for c in contours(nom):
        p, pas, fm = regulier(c); p = lisse(p, fond * fm / pas); out.append(p + remo * force * AMP * f(p))
    return out
