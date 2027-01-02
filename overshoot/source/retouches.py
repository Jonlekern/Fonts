# Les retouches d'Overshoot, version 1.004 : les joints mal raccordés, relevés par Johnny sur Overshoot Gale.
#
#   python3 overshoot/source/retouches.py                 corrige les 18 OTF sur place (9 graisses, droites et italiques)
#   python3 overshoot/source/retouches.py dossier         lit les OTF du dépôt et écrit les OTF corrigés dans ce dossier
#
# Ensuite : python3 outils/breed.py --woff2 overshoot, puis python3 outils/breed.py (version, page, zip).
#
# La cause : chaque lettre est montée avec plusieurs morceaux, puis soudée. Là où deux morceaux ne tombaient pas
# juste l'un sur l'autre, la soudure a laissé une petite marche, une pointe ou un méplat.
# Chaque recette retrouve ce raté dans le contour, d'après sa forme, et le remplace par le raccord exact.
# Rien d'autre ne bouge : ni la chasse, ni les noms, ni le crénage déjà là. Sur un fichier déjà corrigé, rien ne se passe.
# Une seule règle de crénage en plus : la jambe du & est plus longue, donc dans les graisses fines elle arrivait contre le A, le X ou le z.
# Pour ces paires-là seulement, on rend le blanc perdu (jusqu'à 24 unités, sans dépasser le blanc d'avant).
# L'italique est la droite penchée, point par point : la retouche est calculée sur la droite, puis penchée.
import math, os, shutil, sys, tempfile, unicodedata
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

ICI = os.path.dirname(os.path.abspath(__file__))
OTF = os.path.join(ICI, '..', 'fonts', 'otf')
GRAISSES = ['Calm', 'LightAir', 'LightBreeze', 'GentleBreeze', 'ModerateBreeze', 'FreshBreeze', 'StrongBreeze', 'Gale', 'Storm']
PETIT = 8          # une marche mesure au plus 8 unités
BLANC = 24         # entre deux signes, après la retouche
sys.path.insert(0, os.path.join(ICI, '..', '..', 'outils'))


# ---------- outils ----------
def lire(jeu, nom):
    """Les contours d'une lettre : listes de ('M', p), ('L', p), ('C', p, p, p), toujours fermées par un vrai segment."""
    stylo = DecomposingRecordingPen(jeu); jeu[nom].draw(stylo); sortie = []
    for ordre, a in stylo.value:
        if ordre == 'moveTo': sortie.append([('M', a[0])])
        elif ordre == 'lineTo': sortie[-1].append(('L', a[0]))
        elif ordre == 'curveTo': sortie[-1].append(('C', *a))
    return sortie

def points(c): return [s[-1] for s in c]
def droit(c): return all(s[0] != 'C' for s in c)
def poly(pts): return [('M' if i == 0 else 'L', p) for i, p in enumerate(pts)]
def rond(p): return (round(p[0]), round(p[1]))

def tourner(c, i):
    """Le même contour, mais qui démarre au point i (le segment de fermeture devient un vrai trait)."""
    if i == 0: return list(c)
    suite = c[i + 1:] + ([('L', c[0][-1])] if c[0][-1] != c[-1][-1] else []) + c[1:i + 1]
    return [('M', c[i][-1])] + suite

def croise(a, b, c, d):
    """Où la droite ab rencontre la droite cd."""
    x1, y1, x2, y2 = b[0] - a[0], b[1] - a[1], d[0] - c[0], d[1] - c[1]
    t = ((c[0] - a[0]) * y2 - (c[1] - a[1]) * x2) / (x1 * y2 - y1 * x2)
    return (a[0] + t * x1, a[1] + t * y1)

def sur(a, b, x=None, y=None):
    """Le point de la droite ab à l'abscisse x, ou à la hauteur y."""
    if x is not None: return (x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))
    return (a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y)

def courbe(p0, s, t):
    p1, p2, p3 = s[1:]; u = 1 - t
    return tuple(u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d for a, b, c, d in zip(p0, p1, p2, p3))

