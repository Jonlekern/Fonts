"""
L'œil de Kern Lab : ce qu'il voit d'une paire de signes.

L'œil ne lit pas le nom des lettres. Il regarde leur dessin, et rien d'autre :

1. Il découpe la hauteur de la police en 38 bandes horizontales, calées sur la
   police elle-même et non sur le cadratin : 8 sous la ligne de base, 16 dans
   la hauteur d'x, 8 entre la hauteur d'x et celle des capitales, 6 au-dessus.
2. Dans chaque bande il note où commence l'encre à gauche du signe et où elle
   finit à droite. Quatre lignes par bande, on garde la plus saillante : un
   empattement fin ne passe pas entre deux lignes. L'italique est redressé
   d'abord, et sa pente est mesurée sur le dessin : l'angle que déclare le
   fichier est trop souvent faux.
3. Pour une paire, il en tire l'écart bande par bande, compté à partir du
   « fût à fût » : le blanc que le dessinateur a mis entre deux n.

Toutes les mesures sont en hauteurs d'x : une police dessinée sur 1000 ou sur
2048 unités donne les mêmes chiffres.
"""
import math
import unicodedata

import numpy as np
from fontTools.pens.recordingPen import DecomposingRecordingPen

# ---------------------------------------------------------------------------
# La grille de lecture
# ---------------------------------------------------------------------------
BANDES_PAR_ZONE = (8, 16, 8, 6)
NB_BANDES = sum(BANDES_PAR_ZONE)  # 38
LIGNES_PAR_BANDE = 4

SOUS_LA_LIGNE = slice(0, 8)
HAUTEUR_D_X = slice(8, 24)
VERS_LES_CAPITALES = slice(24, 32)
AU_DESSUS = slice(32, 38)
MILIEU_DES_X = slice(12, 20)  # la moitié centrale de la hauteur d'x, là où un fût est droit

PLAFOND_ECART = 1.2  # un écart ne compte jamais au-delà de 1,2 hauteur d'x
PLAFOND_FLANC = 0.6
SANS_VIS_A_VIS = PLAFOND_ECART - 0.01  # un écart rangé au plafond : dans cette bande, les deux signes ne se font pas face
PLAFOND_DU_CREUX = 0.3  # un creux ne compte pas plus profond que le plus petit écart, plus 0,3 hauteur d'x

# Les quatre casses que l'œil distingue. C'est la seule chose qu'il sait d'un
# signe en dehors de son dessin.
MINUSCULE, CAPITALE, CHIFFRE, AUTRE = 0, 1, 2, 3
NOMS_DES_CASSES = ("minuscule", "capitale", "chiffre", "ponctuation")

NB_TRAITS = 3 * NB_BANDES + 14 + 16 + 8 + 4 + 8  # 164

# Les capitales dont le bord gauche est un fût droit, latines puis cyrilliques :
# c'est sur elles qu'on mesure la pente de la police.
FUTS_DROITS = "BDEFHIKLNPR" + "ВГЕКНПРШ"
# Les capitales dont un flanc est un fût droit : c'est sur elles qu'on lit
# l'approche des capitales, un flanc après l'autre.
DROITES_A_GAUCHE = "BDEFHIKLMNPR" + "ВГЕКНПРШ"
DROITES_A_DROITE = "HIMN" + "НИМПШ"
# D'un fût à l'autre, la pente mesurée ne varie pas de plus de 0,008 chez les
# maîtres (708 polices). Au-delà de 0,05 (3°), ce ne sont pas des fûts.
FUTS_EN_DESACCORD = 0.05


def casse(caractere):
    categorie = unicodedata.category(caractere)
    if categorie == "Ll":
        return MINUSCULE
    if categorie == "Lu":
        return CAPITALE
    if categorie[0] == "N":
        return CHIFFRE
    return AUTRE


