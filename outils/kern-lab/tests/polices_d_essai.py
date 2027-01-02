"""De petites polices fabriquées pour les essais, en rectangles et en triangles :
on sait au millième près ce que l'œil doit y lire."""
import io

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

HAUTEUR_D_X, HAUTEUR_DES_CAPITALES = 500, 700
APPROCHE_DES_FUTS = 80  # le fût d'une capitale droite, à 80 du bord de sa chasse
APPROCHE_DU_N = (50, 40)
# quatre rivets par fût, qui couvrent toute la moitié centrale de la hauteur d'x
HAUTEURS_DES_RIVETS = (130, 190, 250, 310)
SAILLIE_D_UN_RIVET = 60


def rectangle(x0, y0, x1, y1):
    return [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]


EN_CYRILLIQUE = {"H": "Н", "I": "П", "N": "И", "E": "Е", "T": "Т", "A": "А", "V": "У", "O": "О", "n": "п", "o": "о", "v": "х"}
# Les chiffres reprennent le dessin d'une capitale : (le chiffre, son nom, la capitale).
CHIFFRES = (
    ("0", "zero", "O"), ("1", "one", "I"), ("2", "two", "N"), ("3", "three", "E"), ("4", "four", "A"),
    ("5", "five", "H"), ("6", "six", "O"), ("7", "seven", "T"), ("8", "eight", "H"), ("9", "nine", "V"),
)
CHASSE_TABULAIRE = 600  # aucune capitale ni aucun chiffre proportionnel de la police ne fait cette chasse


