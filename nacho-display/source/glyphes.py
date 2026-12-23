# Tous les glyphes de Nacho Display : nom -> (silhouette, chasse).
# Les capitales sont le dessin ; chaque minuscule est une deuxième découpe de la même lettre, un peu tournée et retaillée.
import math, random, unicodedata, zlib
from functools import lru_cache
from fontTools import agl
from formes import *
from lettres import LETTRES, RELEVE, CHIFFRES, QUEUE_Q
from signes import SIGNES, ACCENTS, DESSOUS, ESPACANTS, P

APP = 30                 # l'approche de chaque côté d'une lettre
# Le crénage sur mesure, calé sur l'enseigne. Entre deux lettres de l'enseigne, le blanc moyen (chaque tranche de
# 20 unités plafonnée à 90) vaut toujours 81 à 85, et les encres ne s'approchent jamais à moins de 36.
PLAFOND, CIBLE = 90, 83  # le blanc moyen visé entre deux lettres
MINI, SERRE = 36, 62     # le blanc le plus étroit : jamais moins que MINI, jamais plus que SERRE
LCH = 590                # la chasse des chiffres (ils s'alignent en colonnes)
ACCENTUEES = ('ÀÁÂÃÄÅĀĂĄÇĆĈĊČÈÉÊËĒĔĖĘĚĜĞĠĢĤÌÍÎÏĨĪĬĮİĴĶĹĻŃŅŇÑÒÓÔÕÖŌŎŐŔŖŘŚŜŞŠȘŢȚÙÚÛÜŨŪŬŮŰŲŴẀẂẄÝŶŸỲŹŻŽ')


def nom_agl(c):
    return agl.UV2AGL.get(ord(c), 'uni%04X' % ord(c))


def deuxieme_decoupe(conts, c):
    """La minuscule : la même lettre, découpée une deuxième fois. Elle tourne de quelques degrés et chaque sommet bouge un peu."""
    rnd = random.Random(zlib.crc32(('bas' + c).encode()))
    xs = [x for p in conts for x, _ in p]; ys = [y for p in conts for _, y in p]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    a = math.radians(rnd.choice((-1, 1)) * rnd.uniform(2.0, 4.5)); ca, sa = math.cos(a), math.sin(a); sx = rnd.uniform(0.96, 1.04)
    out = []
    for p in conts:
        q = []
        for x, y in p:
            x, y = (x - cx) * sx, y - cy
            q.append((cx + x * ca - y * sa + rnd.uniform(-11, 11), cy + x * sa + y * ca + rnd.uniform(-11, 11)))
        out.append(q)
    bas = min(y for x, y in out[0]); haut = max(y for x, y in out[0])
    k = 700 / (haut - bas)                      # elle garde la hauteur des capitales
    return [[(x, (y - bas) * k) for x, y in p] for p in out]


# La danse. Sur l'enseigne, les lettres ne sont ni posées sur la même ligne ni de la même hauteur (le N flotte à 22,
# le A fait 685 de haut, le H 715). Chaque lettre existe donc en deux versions, chacune avec son pied et sa hauteur
# tirés au hasard ; dans un mot, on prend la première version, puis la deuxième, puis la première…
SAUT, TAILLE = (-18, 26), (0.95, 1.035)
COURT = [False]              # vrai pendant qu'on fabrique les deuxièmes versions


def danse(conts, c):
    """La lettre monte ou descend un peu et change un peu de hauteur. Le hasard est fixé par lettre et par version."""
    rnd = random.Random(zlib.crc32(('danse' + c + ('2' if COURT[0] else '1')).encode()))
    dy = rnd.uniform(*SAUT); k = rnd.uniform(*TAILLE)
    return [[(x, y * k + dy) for x, y in p] for p in conts]