# ---------------------------------------------------------------------------
# Du contour au profil
# ---------------------------------------------------------------------------
def contour(glyphes, nom):
    """Le dessin d'un glyphe : la liste de ses contours fermés, courbes aplaties,
    composants compris. Chaque contour est un tableau de points (x, y) dont le
    dernier répète le premier."""
    plume = DecomposingRecordingPen(glyphes)
    glyphes[nom].draw(plume)

    contours = []
    points = []
    for operation, arguments in plume.value:
        if operation == "moveTo":
            points = [arguments[0]]
        elif operation == "lineTo":
            points.append(arguments[0])
        elif operation == "curveTo":  # courbe de Bézier cubique, en 8 segments
            if len(arguments) == 3:
                p0 = points[-1]
                p1, p2, p3 = arguments
                for k in range(1, 9):
                    t = k / 8
                    m = 1 - t
                    points.append((
                        m**3 * p0[0] + 3 * m * m * t * p1[0] + 3 * m * t * t * p2[0] + t**3 * p3[0],
                        m**3 * p0[1] + 3 * m * m * t * p1[1] + 3 * m * t * t * p2[1] + t**3 * p3[1],
                    ))
        elif operation == "qCurveTo":  # courbe TrueType, 6 segments par arc
            controles = list(arguments)
            if controles[-1] is None:
                # Un contour sans aucun point posé sur la courbe (le o de
                # certaines polices) : il passe par le milieu de deux points
                # de contrôle voisins. On part de l'un de ces milieux.
                controles.pop()
                depart = (
                    (controles[-1][0] + controles[0][0]) / 2,
                    (controles[-1][1] + controles[0][1]) / 2,
                )
                points = [depart]
                controles.append(depart)
            p0 = points[-1]
            for i in range(len(controles) - 1):
                c = controles[i]
                if i == len(controles) - 2:
                    fin = controles[i + 1]
                else:  # entre deux points de contrôle, le point de la courbe est au milieu
                    fin = ((c[0] + controles[i + 1][0]) / 2, (c[1] + controles[i + 1][1]) / 2)
                for k in range(1, 7):
                    t = k / 6
                    m = 1 - t
                    points.append((
                        m * m * p0[0] + 2 * m * t * c[0] + t * t * fin[0],
                        m * m * p0[1] + 2 * m * t * c[1] + t * t * fin[1],
                    ))
                p0 = fin
        elif operation in ("closePath", "endPath"):
            if len(points) > 2:
                ferme = np.array(points + [points[0]], dtype=float)
                x, y = ferme[:, 0], ferme[:, 1]
                aire = abs(float((x[:-1] * y[1:] - x[1:] * y[:-1]).sum())) / 2
                if aire >= 0.5:  # un contour sans surface ne laisse pas d'encre
                    contours.append(ferme)
            points = []
    return contours


def bornes(contours):
    """Le rectangle qui contient le dessin : (x min, y min, x max, y max)."""
    points = np.concatenate(contours)
    return (*points.min(axis=0), *points.max(axis=0))


def profil(contours, hauteurs, pente):
    """Pour chaque hauteur : l'encre la plus à gauche, l'encre la plus à droite.

    On lit les contours eux-mêmes, sans reconstruire de surface : un contour
    qui se recoupe ou deux contours qui se chevauchent (c'est courant dans les
    polices tirées d'une police variable) ne trompent pas la lecture.

    `pente` redresse l'italique (tangente de l'angle). Une hauteur sans encre
    garde les valeurs +100000 et -100000.
    """
    gauche = np.full(len(hauteurs), 1e5)
    droite = np.full(len(hauteurs), -1e5)
    h = hauteurs[None, :]
    for points in contours:
        x = points[:, 0] - points[:, 1] * pente
        y = points[:, 1]
        monte = y[:-1] != y[1:]  # un segment horizontal ne coupe aucune ligne
        if not monte.any():
            continue
        xa, ya = x[:-1][monte, None], y[:-1][monte, None]
        xb, yb = x[1:][monte, None], y[1:][monte, None]
        touche = (h >= np.minimum(ya, yb)) & (h <= np.maximum(ya, yb))
        coupe = xa + (h - ya) * (xb - xa) / (yb - ya)
        gauche = np.minimum(gauche, np.where(touche, coupe, 1e5).min(axis=0))
        droite = np.maximum(droite, np.where(touche, coupe, -1e5).max(axis=0))
    return gauche, droite