def debut(p0, s, t):
    """Le début de la courbe, jusqu'à t."""
    m = lambda a, b: tuple(x + (y - x) * t for x, y in zip(a, b))
    p1, p2, p3 = s[1:]; a, b, c = m(p0, p1), m(p1, p2), m(p2, p3); e, f = m(a, b), m(b, c)
    return ('C', rond(a), rond(e), rond(m(e, f)))


# ---------- recettes : un contour entre, le contour corrigé sort (ou None si le défaut n'y est pas) ----------
def coude(c):
    """Virgules, guillemets et virgules sous ou sur les lettres : la petite marche du coude. Les deux coudes sont à la même hauteur."""
    P = points(c); n = len(P)
    if not droit(c) or n != 7: return None
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        if a[1] != b[1] or not 0 < abs(a[0] - b[0]) <= PETIT: continue
        avant, apres = P[i - 1], P[(i + 2) % n]
        x = b[0] if apres[0] == b[0] else a[0] if avant[0] == a[0] else None
        if x is None: return None
        # l'autre coude : le seul point, avec ces deux-là, qui n'est ni en haut ni en bas du signe
        haut, bas = max(p[1] for p in P), min(p[1] for p in P)
        autre = [p for p in P if bas < p[1] < haut and p not in (a, b)]
        if len(autre) != 1: return None
        return poly([(x, autre[0][1]) if p == a else p for p in P if p != b])
    return None

def coude_du_t(c):
    """ť : la virgule est soudée au t, l'autre coude peut être caché. Le bord penché file jusqu'au bord droit."""
    P = points(c)
    for i in range(1, len(P) - 2):
        a, b, d = P[i:i + 3]
        if c[i + 1][0] == 'L' and a[1] == b[1] and 0 < b[0] - a[0] <= PETIT and d[0] == b[0] and d[1] - b[1] > 20:
            return c[:i] + [('L', rond(sur(P[i - 1], a, x=b[0])))] + c[i + 2:]
    return None

def petit_y(c):
    """y : le bout du bras gauche qui dépassait à droite de la queue. Un seul bord droit, du bas de la queue au haut du bras."""
    P = points(c)
    if not droit(c): return None
    for i in range(len(P)):
        Q = P[i:] + P[:i]
        if len(Q) < 6: return None
        bas, a, b, d, e, f = Q[:6]
        if bas[1] < 0 and a[1] == b[1] == 0 and b[0] > a[0] and 0 < d[1] < 30 and d[0] < b[0] and e[0] == f[0] and 0 < f[1] - e[1] <= PETIT:
            garde = [p for p in P if p not in (a, b, d, e)]
            return poly(garde)
    return None

def fourche(c):
    """k et K : le méplat au fond de la fourche devient une pointe, et le bord du bras file droit jusqu'au fût."""
    P = points(c)
    if not droit(c): return None
    g, bas, haut = min(P)[0], min(p[1] for p in P), max(p[1] for p in P)
    i = P.index((g, bas)); P = P[i:] + P[:i]
    if len(P) < 11: return None
    fut, jambe = P[1][0], P[5]
    sommet = [p for p in P if p[0] == max(q[0] for q in P)]
    if len(sommet) != 2 or jambe not in sommet: return None
    bout = [p for p in sommet if p != jambe][0]
    j = P.index(bout); fond = P[6:j]; retour = P[j + 1]
    fin = next(k for k in range(j + 2, len(P)) if P[k][0] == fut)
    if len(fond) == 1 and fin == j + 2: return None
    pointe = fond[0] if len(fond) == 1 else rond(croise(jambe, fond[0], fond[-1], bout))
    return poly(P[:6] + [pointe, bout, retour] + P[fin:])

