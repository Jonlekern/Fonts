"""Le pont entre la page et la version pure de Kern-Lab.

La version pure (outils/kern-lab/) reste telle quelle : tout ce qui suit
l'appelle de l'extérieur. Les polices entrent et sortent en octets, le reste
se dit en JSON. Toutes les valeurs montrées sont en millièmes de cadratin.
"""
import contextlib
import functools
import io
import os
import tempfile
import unicodedata

import numpy as np
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

import encre
import kern_lab as K
import oeil
import styles

ESSAIS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "essai")  # rangées là par la fabrique
MAISON = "maison"  # la House Recipe, sortie d'une dégustation à l'aveugle
LATIN = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
CYRILLIQUE = "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдежзийклмнопрстуфхцчшщъыьэюя"
ACCENTS = "ÀÁÂÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÖÙÚÛÜàáâäåçèéêëìíîïñòóôöùúûü0123456789"
# Toujours lues avec les lettres d'un mot : sans elles, « AV » passerait pour
# une police à chasse fixe (deux lettres, deux chasses égales).
TEMOINS = "nHoimMlW"
PAS_DES_LIGNES = 15  # millièmes, entre deux lignes du blanc qu'on montre
DE, A, CRAN = -300, 100, 5  # la course de la jauge

# Food Critic. La note est la corrélation entre le crénage que porte une police
# et celui que l'œil lui donnerait avec les mêmes habitudes. Les repères : 107
# polices de maîtres que l'œil n'avait jamais vues, du moins bon au meilleur.
REPERES = (0.475, 0.659, 0.747, 0.791, 0.814, 0.835, 0.853, 0.869, 0.909, 0.925, 0.959)
ETOILES = (0.659, 0.780, 0.835)  # un maître sur dix, un sur quatre, un sur deux est dessous
OUBLIEE = 25  # une paire laissée à zéro où l'œil attend au moins ça


@functools.lru_cache(maxsize=1)
def modele():
    return K.Modele()


def _ouvre(octets):
    return K.ouvre(io.BytesIO(octets))


def _unite(police):
    return police["head"].unitsPerEm / 1000


def _nue(lettre):
    """La lettre sans son accent."""
    return unicodedata.normalize("NFD", lettre)[0]


def _juges(police, lettres):
    """{nom du glyphe: lettre}, pour celles que la police a et que l'œil juge."""
    cmap = police.getBestCmap()
    return {cmap[ord(c)]: c for c in dict.fromkeys(lettres) if ord(c) in cmap and K.se_juge(c)}


@contextlib.contextmanager
def _sur_le_plan(octets, nom="police.otf"):
    """La police posée dans un fichier, le temps d'un calcul."""
    with tempfile.TemporaryDirectory() as dossier:
        chemin = os.path.join(dossier, os.path.basename(nom.replace("\\", "/")) or "police.otf")
        with open(chemin, "wb") as fichier:
            fichier.write(octets)
        yield chemin


# ---------------------------------------------------------------------------
# L'accueil
# ---------------------------------------------------------------------------
def accueille(octets, nom):
    """Ce qu'est la police, et si Kern-Lab sait la prendre."""
    fiche = dict(
        nom=nom, famille=os.path.splitext(nom)[0], style="", poids=400, largeur=5,
        italique=False, signes="", glyphes=0, paires=0, refus=None,
    )
    try:
        police = _ouvre(octets)
        if "kern" in police:
            raise K.PasPourMoi("la police porte une ancienne table kern, que l'outil ne sait pas réécrire")
        noms = police["name"]
        fiche["famille"] = noms.getDebugName(16) or noms.getDebugName(1) or fiche["famille"]
        fiche["style"] = noms.getDebugName(17) or noms.getDebugName(2) or ""
        fiche["italique"] = bool(police["post"].italicAngle) or bool(police["OS/2"].fsSelection & 1)
        fiche["poids"], fiche["largeur"] = police["OS/2"].usWeightClass, police["OS/2"].usWidthClass
        glyphes = K.inventaire(police)
        fiche["glyphes"] = len(glyphes)
        chasses = np.array([police["hmtx"][g][0] for g, t in glyphes.items() if oeil.casse(t[0]) != oeil.AUTRE])
        if len(chasses) and (chasses == np.median(chasses)).mean() > 0.9:
            raise K.PasPourMoi("police à chasse fixe : ses signes doivent rester en colonnes, on ne la crène pas")
        fiche["signes"] = "".join(sorted(chr(c) for c in police.getBestCmap() if 32 <= c < 0xD800))
        fiche["paires"] = int((K.ancien_crenage(police) != 0).sum())
    except Exception as raison:
        fiche["refus"] = str(raison) or repr(raison)
    return fiche