def traits_d_encre(contours, niveau, verticale=False):
    """Les traits d'encre que coupe une ligne droite : la liste de leurs (début, fin).

    La ligne est horizontale à la hauteur `niveau`, ou verticale à l'abscisse
    `niveau`. On compte comme le fait un écran : chaque contour traversé en
    montant ajoute un, en descendant retire un, et il y a de l'encre tant que
    le compte n'est pas nul.
    """
    traversees = []
    for points in contours:
        le_long, en_travers = (points[:, 1], points[:, 0]) if verticale else (points[:, 0], points[:, 1])
        a, b = en_travers[:-1], en_travers[1:]
        monte = (a <= niveau) & (niveau < b)
        descend = (b <= niveau) & (niveau < a)
        for sens, choisis in ((1, monte), (-1, descend)):
            ou = le_long[:-1][choisis] + (niveau - a[choisis]) * (le_long[1:][choisis] - le_long[:-1][choisis]) / (
                b[choisis] - a[choisis]
            )
            traversees += [(float(position), sens) for position in ou]
    traversees.sort()
    traits = []
    compte = 0
    for position, sens in traversees:
        if compte == 0:
            debut = position
        compte += sens
        if compte == 0 and position > debut:
            traits.append((debut, position))
    return traits


def pente_des_futs(dessins, hauteur_capitales):
    """La pente d'une police (la tangente de son angle), mesurée sur ses capitales.

    Pour chaque capitale à fût droit : de combien le bord gauche avance entre
    le quart et les trois quarts de la hauteur. On garde la médiane.

    Rend None s'il y a moins de trois fûts à mesurer, ou si les fûts ne sont
    pas d'accord entre eux : dans une gothique, le bord gauche d'une capitale
    n'est pas un fût, et ce qu'on y mesure n'est pas une pente.
    """
    hauteurs = np.array([0.25, 0.75]) * hauteur_capitales
    pentes = []
    for dessin in dessins:
        gauche, _ = profil(dessin, hauteurs, 0.0)
        if (gauche < 1e4).all():
            pentes.append((gauche[1] - gauche[0]) / (hauteurs[1] - hauteurs[0]))
    if len(pentes) < 3:
        return None
    mediane = float(np.median(pentes))
    if float(np.median(np.abs(np.array(pentes) - mediane))) > FUTS_EN_DESACCORD:
        return None
    return mediane


def blanc_d_un_flanc(marges, hauteur_x):
    """Le blanc moyen entre le flanc d'un signe et le bord de sa chasse.

    `marges` : la marge du signe bande par bande (NaN là où il n'a pas d'encre).
    Un creux profond ne compte pas tout entier : chaque bande est plafonnée à
    la plus petite marge, plus la moitié du plafond du creux (un flanc, c'est
    la moitié d'une paire). Rend NaN pour un signe sans encre.
    """
    avec_encre = marges[np.isfinite(marges)]
    if not len(avec_encre):
        return float("nan")
    return float(np.minimum(avec_encre, avec_encre.min() + PLAFOND_DU_CREUX / 2 * hauteur_x).mean())


def hauteurs_de_lecture(hauteur_x, hauteur_capitales):
    """Les 152 lignes de lecture (38 bandes de 4 lignes), du bas vers le haut."""
    zones = (
        (-0.5 * hauteur_x, 0.0),
        (0.0, hauteur_x),
        (hauteur_x, hauteur_capitales),
        (hauteur_capitales, hauteur_capitales + 0.5 * hauteur_x),
    )
    lignes = []
    for (bas, haut), bandes in zip(zones, BANDES_PAR_ZONE):
        nombre = bandes * LIGNES_PAR_BANDE
        pas = (haut - bas) / nombre
        lignes.append(bas + pas * (np.arange(nombre) + 0.5))
    return np.concatenate(lignes)