def police_d_essai(
    pas=0, rivets=False, sortie=0, tout_en_capitales=False, cyrillique=False, accents=False, chiffres=False,
    chasse_tabulaire=CHASSE_TABULAIRE, souligne=False,
):
    """Une police de douze signes.

    `pas` : de combien on écarte toutes les capitales, de chaque côté.
    `rivets` : les fûts des capitales droites portent des rivets qui dépassent.
    `sortie` : la longueur du trait de sortie du n, sur la ligne de base.
    `tout_en_capitales` : les minuscules reprennent le dessin des capitales.
    `cyrillique` : les mêmes dessins, sous des lettres cyrilliques.
    `accents` : en plus, un É et un é faits de composants (la lettre et son
    accent), comme dans la plupart des polices.
    `chiffres` : en plus, dix chiffres proportionnels (« seven ») et leurs dix
    pendants tabulaires, sans code (« seven.tf »), tous de la même chasse. Le
    dessin d'un chiffre tabulaire est centré dans sa chasse, sauf trois qui
    gardent un flanc du chiffre proportionnel : le 4 son approche gauche, le 7
    et le 9 leur approche droite.
    `chasse_tabulaire` : la chasse de ces chiffres tabulaires. À 400, le 2, le
    5 et le 8 remplissent toute leur chasse : ils se touchent l'un l'autre.
    `souligne` : en plus, un souligné qui déborde de sa chasse, 60 sous la
    ligne de base. Il passe sous le pied du A qui le précède ou le suit : il
    reste 60 de blanc entre eux, avec ou sans crénage. Avec "marche", son
    dessus a une marche d'une unité : à gauche, il est à 61 sous la ligne de
    base. Après un A, il reste 61 de blanc sans crénage, 60,5 à −15, et 60
    quand la partie haute passe sous le pied du A, à partir de −23.
    """
    deux_futs = [rectangle(0, 0, 80, 700), rectangle(320, 0, 400, 700)]
    # nom : (caractère, formes, largeur entre les deux approches, approche gauche, approche droite)
    signes = {
        "H": ("H", deux_futs + [rectangle(0, 320, 400, 380)], 400, 80, 80),
        "I": ("I", [rectangle(0, 0, 80, 700)], 80, 80, 80),
        "N": ("N", deux_futs + [[(0, 700), (80, 700), (400, 0), (320, 0)]], 400, 80, 80),
        "E": ("E", [rectangle(0, 0, 80, 700)] + [rectangle(0, y, 300, y + 60) for y in (0, 320, 640)], 300, 80, 30),
        "T": ("T", [rectangle(0, 620, 400, 700), rectangle(160, 0, 240, 700)], 400, 20, 20),
        "A": ("A", [[(0, 0), (200, 700), (400, 0)]], 400, 10, 10),
        "V": ("V", [[(0, 700), (400, 700), (200, 0)]], 400, 10, 10),
        "O": ("O", [[(100, 0), (300, 0), (400, 200), (400, 500), (300, 700), (100, 700), (0, 500), (0, 200)]], 400, 40, 40),
        "n": ("n", [rectangle(0, 0, 70, 500), rectangle(230, 0, 300, 500), rectangle(0, 430, 300, 500)], 300, *APPROCHE_DU_N),
        "o": ("o", [[(80, 0), (220, 0), (300, 150), (300, 350), (220, 500), (80, 500), (0, 350), (0, 150)]], 300, 30, 30),
        "v": ("v", [[(0, 500), (300, 500), (150, 0)]], 300, 10, 10),
        "period": (".", [rectangle(0, 0, 80, 80)], 80, 40, 40),
    }
    if souligne == "marche":
        signes["underscore"] = ("_", [rectangle(0, -120, 63, -61), rectangle(63, -120, 500, -60)], 500, -50, -50)
    elif souligne:
        signes["underscore"] = ("_", [rectangle(0, -120, 500, -60)], 500, -50, -50)
    if rivets:
        for nom in "HIN":
            caractere, formes, largeur, gauche, droite = signes[nom]
            for y in HAUTEURS_DES_RIVETS:
                formes = formes + [
                    rectangle(-SAILLIE_D_UN_RIVET, y, 0, y + 40),
                    rectangle(largeur, y, largeur + SAILLIE_D_UN_RIVET, y + 40),
                ]
            signes[nom] = (caractere, formes, largeur, gauche, droite)
    if sortie:
        caractere, formes, largeur, gauche, droite = signes["n"]
        signes["n"] = (caractere, formes + [rectangle(300, 0, 300 + sortie, 40)], largeur, gauche, droite)

    if chiffres:
        for chiffre, nom, capitale in CHIFFRES:
            _, formes, largeur, gauche, droite = signes[capitale]
            signes[nom] = (chiffre, formes, largeur, gauche, droite)
            reste = chasse_tabulaire - largeur
            a_gauche = gauche if nom == "four" else reste - droite if nom in ("seven", "nine") else reste // 2
            signes[nom + ".tf"] = (None, formes, largeur, a_gauche, reste - a_gauche)
    if tout_en_capitales:
        for minuscule, capitale in (("n", "N"), ("o", "O"), ("v", "V")):
            signes[minuscule] = (minuscule, *signes[capitale][1:])
    if cyrillique:
        signes = {nom: (EN_CYRILLIQUE.get(signe[0], signe[0]), *signe[1:]) for nom, signe in signes.items()}

    glyphes, chasses = {".notdef": TTGlyphPen(None).glyph()}, {".notdef": (500, 0)}
    for nom, (caractere, formes, largeur, gauche, droite) in signes.items():
        if caractere is not None and caractere.isupper():
            gauche, droite = gauche + pas, droite + pas
        plume = TTGlyphPen(None)
        for forme in formes:
            plume.moveTo((forme[0][0] + gauche, forme[0][1]))
            for x, y in forme[1:]:
                plume.lineTo((x + gauche, y))
            plume.closePath()
        glyphes[nom] = plume.glyph()
        chasses[nom] = (gauche + largeur + droite, gauche + min(x for forme in formes for x, _ in forme))

    codes = {ord(caractere): nom for nom, (caractere, *_) in signes.items() if caractere is not None}
    if accents:
        plume = TTGlyphPen(None)
        plume.moveTo((0, 760))
        for x, y in ((0, 800), (120, 800), (120, 760)):
            plume.lineTo((x, y))
        plume.closePath()
        glyphes["acute"], chasses["acute"] = plume.glyph(), (120, 0)
        for nom, base, code in (("Eacute", "E", "É"), ("eacute", "o", "é")):
            approche = signes[base][3] + (pas if base.isupper() else 0)
            plume = TTGlyphPen(glyphes)
            plume.addComponent(base, (1, 0, 0, 1, 0, 0))
            plume.addComponent("acute", (1, 0, 0, 1, approche + 60, 0))
            glyphes[nom], chasses[nom], codes[ord(code)] = plume.glyph(), chasses[base], nom

    fabrique = FontBuilder(1000, isTTF=True)
    fabrique.setupGlyphOrder(list(glyphes))
    fabrique.setupCharacterMap(codes)
    fabrique.setupGlyf(glyphes)
    fabrique.setupHorizontalMetrics(chasses)
    fabrique.setupHorizontalHeader(ascent=800, descent=-200)
    fabrique.setupNameTable({"familyName": "Essai", "styleName": "Regular"})
    fabrique.setupOS2(sTypoAscender=800, sTypoDescender=-200, usWinAscent=800, usWinDescent=200)
    fabrique.setupPost()
    tampon = io.BytesIO()
    fabrique.save(tampon)
    tampon.seek(0)
    return TTFont(tampon)
