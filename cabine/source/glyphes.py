# Tous les glyphes de Cabine : nom -> (silhouette, chasse). Les minuscules tapent les capitales.
import unicodedata
from functools import lru_cache
from fontTools import agl
from formes import *
from lettres import LETTRES, CHIFFRES, LCH
from signes import SIGNES, ACCENTS, DESSOUS, ESPACANTS

APP = 15                 # l'approche de chaque côté : deux lettres droites sont à 30 l'une de l'autre
BLANC, MAXI = 30, 96     # le blanc entre deux encres ; de combien une lettre ouverte peut rentrer sous sa voisine
ACCENTUEES = ('ÀÁÂÃÄÅĀĂĄÇĆĈĊČÈÉÊËĒĔĖĘĚĜĞĠĢĤÌÍÎÏĨĪĬĮİĴĶĹĻŃŅŇÑÒÓÔÕÖŌŎŐŔŖŘŚŜŞŠȘŢȚÙÚÛÜŨŪŬŮŰŲŴẀẂẄÝŶŸỲŹŻŽ')


def nom_agl(c):
    return agl.UV2AGL.get(ord(c), 'uni%04X' % ord(c))


def _propre(p):
    """Contours fusionnés, dans le bon sens : l'extérieur dans le sens des aiguilles, les vides dans l'autre."""
    p.simplify(fix_winding=True, clockwise=True)
    return p


def _cale(p):
    """Pose la silhouette à APP du bord gauche ; rend (silhouette, chasse)."""
    x0, _, x1, _ = p.bounds
    return _propre(bouge(p, APP - x0)), round(x1 - x0 + 2 * APP)


def _chiffre(p):
    x0, _, x1, _ = p.bounds
    ch = LCH + 2 * APP
    return _propre(bouge(p, (ch - (x1 - x0)) / 2 - x0)), ch


def _accentuee(c):
    d = unicodedata.normalize('NFD', c); base, marques = d[0], d[1:]
    if base not in LETTRES or any(m not in ACCENTS for m in marques):
        if c in 'ĢĶĻŅŖ' or c in 'ȘȚ':                # la cédille de ces lettres est une virgule
            base, marques = d[0], '̦'
        else:
            return None
    p = LETTRES[base](); x0, y0, x1, y1 = p.bounds; cx = (x0 + x1) / 2
    haut = H + 36
    for m in marques:
        a = ACCENTS[m]()
        if m in DESSOUS:
            ax = cx if m != '̨' else x1 - 90
            if base in 'CGS' and m == '̧': ax = cx
            p = plus(p, bouge(a, ax, 0))
        else:
            p = plus(p, bouge(a, cx if base != 'J' else x1 - F / 2, haut)); haut += a.bounds[3] + 24
    return p


@lru_cache(None)
def _table():
    g, cmap = {}, {}
    def ajoute(c, p, cale=_cale):
        n = nom_agl(c); g[n] = cale(p); cmap[ord(c)] = n
    for c, f in LETTRES.items(): ajoute(c, f())
    for c, f in CHIFFRES.items(): ajoute(c, f(), _chiffre)
    for c, f in SIGNES.items(): ajoute(c, f())
    for c in ACCENTUEES:
        p = _accentuee(c)
        if p is not None: ajoute(c, p)
    for c, m in ESPACANTS.items():
        a = ACCENTS[m](); ajoute(c, bouge(a, 0, 0 if m in DESSOUS else H - 160))
    g['space'] = (Path(), 240); cmap[0x20] = 'space'; cmap[0xA0] = 'space'
    # les minuscules et les lettres sans capitale à elles tapent la capitale
    for code in list(cmap):
        bas = chr(code).lower()
        if len(bas) == 1 and ord(bas) not in cmap: cmap[ord(bas)] = cmap[code]
    for bas, haut in (('ß', 'ẞ'), ('ı', 'I'), ('ȷ', 'J'), ('ÿ', 'Ÿ')):
        if ord(haut) in cmap: cmap[ord(bas)] = cmap[ord(haut)]
    return g, cmap


GLYPHES, CMAP = _table()


def nom_de(c):
    return CMAP.get(ord(c))


# --- le crénage : sur le blanc réel entre les deux encres

BANDES = list(range(-240, 1000, 20))


@lru_cache(None)
def profil(n):
    p, ch = GLYPHES[n]; g, d = [], []
    for y in BANDES:
        b = dans(p, rect(-5000, y, 5000, y + 20)).bounds if list(p.segments) else None
        if b and b[2] > b[0]: g.append(b[0]); d.append(ch - b[2])
        else: g.append(None); d.append(None)
    return g, d


def _etale(v, f=3):
    out = []
    for i in range(len(v)):
        w = [x for x in v[max(0, i - f):i + f + 1] if x is not None]
        out.append(min(w) if w else None)
    return out


@lru_cache(None)
def crenage_paire(a, b):
    """De combien rapprocher b de a : le plus petit blanc entre les deux encres revient à BLANC, sans dépasser MAXI."""
    if a in NOMS_CHIFFRES or b in NOMS_CHIFFRES or a == 'space' or b == 'space':
        return 0
    da = _etale(profil(a)[1]); gb = _etale(profil(b)[0])
    libres = [x + y for x, y in zip(da, gb) if x is not None and y is not None]
    if not libres:
        return 0
    k = BLANC - min(libres)
    return int(round(max(-MAXI, min(0, k)) / 2) * 2)


NOMS_CHIFFRES = {nom_agl(c) for c in CHIFFRES}


def familles():
    """Les lettres accentuées se crènent comme leur lettre de base."""
    fam = {}
    for code, n in CMAP.items():
        c = chr(code)
        if c != c.upper() or n == 'space':
            continue
        d = unicodedata.normalize('NFD', c)
        base = nom_agl(d[0]) if (len(d) > 1 and d[0] in LETTRES and c not in 'ĽĢĶĻŅŖȘȚ') else n
        fam.setdefault(base, [])
        if n not in fam[base]: fam[base].append(n)
    return fam