def coudes_Y(P):
    """Y : les deux coudes à la même hauteur, chaque bras garde son épaisseur. Rend (gauche, droite, creux)."""
    hg, hd = min(P)[0], max(P)[0]; H = max(p[1] for p in P)
    interieur = sorted(p[0] for p in P if p[1] == H)[1:3]
    fut = sorted({p[0] for p in P if p[1] == min(q[1] for q in P)})
    return hg, hd, H, interieur, fut

def grand_Y(c):
    P = points(c)
    if not droit(c) or len(P) not in (9, 10): return None
    hg, hd, H, (ig, id_), (fg, fd) = coudes_Y(P)
    cg = [p for p in P if p[0] == fg and p[1] > 0][0]; cd = [p for p in P if p[0] == fd and p[1] > 0][0]
    if cg[1] == cd[1]: return None
    h = round((cg[1] + cd[1]) / 2); ng, nd = (fg, h), (fd, h)
    creux = croise((ig, H), (ig + fg - hg, h), (id_, H), (id_ + fd - hd, h))
    return poly([(fg, 0), (fd, 0), nd, (hd, H), (id_, H), rond(creux), (ig, H), (hg, H), ng])

def yen(c, Y):
    """¥ : les bras du Y corrigé, derrière les deux barres qui ne bougent pas."""
    if Y is None or not droit(c) or len(c) < 15: return None
    P = points(c); N = points(Y); fg, fd, ng, nd = N[0][0], N[1][0], N[8], N[2]
    (hd, H), (id_, _), creux, (ig, _), (hg, _) = N[3:8]
    i = P.index((hg, H)); P = P[i:] + P[:i]
    j = P.index((hd, H)); bas = P[1:j]
    sortie = []
    for p in bas:
        q = p
        if p == bas[0]: q = rond(sur((hg, H), ng, y=p[1])) if p[0] != fg else ng
        elif p == bas[-1]: q = rond(sur((hd, H), nd, y=p[1])) if p[0] != fd else nd
        sortie.append(q)
    return poly([(hg, H)] + sortie + [(hd, H), (id_, H), creux, (ig, H)])

def bord_du_e(c):
    """e (et æ, œ, é, ę…) : le bout de la barre dépassait de la courbe, à droite. Une seule courbe, du milieu jusqu'en haut."""
    n = len(c)
    for i in range(n):
        d = tourner(c, i); p = d[0][-1]
        if d[1][0] != 'C' or abs(d[1][-1][0] - p[0]) > 2 or not 0 < d[1][-1][1] - p[1] < 80: continue
        k = 2
        while k < len(d) and d[k][0] == 'L' and abs(d[k][-1][0] - p[0]) <= 4: k += 1
        if k == 2 or k >= len(d) or d[k][0] != 'C' or d[k][-1][1] != 606: continue
        fin = d[k][-1]; rampe = 53 if p[0] - fin[0] > 385 else 46
        gauche = d[k + 1]
        if gauche[0] == 'C' and gauche[-1][1] == p[1]: rampe = gauche[1][0] - gauche[-1][0]
        return [('M', p), ('C', (p[0], 565), (p[0] - rampe, 606), fin)] + d[k + 1:]
    return None

def crochet_du_f(c):
    """f : sous le crochet, la courbe arrive pile à la hauteur du bout."""
    for i in range(len(c)):
        d = tourner(c, i); p = d[0][-1]
        if p[1] != 599 or d[1][0] != 'C': continue
        fin = d[1][-1]; k = 2
        while k < len(d) and not (d[k][0] == 'L' and d[k][-1][1] == 634 and d[k][-1][0] > fin[0] + 100): k += 1
        if k >= len(d) or k == 2 or k > 3 or not 599 < fin[1] <= 640: continue
        c1, c2 = d[1][1:3]; e = (634 - 599) / (fin[1] - 599)
        return [('M', p), ('C', (c1[0], round(599 + (c1[1] - 599) * e)), (c2[0], 634), (fin[0], 634))] + d[k:]
    return None