# ---------------------------------------------------------------------------
# Regarder une police
# ---------------------------------------------------------------------------
def regarde(police, signes=None, glyphes=None):
    """Les profils de tous les signes d'une police, et ses mesures d'ensemble.

    `police` est une fontTools.ttLib.TTFont. `signes` limite la lecture à
    certains caractères ; par défaut : lettres, chiffres, ponctuation, symboles.
    `glyphes` désigne les glyphes par leur nom, pour lire aussi ceux qui n'ont
    pas de code (variantes, ligatures) : une liste de (nom du glyphe, caractère
    qui lui prête sa casse).

    Rend un dictionnaire :
      chars, noms      les caractères lus et leurs glyphes
      G, D             marge gauche et marge droite de chaque signe, bande par
                       bande (NaN là où le signe n'a pas d'encre)
      adv, encre       chasse et largeur d'encre
      cat              la casse de chaque signe
      police           huit mesures d'ensemble (voir plus bas)
      xh, ch           hauteur d'x et hauteur des capitales
      d, lsb, rsb      le fût à fût (blanc entre deux n) et ses deux moitiés
      lsb_cap, rsb_cap l'approche des capitales, lue sur les capitales droites
      pente            la pente mesurée sur le dessin (tangente de l'angle), et
      pente_declaree   celle que déclare le fichier
    """
    cmap = police.getBestCmap()
    jeu_de_glyphes = police.getGlyphSet()
    chasses = police["hmtx"]

    def dessin(nom):
        try:
            return contour(jeu_de_glyphes, nom)
        except Exception:
            return None

    def reference(candidats):
        """Le premier signe présent parmi les candidats (latin d'abord, cyrillique ensuite)."""
        for caractere in candidats:
            if ord(caractere) in cmap:
                forme = dessin(cmap[ord(caractere)])
                if forme:
                    return cmap[ord(caractere)], forme
        raise ValueError("aucun signe de référence parmi " + candidats)

    _, forme_H = reference("HНI")
    _, forme_x = reference("xхzn")
    glyphe_n, forme_n = reference("nпнH")
    glyphe_o, forme_o = reference("oоO")

    hauteur_capitales = bornes(forme_H)[3]
    hauteur_x = bornes(forme_x)[3]
    if hauteur_x > 0.92 * hauteur_capitales:
        # une police tout en capitales : on lui prête une hauteur d'x
        hauteur_x = 0.70 * hauteur_capitales

    # La pente se mesure sur le dessin. L'angle que déclare le fichier ne sert
    # que de repli : il est faux dans plus d'une police (des italiques qui se
    # disent droits, un angle recopié d'une autre graisse).
    pente_declaree = math.tan(math.radians(-police["post"].italicAngle))
    futs = [dessin(cmap[ord(c)]) for c in FUTS_DROITS if ord(c) in cmap]
    pente = pente_des_futs([f for f in futs if f], hauteur_capitales)
    if pente is None:
        pente = pente_declaree
    lignes = hauteurs_de_lecture(hauteur_x, hauteur_capitales)

    def marges(nom, forme=None):
        """Marge gauche et marge droite d'un glyphe dans chacune des 38 bandes."""
        forme = forme if forme is not None else dessin(nom)
        if not forme:
            return None
        gauche, droite = profil(forme, lignes, pente)
        chasse = chasses[nom][0]
        gauche = np.where(gauche < 1e4, gauche, np.inf)
        droite = np.where(droite > -1e4, chasse - droite, np.inf)
        # dans chaque bande, la ligne où l'encre s'avance le plus
        gauche = gauche.reshape(NB_BANDES, LIGNES_PAR_BANDE).min(axis=1)
        droite = droite.reshape(NB_BANDES, LIGNES_PAR_BANDE).min(axis=1)
        return (
            np.where(np.isfinite(gauche), gauche, np.nan),
            np.where(np.isfinite(droite), droite, np.nan),
            chasse,
        )

    # Le fût à fût : le blanc entre deux n, mesuré au milieu de la hauteur d'x.
    gauche_n, droite_n, chasse_n = marges(glyphe_n, forme_n)
    approche_gauche = float(np.nanmedian(gauche_n[MILIEU_DES_X]))
    approche_droite = float(np.nanmedian(droite_n[MILIEU_DES_X]))
    fut_a_fut = approche_gauche + approche_droite

    def approche_des_capitales(droites, cote):
        """Le blanc du flanc des capitales droites (0 : le gauche, 1 : le droit) : la médiane."""
        blancs = []
        for caractere in droites:
            lu = marges(cmap[ord(caractere)]) if ord(caractere) in cmap else None
            if lu is not None:
                blancs.append(blanc_d_un_flanc(lu[cote], hauteur_x))
        return float(np.nanmedian(blancs))

    # Les capitales ont leur propre rythme : on le lit sur elles, sur toute leur
    # hauteur. Il y a toujours de quoi lire : le H, le Н ou le I qui a donné la
    # hauteur des capitales est une capitale droite des deux côtés.
    approche_gauche_des_capitales = approche_des_capitales(DROITES_A_GAUCHE, 0)
    approche_droite_des_capitales = approche_des_capitales(DROITES_A_DROITE, 1)

    def epaisseur(traits, lequel):
        """L'épaisseur du premier (0) ou du dernier (-1) des traits coupés."""
        return traits[lequel][1] - traits[lequel][0] if traits else float("nan")

    # Le fût du n, puis le plein et le délié du o : la graisse et le contraste.
    fut = epaisseur(traits_d_encre(forme_n, 0.5 * hauteur_x), 0)
    x_min, y_min, x_max, y_max = bornes(forme_o)
    plein = epaisseur(traits_d_encre(forme_o, (y_min + y_max) / 2), 0)
    delie = epaisseur(traits_d_encre(forme_o, (x_min + x_max) / 2, verticale=True), -1)  # le trait du haut
    if plein and plein == plein and delie == delie:
        contraste = float(np.clip(delie / plein, 0.05, 1.5))
    else:
        contraste = 1.0

    # L'empattement : de combien le n s'élargit sur la ligne de base.
    largeur_n = chasse_n - gauche_n - droite_n
    empattement = float(np.nan_to_num(
        (largeur_n[HAUTEUR_D_X][0] - np.nanmedian(largeur_n[MILIEU_DES_X])) / hauteur_x
    ))

    chasse_o = chasses[glyphe_o][0]
    mesures = np.nan_to_num(
        np.array(
            [
                hauteur_capitales / hauteur_x,
                fut_a_fut / hauteur_x,
                fut / hauteur_x,
                chasse_n / hauteur_x,
                chasse_o / hauteur_x,
                contraste,
                empattement,
                pente,
            ],
            dtype=np.float32,
        ),
        nan=0.0,
    )

    if glyphes is None:
        if signes is None:
            signes = [chr(code) for code in sorted(cmap) if unicodedata.category(chr(code))[0] in "LNPS"]
        glyphes = [(cmap[ord(c)], c) for c in signes if ord(c) in cmap]
    chars, noms, G, D, adv = [], [], [], [], []
    for nom, caractere in glyphes:
        lu = marges(nom)
        if lu is None:
            continue
        chars.append(caractere)
        noms.append(nom)
        G.append(lu[0])
        D.append(lu[1])
        adv.append(lu[2])
    G = np.array(G)
    D = np.array(D)
    adv = np.array(adv, dtype=float)
    plus_petite_marge_gauche = np.nan_to_num(np.nanmin(np.where(np.isfinite(G), G, np.inf), axis=1))
    plus_petite_marge_droite = np.nan_to_num(np.nanmin(np.where(np.isfinite(D), D, np.inf), axis=1))

    return dict(
        chars=chars,
        noms=noms,
        G=G,
        D=D,
        adv=adv,
        encre=adv - plus_petite_marge_gauche - plus_petite_marge_droite,
        cat=np.array([casse(c) for c in chars]),
        police=mesures,
        xh=float(hauteur_x),
        ch=float(hauteur_capitales),
        d=float(fut_a_fut),
        lsb=approche_gauche,
        rsb=approche_droite,
        lsb_cap=approche_gauche_des_capitales,
        rsb_cap=approche_droite_des_capitales,
        pente=pente,
        pente_declaree=pente_declaree,
    )