def essais():
    """Les polices à goûter quand on n'a rien apporté."""
    return sorted(os.listdir(ESSAIS))


def essai(nom):
    with open(os.path.join(ESSAIS, os.path.basename(nom)), "rb") as fichier:
        return fichier.read(), dict(nom=nom)


# ---------------------------------------------------------------------------
# Les recettes
# ---------------------------------------------------------------------------
def recettes():
    """Les recettes qui tiennent en trois habitudes : celle de tous les jours,
    et les styles de la version pure. Avec la place de chaque curseur."""
    m = modele()
    cartes = [dict(id="special", en_bref="comme le maître médian", habitudes=list(m.habitudes(50.0, 50.0)), curseurs=[50, 50, 50])]
    for s in styles.connus():
        habitudes = [s.part, s.ampleur, s.profondeur]
        cartes.append(dict(id=s.nom, en_bref=s.en_bref, habitudes=habitudes, curseurs=[round(r) for r in m.rangs(*habitudes)]))
    return cartes


@functools.lru_cache(maxsize=4)
def _lecon(octets, nom):
    with _sur_le_plan(octets, nom) as chemin:
        return K.lecon_d_une_police(chemin)


def _reglages(recette, sauce=None, nom_sauce="reference.otf"):
    """Les réglages de la version pure pour une recette de la page."""
    r = dict(
        minutie=None, vigueur=None, profondeur=None, plafond=None, blanc_mini=None,
        style=None, comme=None, comme_avant=False, table_rase=False, garde_fous=True, essai=False,
    )
    for cle in ("minutie", "vigueur", "profondeur", "plafond", "blanc_mini"):
        if recette.get(cle) is not None:
            r[cle] = float(recette[cle])
    quoi = recette["id"]
    if quoi == MAISON:
        r["style"] = styles.Style("House Recipe", "", *recette["habitudes"])
    elif quoi == "grandma":
        r["comme_avant"] = True
    elif quoi == "sauce":
        if sauce is None:
            raise K.PasPourMoi("il manque la police dont on reprend la sauce")
        try:
            r["comme"] = _lecon(sauce, nom_sauce)
        except (K.PasPourMoi, ValueError) as raison:
            raise K.PasPourMoi(f"{nom_sauce} ne peut pas servir de référence : {raison}") from None
    elif quoi not in ("special", "left"):
        r["style"] = styles.lis(quoi)
    return r