def _lettre(c, bas=False):
    conts = LETTRES[c]
    if bas:
        conts = danse(deuxieme_decoupe(conts, c), c.lower())
    elif c in RELEVE and COURT[0] == (c in 'ACO'):
        pass                                   # la place exacte relevée sur l'enseigne : M N H en première version, A C O en deuxième
    else:
        conts = danse(conts, c)
    p = P(*conts)
    if c == 'Q':
        p = plus(p, poly(danse([QUEUE_Q], 'q' if bas else 'Q')[0]))
    return p


EXTRA = {
 'Æ': lambda b: plus(_lettre('A', b), bouge(_lettre('E', b), 560)),
 'Œ': lambda b: plus(_lettre('O', b), bouge(_lettre('E', b), 585)),
 'Ø': lambda b: plus(_lettre('O', b), poly([(40, -70), (150, -78), (600, 770), (490, 778)])),
 'Ð': lambda b: plus(_lettre('D', b), poly([(-80, 400), (150, 410), (154, 300), (-76, 292)])),
 'Đ': lambda b: plus(_lettre('D', b), poly([(-80, 400), (150, 410), (154, 300), (-76, 292)])),
 'Ł': lambda b: plus(_lettre('L', b), poly([(-70, 250), (-66, 350), (330, 520), (326, 415)])),
 'Þ': lambda b: moins(plus(poly([(15, 700), (215, 706), (240, 0), (0, 8)]), poly([(200, 560), (430, 548), (570, 450), (555, 250), (420, 180), (200, 172)])), poly([(240, 440), (385, 372), (245, 300)])),
 'ẞ': lambda b: _lettre('B', b),
 'Ħ': lambda b: plus(_lettre('H', b), poly([(-50, 590), (640, 606), (644, 520), (-46, 508)])),
}


def _propre(p):
    p.simplify(fix_winding=True, clockwise=True)
    return p


def _cale(p):
    x0, _, x1, _ = p.bounds
    return _propre(bouge(p, APP - x0)), round(x1 - x0 + 2 * APP)


def _chiffre(p):
    x0, _, x1, _ = p.bounds
    return _propre(bouge(p, (LCH - (x1 - x0)) / 2 - x0)), LCH


def _base(c):
    """La lettre nue (capitale ou minuscule), ou None."""
    haut = c.upper() if c not in 'ß' else 'ẞ'
    b = c != haut or c in 'ß'
    if c == 'ı': haut, b = 'I', True
    if c == 'ȷ': haut, b = 'J', True
    if haut in LETTRES: return _lettre(haut, b)
    if haut in EXTRA: return EXTRA[haut](b)
    return None


def _accentuee(c):
    d = unicodedata.normalize('NFD', c); base, marques = d[0], d[1:]
    if c.upper() in 'ĢĶĻŅŖȘȚ': marques = '̦'
    if base == 'i': base = 'ı'
    if base == 'j': base = 'ȷ'
    p = _base(base)
    if p is None or any(m not in ACCENTS for m in marques): return None
    x0, y0, x1, y1 = p.bounds; cx = (x0 + x1) / 2; haut = max(y1, 700) + 34
    for m in marques:
        a = ACCENTS[m]()
        if m in DESSOUS:
            p = plus(p, bouge(a, cx if m != '̨' else x1 - 110, 0))
        else:
            p = plus(p, bouge(a, cx, haut)); haut += a.bounds[3] + 24
    return p