# ---------------------------------------------------------------------------
# Regarder une paire
# ---------------------------------------------------------------------------
def approches(vue):
    """L'approche depuis laquelle on compte chaque signe : (à gauche, à droite).

    Celle des capitales pour une capitale, celle du n pour tous les autres.
    Entre deux capitales droites comme entre deux n, l'écart est donc nul.
    """
    capitale = vue["cat"] == CAPITALE
    return (
        np.where(capitale, vue["lsb_cap"], vue["lsb"]),
        np.where(capitale, vue["rsb_cap"], vue["rsb"]),
    )


def traits(vue, i):
    """Ce que l'œil voit du signe numéro i suivi de chacun des signes de la police.

    Chaque signe est compté depuis l'approche de sa casse (voir approches) :
    si un dessinateur écarte toutes ses capitales d'un même pas, l'œil voit
    les mêmes paires.

    Rend une ligne de 164 nombres par paire :
      38  l'écart entre les deux signes, bande par bande, compté depuis l'approche de chacun
      38  le flanc droit du premier signe (par rapport à son approche)
      38  le flanc gauche du second (par rapport à la sienne)
      14  des résumés : le plus petit écart (partout, puis zone par zone), où il
          se trouve, le plus petit écart vu en biais, les écarts moyens, la part
          de la hauteur où les deux signes se font face, le blanc par zone
      16  le type de la paire (casse du premier × casse du second)
       8  la casse de chacun
       4  la chasse de chacun (entre ses deux approches, plus le fût à fût) et
          sa largeur d'encre
       8  les mesures de la police (proportions, rythme, graisse, contraste,
          empattement, pente)
    """
    xh = vue["xh"]
    G = vue["G"]
    D = vue["D"]
    nombre = len(G)
    droite_i = D[i]
    approche_gauche, approche_droite = approches(vue)
    blanc_de_reference = approche_droite[i] + approche_gauche  # celui de chaque paire

    ecart = (droite_i[None, :] + G - blanc_de_reference[:, None]) / xh
    face_a_face = np.isfinite(ecart)
    ecart_ou_infini = np.where(face_a_face, ecart, np.inf)
    ecart_borne = np.clip(np.where(face_a_face, ecart, PLAFOND_ECART), -1, PLAFOND_ECART)

    flanc_droit = np.clip(
        np.where(np.isfinite(droite_i), (droite_i - approche_droite[i]) / xh, PLAFOND_FLANC),
        -PLAFOND_FLANC,
        PLAFOND_FLANC,
    )
    flanc_gauche = np.clip(
        np.where(np.isfinite(G), (G - approche_gauche[:, None]) / xh, PLAFOND_FLANC),
        -PLAFOND_FLANC,
        PLAFOND_FLANC,
    )

    def plus_petit(zone):
        valeur = ecart_ou_infini[:, zone].min(axis=1)
        return np.where(np.isfinite(valeur), np.clip(valeur, -1, PLAFOND_ECART), PLAFOND_ECART)

    partout = ecart_ou_infini.min(axis=1)
    # Entre deux fûts ou deux obliques parallèles, plusieurs bandes ont le même
    # écart : on garde la plus basse, et un arrondi de calcul n'en décide pas.
    la_plus_basse = np.round(ecart_ou_infini, 6).argmin(axis=1)
    hauteur_du_plus_petit = np.where(np.isfinite(partout), la_plus_basse / NB_BANDES, 0.5)

    droite_ou_infini = np.where(np.isfinite(droite_i), droite_i, np.inf)
    gauche_ou_infini = np.where(np.isfinite(G), G, np.inf)

    def en_biais(decalage_max):
        """Le plus petit écart quand on regarde aussi quelques bandes plus haut ou plus bas."""
        valeur = np.full(nombre, np.inf)
        for s in range(-decalage_max, decalage_max + 1):
            a = droite_ou_infini[max(0, s): NB_BANDES + min(0, s)]
            b = gauche_ou_infini[:, max(0, -s): NB_BANDES + min(0, -s)]
            valeur = np.minimum(valeur, (a[None, :] + b).min(axis=1))
        valeur = (valeur - blanc_de_reference) / xh
        return np.where(np.isfinite(valeur), np.clip(valeur, -1, PLAFOND_ECART), PLAFOND_ECART)

    def blanc(zone):
        """Le blanc dans une zone, les creux profonds plafonnés (l'idée de HT Letterspacer)."""
        a = np.minimum(flanc_droit[zone], flanc_droit[zone].min() + 0.3)
        b = np.minimum(flanc_gauche[:, zone], flanc_gauche[:, zone].min(axis=1, keepdims=True) + 0.3)
        return a.mean() + b.mean(axis=1)

    resumes = np.stack(
        [
            plus_petit(slice(None)),
            hauteur_du_plus_petit,
            plus_petit(SOUS_LA_LIGNE),
            plus_petit(HAUTEUR_D_X),
            plus_petit(VERS_LES_CAPITALES),
            plus_petit(AU_DESSUS),
            en_biais(1),
            en_biais(3),
            ecart_borne[:, HAUTEUR_D_X].mean(axis=1),
            ecart_borne[:, VERS_LES_CAPITALES].mean(axis=1),
            ecart_borne.mean(axis=1),
            face_a_face.mean(axis=1),
            blanc(HAUTEUR_D_X),
            blanc(VERS_LES_CAPITALES),
        ],
        axis=1,
    )

    casse_i = vue["cat"][i]
    casses = vue["cat"]
    type_de_paire = np.eye(16)[casse_i * 4 + casses]
    les_deux_casses = np.concatenate([np.tile(np.eye(4)[casse_i], (nombre, 1)), np.eye(4)[casses]], axis=1)
    # la chasse se compte entre les deux approches du signe : écarter les capitales ne les élargit pas
    chasse = vue["adv"] - (approche_gauche + approche_droite) + vue["d"]
    largeurs = np.stack(
        [
            np.full(nombre, chasse[i] / xh),
            chasse / xh,
            np.full(nombre, vue["encre"][i] / xh),
            vue["encre"] / xh,
        ],
        axis=1,
    )

    return np.concatenate(
        [
            ecart_borne,
            np.tile(flanc_droit, (nombre, 1)),
            flanc_gauche,
            resumes,
            type_de_paire,
            les_deux_casses,
            largeurs,
            np.tile(vue["police"], (nombre, 1)),
        ],
        axis=1,
    ).astype(np.float32)