def cuit(octets, nom, recette, sauce=None, nom_sauce="reference.otf"):
    """Crène la police. Rend ses octets et la note de cuisson ; une police
    refusée ressort intacte, avec la raison."""
    try:
        if recette["id"] == "sauce" and sauce == octets:
            raise K.PasPourMoi("c'est la police de référence, on n'y touche pas")
        with _sur_le_plan(octets, nom) as chemin:
            compte_rendu = K.une_police((chemin, _reglages(recette, sauce, nom_sauce)))
            with open(chemin, "rb") as fichier:
                cuite = fichier.read()
    except (K.PasPourMoi, ValueError) as raison:
        compte_rendu = dict(police=nom, refus=str(raison))
    except Exception as accident:
        compte_rendu = dict(police=nom, refus=f"la cuisson a raté ({accident!r})"[:300])
    texte = io.StringIO()
    with contextlib.redirect_stdout(texte):
        K.affiche(compte_rendu)
    if compte_rendu.get("refus"):
        return octets, dict(refus=compte_rendu["refus"], texte=texte.getvalue())
    note = dict(
        refus=None, texte=texte.getvalue(), avant=compte_rendu["paires_avant"], apres=compte_rendu["paires_apres"],
        temoins=compte_rendu["temoins"], conseil=compte_rendu.get("conseil"), inconnu=bool(compte_rendu["hors_du_connu"]),
    )
    if recette["id"] == "left":
        # Leftovers : ce que le dessinateur avait posé reste, le reste vient de la cuisson.
        d_avant, nouveau = K.ancien_crenage(_ouvre(octets)), K.ancien_crenage(_ouvre(cuite))
        cuite = ecris(octets, np.where(d_avant != 0, d_avant, nouveau))
        note["gardees"] = int((d_avant != 0).sum())
        note["texte"] += f"  Leftovers : {note['gardees']} paires d'avant gardées telles quelles, le reste complété\n"
    return cuite, note


def apercu(octets, lettres, recette, sauce=None, nom_sauce="reference.otf"):
    """Le crénage qu'aurait la police entre ces lettres-là, sans la cuire en
    entier : {paire: valeur}. On demande à la version pure un essai où elle ne
    voit que ces lettres, et l'on relève la matrice juste avant qu'elle en
    fasse le bilan. Les recettes qui suivent un autre crénage comptent des parts
    de paires : il leur faut tout l'alphabet, et il leur arrive de garder une
    petite valeur que la vraie cuisson laisse à zéro (une paire sur cent)."""
    quoi, recette = recette["id"], dict(recette)
    voulues = "".join(dict.fromkeys(lettres))
    lues = voulues + TEMOINS
    if quoi in ("grandma", "sauce"):
        lues += LATIN + ACCENTS + (CYRILLIQUE if any("А" <= c <= "я" for c in voulues) else "")
    if quoi == "grandma":
        # Les habitudes se relèvent sur toute la police, pas sur ces lettres.
        recette["id"], sauce, nom_sauce = "sauce", octets, "elle-même"
        try:
            _lecon(octets, nom_sauce)
        except (K.PasPourMoi, ValueError):
            recette["id"] = "special"  # comme la version pure : sans crénage à suivre, le maître médian
    reglages = _reglages(recette, sauce, nom_sauce)
    reglages["essai"] = True
    releve = {}
    d_origine = K.inventaire, K.tient_les_ecarts, K.oeil.regarde

    def ces_lettres(police):
        return _juges(police, lues)

    def regarde(*args, **options):
        releve["vue"] = d_origine[2](*args, **options)
        return releve["vue"]

    def tient(*args):
        releve["matrice"], tenus = d_origine[1](*args)
        return releve["matrice"], tenus

    with _sur_le_plan(octets) as chemin:
        K.inventaire, K.tient_les_ecarts, K.oeil.regarde = ces_lettres, tient, regarde
        try:
            K.crene(chemin, modele(), **reglages)
        finally:
            K.inventaire, K.tient_les_ecarts, K.oeil.regarde = d_origine
    police = _ouvre(octets)
    unite, cmap = _unite(police), police.getBestCmap()
    place = {nom: i for i, nom in enumerate(releve["vue"]["noms"])}
    ou = {c: place[cmap[ord(c)]] for c in voulues if cmap.get(ord(c)) in place}
    valeurs = {a + b: round(float(releve["matrice"][i, j]) / unite) for a, i in ou.items() for b, j in ou.items()}
    if quoi == "left":
        valeurs.update(crenage(octets, voulues))
    return valeurs