def queue_du_Q(c):
    """Q : l'intérieur et le dessus de la queue forment une seule ligne."""
    P = points(c)
    for i in range(1, len(c) - 1):
        a, b = P[i - 1], P[i]
        if c[i][0] == 'L' and a[0] == b[0] and 0 < b[1] - a[1] <= PETIT and c[i + 1][0] == 'C' and P[i + 1][1] == a[1]:
            return c[:i - 1] + [('L', P[i + 1])] + c[i + 2:]
    return None

def drapeau_du_1(c):
    """1 très gras : le coin du drapeau est coupé net, à 45 degrés comme dans les graisses voisines."""
    P = points(c)
    if not droit(c) or len(P) != 7: return None
    coin, haut, flanc = P[3], P[4], P[5]           # haut à gauche, bas de la coupe, bas du flanc
    if coin[0] - haut[0] >= 70 or coin[0] - haut[0] == coin[1] - haut[1]: return None
    x = min(coin[0], haut[0]) if coin[0] < haut[0] else haut[0]; h = coin[1] - haut[1]
    return poly(P[:3] + [(x + h, coin[1]), (x, haut[1]), (x, flanc[1]), P[6]])

def boucle_du_2(c):
    """2 : la boucle et la diagonale se rejoignent sans palier, dehors et dedans. Le reste ne bouge pas."""
    P = points(c)
    dehors = [s for s in c if s[0] == 'C' and s[-1][1] == 737]
    if len(dehors) != 1 or not any(p[1] == 505 for p in P): return None
    haut = dehors[0]; xm = haut[-1][0]; g = min(P)[0]; R = max(P)[0]
    b = [p[1] for p in P if p[0] == R and 0 < p[1] < 200][0]
    x1, x2 = sorted(p[0] for p in P if p[1] == b)[1:3]
    k = c.index(haut); suite = c[k + 1:] + c[1:k]       # boucle à gauche, bout, puis dedans
    n = next(i for i, s in enumerate(suite) if s[0] == 'C' and s[-1][0] == xm) + 1
    reste, d = suite[:n], suite[n]; plafond = reste[-1][-1]
    A = min(p for p in P if p[1] == 505)
    sous = lambda p: p[1] - sur((x1, b), A, x=p[0])[1]
    t = next((i / 2000 for i in range(2001) if sous(courbe(plafond, d, i / 2000)) <= 0), None)
    if t is None:                                    # traits fins : la diagonale touche le bord droit, plus bas
        x = [p for p in P if p[1] == 505 and p != A and p[0] < R][0][0]
        dedans = [d, ('L', rond(sur((x1, b), A, x=x)))]
    else: dedans = [debut(plafond, d, t)]
    B = min((p for p in P if 455 <= p[1] <= 470 and p[0] > x2), key=lambda p: p[0])
    coin = rond(sur((x2, b), B, x=R))
    return poly([(x1, b), (g, b), (g, 0), (R, 0), (R, b), (x2, b), coin, (R, 510)]) + [haut] + reste + dedans

def pointe_du_4(c):
    """4 : la diagonale descend jusqu'au bord gauche de la barre, sans marche."""
    P = points(c)
    if not droit(c) or len(P) < 8: return None
    for i in range(1, len(P) - 1):
        a, b = P[i], P[i + 1]
        if a[1] == b[1] and 0 < a[0] - b[0] <= 12 and b[0] == min(P)[0] and P[i - 1][1] == 730:
            return poly(P[:i] + [rond(sur(P[i - 1], a, x=b[0]))] + P[i + 2:])
    return None

def jambe_de_l_esperluette(c):
    """& : la jambe coupée à la verticale va jusqu'au bout, en pointe sur la ligne."""
    c = [s for i, s in enumerate(c) if not (0 < i < len(c) - 1 and s[0] == 'L' and s[-1][1] in (0, 1) and any(
         c[j][-1][1] == 1 and abs(c[j][-1][0] - s[-1][0]) <= 2 for j in (i - 1, i, i + 1)))]      # encoche d'une unité sous la jambe
    P = points(c); n = len(P)
    for i in range(n - 1):
        a, b = P[i], P[i + 1]
        if c[i + 1][0] == 'L' and a[1] == 0 and a[0] == b[0] and 0 < b[1] < 60 and i + 2 < n and P[i + 2][0] < b[0]:
            return c[:i] + [('L', rond(sur(P[i + 2], b, y=0)))] + c[i + 2:]
    return None