# ---------------------------------------------------------------------------
# Le creux
# ---------------------------------------------------------------------------
def creux(traits):
    """Le creux de chaque paire, en hauteurs d'x.

    C'est l'écart moyen entre les deux signes, dans les bandes où ils se font
    face, compté depuis l'approche de chacun : nul entre deux n comme entre
    deux capitales droites, grand sous la barre d'un T ou contre le flanc d'un
    V. Un creux très profond ne compte pas tout
    entier : chaque bande est plafonnée au plus petit écart de la paire, plus
    0,3 hauteur d'x (l'idée de HT Letterspacer).

    C'est la mesure qui explique le mieux ce que posent les maîtres : un
    maître prend un bon tiers du creux, que le creux fasse 0,15 ou 0,4 hauteur
    d'x, et un peu moins au-delà (voir entrainement/entraine.py).

    `traits` : des lignes de traits(). Rend PLAFOND_ECART pour une paire dont
    les deux signes ne se font face nulle part.
    """
    ecarts = traits[:, :NB_BANDES]
    plus_petit = traits[:, 3 * NB_BANDES]
    en_face = ecarts < SANS_VIS_A_VIS
    somme = np.where(en_face, np.minimum(ecarts, (plus_petit + PLAFOND_DU_CREUX)[:, None]), 0).sum(axis=1)
    return np.where(en_face.any(axis=1), somme / np.maximum(1, en_face.sum(axis=1)), PLAFOND_ECART).astype(np.float32)