# ---------------------------------------------------------------------------
# Lire et écrire
# ---------------------------------------------------------------------------
def crenage(octets, lettres=None):
    """Le crénage que porte une police, entre ces lettres (toutes celles que
    l'œil juge, sans choix) : {paire: valeur}, sans les zéros."""
    police = _ouvre(octets)
    unite, numero = _unite(police), police.getReverseGlyphMap()
    if lettres is None:
        lettres = "".join(chr(c) for c in sorted(police.getBestCmap()))
    signes = _juges(police, lettres)
    places, textes = [numero[g] for g in signes], list(signes.values())
    bloc = K.ancien_crenage(police)[np.ix_(places, places)]
    return {textes[i] + textes[j]: round(float(bloc[i, j]) / unite) for i, j in zip(*np.nonzero(bloc))}


def ecris(octets, matrice):
    """La police avec ce crénage-là (glyphe × glyphe), rangé dans une seule
    table comme le fait la version pure, puis relu : ce doit être le même."""
    police = _ouvre(octets)
    ordre, numero = police.getGlyphOrder(), police.getReverseGlyphMap()
    casses = np.full(len(ordre), -1)
    for nom, texte in K.inventaire(police).items():
        casses[numero[nom]] = oeil.casse(texte[0])
    anciens = {index for liste, _ in K.listes_du_crenage(police) for index in liste}
    ignore = "GPOS" in police and (
        any(police["GPOS"].table.LookupList.Lookup[i].LookupFlag & K.IGNORE_LES_ACCENTS for i in anciens)
        or any(r.FeatureTag == "mark" for r in police["GPOS"].table.FeatureList.FeatureRecord)
    )
    matrice = np.asarray(matrice).astype(int)
    concernes = np.where(matrice.any(axis=1) | matrice.any(axis=0))[0]
    K.remplace_le_crenage(police, K.table_de_paires(
        [ordre[g] for g in concernes], matrice[np.ix_(concernes, concernes)], casses[concernes],
        numero, K.IGNORE_LES_ACCENTS if ignore else 0,
    ))
    sortie = io.BytesIO()
    police.save(sortie)
    if not np.array_equal(K.ancien_crenage(_ouvre(sortie.getvalue())), matrice):
        raise K.PasPourMoi("le crénage écrit ne se relit pas à l'identique")
    return sortie.getvalue()


def sert(octets, retouches):
    """Pose les retouches faites à la main : {paire: valeur}. Une paire de
    lettres nues emmène ses lettres accentuées, du même écart ; une lettre
    accentuée ne se serre pas au point de cogner. Rend la police et le compte."""
    compte = dict(paires=0, accents=0, retenus=0)
    if not retouches:
        return octets, compte
    police = _ouvre(octets)
    unite, numero, cmap = _unite(police), police.getReverseGlyphMap(), police.getBestCmap()
    matrice = K.ancien_crenage(police).astype(int)
    familles = {}
    for c in (chr(c) for c in cmap if K.se_juge(chr(c))):
        familles.setdefault(_nue(c), []).append(c)
    lettres = {c for paire in retouches for n in paire for c in [n, *familles.get(n, [])]}
    signes = _juges(police, sorted(lettres))
    vue = oeil.regarde(police, glyphes=list(signes.items()))
    de_l_encre = encre.Encre(vue, police.getGlyphSet())
    place = {c: vue["noms"].index(nom) for nom, c in signes.items() if nom in vue["noms"]}
    alerte = encre.alerte(vue, unite)
    d_avant = matrice.copy()

    def case(c, d):
        return numero[cmap[ord(c)]], numero[cmap[ord(d)]]

    # Les lettres nues d'abord : une retouche posée sur une lettre accentuée a le dernier mot.
    for paire, valeur in sorted(retouches.items(), key=lambda r: r[0] != _nue(r[0][0]) + _nue(r[0][1])):
        a, b = paire
        if ord(a) not in cmap or ord(b) not in cmap:
            continue
        voulue = round(valeur * unite)
        ecart = voulue - int(d_avant[case(a, b)])
        matrice[case(a, b)] = voulue
        compte["paires"] += 1
        if a != _nue(a) or b != _nue(b):
            continue
        for c in familles.get(a, [a]):
            for d in familles.get(b, [b]):
                if c + d == paire:
                    continue
                avant = int(d_avant[case(c, d)])
                nouvelle = avant + ecart
                if ecart < 0 and c in place and d in place:
                    while nouvelle < avant and de_l_encre.blanc(place[c], place[d], nouvelle) < alerte:
                        nouvelle = min(avant, nouvelle + round(K.PAS * unite))
                    compte["retenus"] += nouvelle != avant + ecart
                matrice[case(c, d)] = nouvelle
                compte["accents"] += 1
    return ecris(octets, matrice), compte