def dedans_du_eszett(c):
    """ß : le bord intérieur du fût reste vertical jusqu'à la courbe."""
    a, b, s = c[0][-1], c[-1][-1], c[1]
    if s[0] == 'C' and a[1] == b[1] and 0 < b[0] - a[0] <= PETIT:
        return [('M', b), ('C', (s[1][0] + b[0] - a[0], s[1][1]), s[2], s[3])] + c[2:-1]
    return None

ACCENTS = {'Y': 'uni00DD uni0178 uni0176 uni1EF2', 'y': 'uni00FD uni00FF uni0177 uni1EF3',
           'e': 'uni00E8 uni00E9 uni00EA uni00EB uni0113 uni0117 uni0119 uni011B ae oe'}
VIRGULES = ('comma semicolon quotesinglbase quotedblbase quoteleft quoteright quotedblleft quotedblright uni0326 uni0122 uni0123 uni0136 uni0137 '
            'uni013B uni013C uni0145 uni0146 uni0218 uni0219 uni021A uni021B uni010F uni013D uni013E')
RECETTES = {'uni0165': [coude_du_t], 'Q': [queue_du_Q], 'f': [crochet_du_f], 'k': [fourche], 'K': [fourche], 'one': [drapeau_du_1], 'two': [boucle_du_2],
            'four': [pointe_du_4], 'ampersand': [jambe_de_l_esperluette], 'germandbls': [dedans_du_eszett],
            'uni0136': [fourche], 'uni0137': [fourche]}
for lettre, recette in (('Y', grand_Y), ('y', petit_y), ('e', bord_du_e)):
    for nom in [lettre] + ACCENTS[lettre].split(): RECETTES.setdefault(nom, []).append(recette)
for nom in VIRGULES.split(): RECETTES.setdefault(nom, []).append(coude)


# ---------- fabrication ----------
def pente(D, I, noms):
    """L'italique : x' = x + k*y + d, mesuré sur les points eux-mêmes."""
    k = math.tan(math.radians(-I['post'].italicAngle)); d = []
    a, b = D.getGlyphSet(), I.getGlyphSet()
    for n in noms:
        for c, e in zip(lire(a, n), lire(b, n)):
            d += [q[0] - p[0] - k * p[1] for p, q in zip(points(c), points(e))]
    return k, sum(d) / len(d)

def ecrire(f, nom, contours):
    cff = f['CFF '].cff; dessus = cff.topDictIndex[0]; ancien = dessus.CharStrings[nom]
    chasse, _ = f['hmtx'][nom]
    stylo = T2CharStringPen(chasse - ancien.private.nominalWidthX if chasse != ancien.private.defaultWidthX else None, None)
    for c in contours:
        fin = c[:-1] if c[-1][0] == 'L' and c[-1][-1] == c[0][-1] else c
        for s in fin:
            if s[0] == 'M': stylo.moveTo(s[1])
            elif s[0] == 'L': stylo.lineTo(s[1])
            else: stylo.curveTo(*s[1:])
        stylo.closePath()
    dessus.CharStrings[nom] = stylo.getCharString(ancien.private, ancien.globalSubrs)
    jeu = f.getGlyphSet(); bornes = BoundsPen(jeu); jeu[nom].draw(bornes)
    f['hmtx'][nom] = (chasse, math.floor(bornes.bounds[0]))