@lru_cache(None)
def _table():
    g, cmap, courtes = {}, {}, []
    def ajoute(c, p, cale=_cale, suffixe=''):
        if p is None: return
        n = nom_agl(c) + suffixe; g[n] = cale(p)
        if not suffixe: cmap[ord(c)] = n
        else: courtes.append((nom_agl(c), n))
    lettres = []
    for c in list(LETTRES) + list(EXTRA):
        lettres.append((c, _base))
        bas = c.lower() if c != 'ẞ' else 'ß'
        if bas != c: lettres.append((bas, _base))
    lettres += [('ı', _base), ('ȷ', _base)]
    for c in ACCENTUEES:
        lettres.append((c, _accentuee))
        if c.lower() != c and len(c.lower()) == 1: lettres.append((c.lower(), _accentuee))
    lettres.append(('ÿ', _accentuee))
    for c, f in lettres: ajoute(c, f(c))
    COURT[0] = True                             # chaque lettre une deuxième fois, avec un autre tirage
    for c, f in lettres: ajoute(c, f(c), suffixe='.bas')
    COURT[0] = False
    for c, conts in CHIFFRES.items(): ajoute(c, P(*conts), _chiffre)
    for c, f in SIGNES.items(): ajoute(c, f())
    for c, m in ESPACANTS.items():
        a = ACCENTS[m](); ajoute(c, bouge(a, 0, 0 if m in DESSOUS else H - 170))
    g['space'] = (Path(), 250); cmap[0x20] = 'space'; cmap[0xA0] = 'space'
    return g, cmap, courtes


GLYPHES, CMAP, COURTES = _table()
NOMS_CHIFFRES = {nom_agl(c) for c in CHIFFRES}


def nom_de(c):
    return CMAP.get(ord(c))


# --- le crénage : sur le blanc réel entre les deux encres

BANDES = list(range(-240, 1040, 20))


@lru_cache(None)
def profil(n):
    p, ch = GLYPHES[n]; g, d = [], []
    for y in BANDES:
        b = dans(p, rect(-5000, y, 5000, y + 20)).bounds if list(p.segments) else None
        if b and b[2] > b[0]: g.append(b[0]); d.append(ch - b[2])
        else: g.append(None); d.append(None)
    return g, d


def _etale(v, f=1):
    out = []
    for i in range(len(v)):
        w = [x for x in v[max(0, i - f):i + f + 1] if x is not None]
        out.append(min(w) if w else None)
    return out


@lru_cache(None)
def crenage_paire(a, b):
    """De combien déplacer b par rapport à a pour retrouver le rythme de l'enseigne."""
    if a in NOMS_CHIFFRES or b in NOMS_CHIFFRES or a == 'space' or b == 'space':
        return 0
    da, gb = profil(a)[1], profil(b)[0]
    libres = [x + y for x, y in zip(da, gb) if x is not None and y is not None]
    if len(libres) < 3:                       # presque rien en face (un point et une apostrophe) : on ne touche pas
        return 0
    moyen = lambda k: sum(min(max(w + k, 0), PLAFOND) for w in libres) / len(libres)
    bas, haut = -400.0, 200.0
    for _ in range(40):                       # le blanc moyen revient à CIBLE
        k = (bas + haut) / 2
        if moyen(k) < CIBLE: bas = k
        else: haut = k
    proches = [x + y for x, y in zip(_etale(da), _etale(gb)) if x is not None and y is not None]
    etroit = min(proches)
    k = max(k, MINI - etroit)                 # les encres ne s'approchent pas à moins de MINI…
    k = min(k, SERRE - etroit)                # … et deux fûts droits ne s'écartent pas de plus de SERRE
    k = max(-260, min(60, k))
    k = max(k, -0.45 * min(GLYPHES[a][1], GLYPHES[b][1]))      # une lettre ne passe jamais à plus de moitié sous sa voisine
    return int(round(k / 2) * 2)


def familles():
    """Les lettres accentuées se crènent comme leur lettre de base, et la courte comme la haute."""
    fam = {}
    for code, n in CMAP.items():
        c = chr(code)
        if n == 'space': continue
        d = unicodedata.normalize('NFD', c)
        base = nom_agl(d[0]) if (len(d) > 1 and nom_agl(d[0]) in GLYPHES) else n
        fam.setdefault(base, [])
        if n not in fam[base]: fam[base].append(n)
        if n + '.bas' in GLYPHES and n + '.bas' not in fam[base]: fam[base].append(n + '.bas')
    return fam