# ---------------------------------------------------------------------------
# Ce qu'on montre
# ---------------------------------------------------------------------------
def dessins(octets, lettres):
    """Le dessin de ces lettres, pour l'écran : {lettre: [chasse, chemin, bord
    gauche, bord droit, haut, bas]}, les bords toutes les 15 millièmes depuis la
    ligne de base."""
    police = _ouvre(octets)
    jeu, cmap, unite = police.getGlyphSet(), police.getBestCmap(), _unite(police)
    lignes = np.arange(5, 1400, PAS_DES_LIGNES) * unite
    resultat = {}
    for c in dict.fromkeys(lettres):
        if ord(c) not in cmap:
            continue
        nom = cmap[ord(c)]
        plume = SVGPathPen(jeu, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        jeu[nom].draw(TransformPen(plume, (1 / unite, 0, 0, 1 / unite, 0, 0)))
        bornes = BoundsPen(jeu)
        jeu[nom].draw(bornes)
        bas, haut = (round(bornes.bounds[k] / unite) for k in (1, 3)) if bornes.bounds else (0, 0)
        gauche, droite = oeil.profil(oeil.contour(jeu, nom), lignes, 0.0)
        bords = [[None if abs(v) > 9e4 else round(float(v) / unite) for v in cote] for cote in (gauche, droite)]
        while bords[0] and bords[0][-1] is None:
            bords[0].pop(), bords[1].pop()
        resultat[c] = [round(police["hmtx"][nom][0] / unite, 1), plume.getCommands(), *bords, haut, bas]
    return dict(lettres=resultat)


def _vue_de(octets, lettres):
    police = _ouvre(octets)
    vue = oeil.regarde(police, glyphes=list(_juges(police, lettres).items()))
    return police, vue, encre.Encre(vue, police.getGlyphSet())


def blanc(octets, a, b):
    """Le blanc au plus étroit entre deux lettres, pour chaque cran de la
    jauge, et le plus petit que Kern-Lab laisserait."""
    police, vue, de_l_encre = _vue_de(octets, a + b + "nн")
    unite, cmap = _unite(police), police.getBestCmap()
    crans = range(DE, A + 1, CRAN)
    mini = K.blanc_mini_par_defaut(K.blanc_entre_deux_n(vue, de_l_encre, cmap), unite) / unite
    blancs = None
    if cmap.get(ord(a)) in vue["noms"] and cmap.get(ord(b)) in vue["noms"]:
        i, j = vue["noms"].index(cmap[ord(a)]), vue["noms"].index(cmap[ord(b)])
        blancs = [round(float(de_l_encre.blanc(i, j, k * unite)) / unite, 1) for k in crans]
    return dict(de=DE, pas=CRAN, blancs=blancs, mini=round(float(mini), 1))


def _paires_des_mots(police, mots):
    """{paire: (mot, place)} pour les mots que la police sait écrire."""
    cmap, trouvees = police.getBestCmap(), {}
    for mot in mots:
        if all(ord(c) in cmap for c in mot):
            for i in range(len(mot) - 1):
                trouvees.setdefault(mot[i:i + 2], (mot, i))
    return trouvees


def a_gouter(crue, cuite, mots, gros=6, serrees=3):
    """Sous-Chef : les paires à vérifier, avec leurs valeurs. Celles que la
    cuisson a le plus changées, puis celles qu'elle laisse le plus serrées."""
    paires = _paires_des_mots(_ouvre(crue), mots)
    lettres = "".join(dict.fromkeys("".join(paires)))
    if not lettres:
        return []
    avant, apres = crenage(crue, lettres), crenage(cuite, lettres)
    police, vue, de_l_encre = _vue_de(cuite, lettres)
    unite, cmap = _unite(police), police.getBestCmap()
    place = {c: vue["noms"].index(cmap[ord(c)]) for c in lettres if cmap[ord(c)] in vue["noms"]}
    fiches = []
    for paire, (mot, i) in paires.items():
        if paire[0] in place and paire[1] in place:
            v = apres.get(paire, 0)
            b = de_l_encre.blanc(place[paire[0]], place[paire[1]], v * unite) / unite
            fiches.append(dict(paire=paire, mot=mot, place=i, avant=avant.get(paire, 0), valeur=v, blanc=round(float(b))))
    changees = sorted((f for f in fiches if abs(f["valeur"] - f["avant"]) >= CRAN), key=lambda f: -abs(f["valeur"] - f["avant"]))[:gros]
    vues = {f["paire"] for f in changees}
    pres = [f for f in sorted(fiches, key=lambda f: f["blanc"]) if f["valeur"] < 0 and f["paire"] not in vues][:serrees]
    return [dict(f, pourquoi="Gros changement") for f in changees] + [dict(f, pourquoi="Parmi les plus serrées") for f in pres]


def ou_regarder(octets, mots, combien=9):
    """Chef : où sont les trous et les bosses, sans dire combien."""
    paires = _paires_des_mots(_ouvre(octets), mots)
    lettres = "".join(dict.fromkeys("".join(paires)))
    if not lettres:
        return []
    la, voulu = crenage(octets, lettres), apercu(octets, lettres, {"id": "special"})
    ecarts = sorted(((voulu.get(p, 0) - la.get(p, 0), p) for p in paires), key=lambda e: -abs(e[0]))
    return [
        dict(paire=p, mot=paires[p][0], place=paires[p][1], pourquoi="Trop de blanc" if e < 0 else "Trop serré")
        for e, p in ecarts[:combien] if abs(e) >= 2 * CRAN
    ]


# ---------------------------------------------------------------------------
# Le critique
# ---------------------------------------------------------------------------
def critique(octets, mots=(), combien=8):
    """Ce que vaut le crénage que porte une police : suit-il ses formes ?

    L'œil le refait avec les habitudes de la police elle-même, et l'on regarde
    si les deux vont ensemble. Fort ou doux, peu importe. Entre lettres
    seulement, dans les blocs de casses que le dessinateur a travaillés.

    `mots` : les paires qu'on y trouve passent devant, parmi celles à reprendre.
    Un trou dans « Ta » compte plus que dans « YJ », que personne n'écrit."""
    police = _ouvre(octets)
    unite, numero, cmap = _unite(police), police.getReverseGlyphMap(), police.getBestCmap()
    latin = all(ord(c) in cmap for c in LATIN)
    _, vue, de_l_encre = _vue_de(octets, LATIN if latin else CYRILLIQUE + LATIN)
    places = [numero[nom] for nom in vue["noms"]]
    pose = K.ancien_crenage(police)[np.ix_(places, places)].astype(float)
    habitudes = K.habitudes_de(pose, vue["cat"], vue["xh"], K.creux_des_paires(vue))
    if habitudes is None:
        return dict(etoiles=None, raison="cette police n'a pas assez de crénage entre ses lettres pour qu'on la note")
    m = modele()
    part, ampleur, fond = habitudes
    attendu = K.juge(vue, m, part, ampleur, m.habitudes(50.0, 50.0)[2] if fond is None else fond)
    bloc = vue["cat"][:, None] * 4 + vue["cat"][None, :]
    notees = np.zeros(pose.shape, dtype=bool)
    for b in np.unique(bloc):
        notees |= (bloc == b) & ((pose[bloc == b] != 0).mean() > 0.01)
    a, e = pose / unite, attendu / unite
    if not notees.any() or a[notees].std() == 0 or e[notees].std() == 0:
        return dict(etoiles=None, raison="son crénage est le même partout : il n'y a rien à comparer")
    note = float(np.corrcoef(a[notees], e[notees])[0, 1])
    textes = vue["chars"]
    ecarts = np.where(notees, np.abs(a - e), 0)
    ecrites = set(_paires_des_mots(police, mots))
    rang = np.array([[1.0 if a + b in ecrites or not ecrites else 0.2 for b in textes] for a in textes])
    pires = np.argsort(-ecarts * rang, axis=None)[:combien]
    plats = [
        dict(paire=textes[i] + textes[j], valeur=round(float(a[i, j])), attendue=round(float(e[i, j]) / CRAN) * CRAN)
        for i, j in zip(*np.unravel_index(pires, ecarts.shape)) if ecarts[i, j] >= 2 * CRAN
    ]
    return dict(
        etoiles=sum(note >= seuil for seuil in ETOILES),
        note=round(note, 3),
        mieux_que=round(float(np.interp(note, REPERES, range(0, 101, 10)))),
        crenees=int((pose != 0).sum()),
        oubliees=int((notees & (pose == 0) & (np.abs(e) >= OUBLIEE)).sum()),
        cognent=len(de_l_encre.qui_se_cognent(pose, encre.alerte(vue, unite), pose < 0)),
        plats=plats,
        latin=latin,
    )


# ---------------------------------------------------------------------------
# Le contrôle sanitaire
# ---------------------------------------------------------------------------
class _DeLEncre(Exception):
    """Le glyphe a un tracé : inutile de le dessiner jusqu'au bout."""


class _Goutte(BasePen):
    def _moveTo(self, _):
        raise _DeLEncre


def _sorte(texte):
    if not texte:
        return "autre"
    genre = unicodedata.category(texte)
    if genre[0] == "L" and len(unicodedata.normalize("NFD", texte)) > 1:
        return "accent"
    return {"Lu": "cap", "Lt": "cap", "Ll": "bas", "Nd": "chiffre", "Nl": "chiffre", "No": "chiffre"}.get(genre, "special")


SORTES = ("cap", "bas", "accent", "chiffre", "special", "autre")


def _textes(police):
    """{nom du glyphe: son caractère}, le premier s'il en a plusieurs."""
    textes = {}
    for code, nom in sorted(police.getBestCmap().items()):
        textes.setdefault(nom, chr(code))
    return textes


def etal(octets):
    """Tous les dessins de la police, rangés par sorte, même ceux qu'aucune
    touche ne donne (ligatures, lettres alternatives). Les vides n'y sont pas."""
    police = _ouvre(octets)
    jeu, textes = police.getGlyphSet(), _textes(police)
    signes = []
    for nom in police.getGlyphOrder():
        if nom == ".notdef":
            continue
        try:
            jeu[nom].draw(_Goutte(jeu))
        except _DeLEncre:
            texte = textes.get(nom, "")
            signes.append(dict(nom=nom, texte=texte, sorte=_sorte(texte)))
    return sorted(signes, key=lambda s: (SORTES.index(s["sorte"]), s["texte"]))


def loupe(octets, noms):
    """{nom du glyphe: [chemin, chasse, [gauche, bas, droite, haut]]}, en millièmes."""
    police = _ouvre(octets)
    jeu, unite, dessins = police.getGlyphSet(), _unite(police), {}
    for nom in noms:
        if nom not in jeu:
            continue
        plume, bornes = SVGPathPen(jeu, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip(".")), BoundsPen(jeu)
        jeu[nom].draw(TransformPen(plume, (1 / unite, 0, 0, 1 / unite, 0, 0)))
        jeu[nom].draw(bornes)
        dessins[nom] = [plume.getCommands(), round(police["hmtx"][nom][0] / unite, 1), [round(v / unite, 1) for v in bornes.bounds or (0, 0, 0, 0)]]
    return dessins


def rapport(octets, cercles, traits=None):
    """Ce qu'il faut pour corriger : chaque cercle dans les unités de la police,
    avec les points du tracé qu'il entoure.

    `cercles` : {nom du glyphe: [{x, y, d, note}]}, en millièmes, d le diamètre.
    `traits` : {nom du glyphe: [{t, g, note}]}, t la suite x, y, x, y… et g l'épaisseur."""
    police = _ouvre(octets)
    jeu, unite, textes = police.getGlyphSet(), _unite(police), _textes(police)
    rond = lambda v: round(v) if abs(v - round(v)) < 1e-6 else round(v, 2)  # noqa: E731
    signes = {}
    for nom, poses in cercles.items():
        plume = DecomposingRecordingPen(jeu)
        jeu[nom].draw(plume)
        points, contour = [], -1
        for geste, arguments in plume.value:
            if geste == "moveTo":
                contour, debut = contour + 1, len(points)
            elif geste == "closePath" and len(points) - debut > 1 and points[-1][0] == points[debut][0]:
                points.pop()  # le tracé revient à son départ : c'est le même point
            for k, q in enumerate(arguments):
                if q is not None:
                    points.append((q, "sommet" if k == len(arguments) - 1 else "poignee", contour))
        fiche = dict(
            texte=textes.get(nom, ""), code=f"U+{ord(textes[nom]):04X}" if nom in textes else None,
            pieces=police["glyf"][nom].getComponentNames(police["glyf"]) if "glyf" in police else [], cercles=[],
            traits=[dict(epaisseur=round(q["g"] * unite), note=q.get("note", ""), points=[[round(v * unite) for v in q["t"][i:i + 2]] for i in range(0, len(q["t"]), 2)]) for q in (traits or {}).get(nom, [])],
        )
        for c in poses:
            x, y, d = (c[k] * unite for k in "xyd")
            fiche["cercles"].append(dict(
                centre=[round(x), round(y)], diametre=round(d), note=c["note"],
                points=[dict(en=[rond(q[0]), rond(q[1])], sorte=sorte, contour=n) for q, sorte, n in points if (q[0] - x) ** 2 + (q[1] - y) ** 2 <= d * d / 4],
            ))
        signes[nom] = fiche
    return dict(unites_par_em=police["head"].unitsPerEm, signes=signes)


def extrait(octets, noms):
    """La police réduite à ces glyphes et à leurs pièces, pour montrer un défaut
    sans donner toute la police. Les dessins, les chasses et les noms ne bougent pas."""
    from fontTools import subset  # long à charger, et rarement utile
    police = _ouvre(octets)
    choix = subset.Options()
    choix.set(glyph_names=True, notdef_outline=True, name_IDs=["*"], name_languages=["*"], layout_features=[], hinting=True, recalc_timestamp=False)
    choix.drop_tables += ["GPOS", "GSUB", "GDEF", "kern"]
    coupe = subset.Subsetter(choix)
    coupe.populate(glyphs=noms)
    coupe.subset(police)
    sortie = io.BytesIO()
    police.save(sortie)
    return sortie.getvalue(), dict(glyphes=police.getGlyphOrder())