def corriger(droite, italique):
    D, I = TTFont(droite), TTFont(italique); jd, ji = D.getGlyphSet(), I.getGlyphSet()
    k, d = pente(D, I, ['H', 'E', 'T', 'N', 'A', 'V']); fait = {}
    grandY = grand_Y(lire(jd, 'Y')[0])
    for nom in D.getGlyphOrder():
        recettes = RECETTES.get(nom, []) + ([lambda c: yen(c, grandY)] if nom == 'yen' else [])
        if not recettes: continue
        nets, penches, change = [], [], False
        for c, e in zip(lire(jd, nom), lire(ji, nom)):
            neuf = None
            for r in recettes:
                neuf = r(c)
                if neuf: break
            if not neuf: nets.append(c); penches.append(e); continue
            change = True; nets.append(neuf)
            vers = {p: q for s, t in zip(c, e) for p, q in zip(s[1:], t[1:])}
            penches.append([(s[0], *[vers.get(p) or (round(p[0] + k * p[1] + d), p[1]) for p in s[1:]]) for s in neuf])
        if change: fait[nom] = (nets, penches)
    for nom, (a, b) in fait.items(): ecrire(D, nom, a); ecrire(I, nom, b)
    return D, I, list(fait)

def desserrer(avant, apres, fait):
    """Rend leur blanc aux paires que la retouche a resserrées sous BLANC."""
    from something_in_the_way import F
    from shapely import affinity
    from fontTools.otlLib.builder import buildPairPosGlyphs, buildValue
    from fontTools.ttLib.tables import otTables as ot
    a, b = F(avant), F(apres); cm = b.t.getBestCmap(); A, B = {}, {}
    for c in cm:
        if unicodedata.category(chr(c))[0] not in 'LNPS': continue
        p, q = a.poly(cm[c]), b.poly(cm[c])
        if p is not None and not p.is_empty: A[c], B[c] = p, q
    neufs = [c for c in A if cm[c] in fait]; paires = {}
    for x, y in {(x, y) for x in neufs for y in A} | {(x, y) for x in A for y in neufs}:
        m = b.shape(chr(x) + chr(y), True)
        if len(m) != 2: continue
        d = m[0][1]
        if d + B[y].bounds[0] - B[x].bounds[2] >= BLANC: continue
        vide = lambda P, e: P[x].distance(affinity.translate(P[y], e))
        perdu, reste = vide(A, d), vide(B, d); veut = min(perdu, BLANC)
        if reste >= BLANC or perdu - reste <= (3 if reste >= 18 else 1.5): continue
        k = 1
        while vide(B, d + k) < veut - .5: k += 1
        paires[cm[x], cm[y]] = k
    if not paires: return paires
    t = b.t; g = t['GPOS'].table; lk = ot.Lookup(); lk.LookupType, lk.LookupFlag = 2, 0
    lk.SubTable = buildPairPosGlyphs({p: (buildValue({'XAdvance': v}), None) for p, v in paires.items()}, t.getReverseGlyphMap())
    lk.SubTableCount = len(lk.SubTable); g.LookupList.Lookup.append(lk); g.LookupList.LookupCount = len(g.LookupList.Lookup)
    vus = set()
    for fr in g.FeatureList.FeatureRecord:
        if fr.FeatureTag == 'kern' and id(fr.Feature) not in vus:
            vus.add(id(fr.Feature)); fr.Feature.LookupListIndex.append(g.LookupList.LookupCount - 1); fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)
    t.save(apres); return paires

if __name__ == '__main__':
    ou = sys.argv[1] if len(sys.argv) > 1 else OTF; os.makedirs(ou, exist_ok=True)
    with tempfile.TemporaryDirectory() as essai:
        for g in GRAISSES:
            noms = [f'Overshoot-{g}.otf', f'Overshoot-{g}Italic.otf']; n = 0
            D, I, fait = corriger(*[os.path.join(OTF, x) for x in noms])
            for f, x in zip((D, I), noms):
                if not fait: continue
                f.save(os.path.join(essai, x)); n += len(desserrer(os.path.join(OTF, x), os.path.join(essai, x), fait))
                shutil.copyfile(os.path.join(essai, x), os.path.join(ou, x))
            print(f'{g:15} {len(fait)} signes corrigés, {n} paires desserrées', ' '.join(fait))
