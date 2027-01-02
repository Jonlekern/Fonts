#!/usr/bin/env python3
"""Range la page Kern-Lab dans kern-lab/, prête à mettre en ligne.

    python3 kern-lab/source/fabrique.py

Télécharge une fois le moteur Python pour navigateur (gardé dans source/cache/,
chaque fichier vérifié à son empreinte), copie la version pure telle quelle, et
assemble la page. À relancer après chaque changement de la version pure.
"""
import base64
import gzip
import hashlib
import io
import json
import os
import re
import shutil
import struct
import sys
import urllib.request
import zipfile

from fontTools import subset
from fontTools.ttLib import TTFont

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.dirname(ICI)
DEPOT = os.path.dirname(SORTIE)
CACHE = os.path.join(ICI, "cache")
PURE = os.path.join(DEPOT, "outils", "kern-lab")

UHARFBUZZ = "uharfbuzz-0.57.0-cp311-abi3-pyemscripten_2026_0_wasm32.whl"
# nom : (empreinte, d'où il vient)
MOTEUR = json.load(open(os.path.join(ICI, "moteur.json"), encoding="utf-8"))
PAQUETS = ("numpy", "shapely", "fonttools")

# La version pure, telle quelle : ce qu'il faut pour créner, et sa licence.
OUTIL = [
    "outils/kern-lab/kern_lab.py", "outils/kern-lab/encre.py", "outils/kern-lab/modele.py", "outils/kern-lab/oeil.py",
    "outils/kern-lab/styles.py", "outils/kern-lab/modele.npz", "outils/kern-lab/LICENCE.txt",
    "outils/something_in_the_way.py", "outils/stay_away.py",
]


def lis(*chemin, mode="rb"):
    with open(os.path.join(*chemin), mode, **({} if "b" in mode else {"encoding": "utf-8"})) as fichier:
        return fichier.read()


def ecris(nom, contenu):
    chemin = os.path.join(SORTIE, nom)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    contenu = contenu.encode() if isinstance(contenu, str) else contenu
    with open(chemin, "wb") as fichier:
        fichier.write(contenu)
    print(f"  {nom:34s} {len(contenu) / 1e6:6.2f} Mo" if len(contenu) > 5e5 else f"  {nom:34s} {len(contenu) / 1e3:6.0f} ko")


def moteur():
    os.makedirs(CACHE, exist_ok=True)
    fichiers = {}
    for nom, (empreinte, adresse) in MOTEUR.items():
        chemin = os.path.join(CACHE, nom)
        if not os.path.isfile(chemin):
            print("  télécharge", nom)
            with urllib.request.urlopen(adresse) as reponse, open(chemin + ".part", "wb") as fichier:
                shutil.copyfileobj(reponse, fichier)
            os.replace(chemin + ".part", chemin)
        fichiers[nom] = lis(chemin)
        if hashlib.sha256(fichiers[nom]).hexdigest() != empreinte:
            sys.exit(f"{nom} n'a pas l'empreinte attendue : fichier abîmé ou changé, rien n'est fabriqué")
    # Le registre de Pyodide, réduit à ce dont on se sert, plus uharfbuzz, qui vient de PyPI.
    registre = json.loads(fichiers["pyodide-lock.json"])
    registre["packages"] = {nom: registre["packages"][nom] for nom in PAQUETS}
    registre["packages"]["uharfbuzz"] = dict(
        registre["packages"]["fonttools"], name="uharfbuzz", file_name=UHARFBUZZ, imports=["uharfbuzz"],
        version="0.57.0", sha256=MOTEUR[UHARFBUZZ][0], depends=[], unvendored_tests=False,
    )
    fichiers["pyodide-lock.json"] = json.dumps(registre, separators=(",", ":")).encode()
    return fichiers


def outil():
    fichiers = {nom: lis(DEPOT, nom) for nom in OUTIL}
    for style in sorted(os.listdir(os.path.join(PURE, "styles"))):
        if style.endswith(".json"):
            fichiers[f"outils/kern-lab/styles/{style}"] = lis(PURE, "styles", style)
    fichiers["cuisine.py"] = lis(ICI, "cuisine.py")
    fichiers.update({f"essai/{nom}": octets for nom, octets in essais().items()})
    return fichiers


def licences():
    """Ce que la page embarque, d'où ça vient, et chaque licence en entier."""
    sources = {
        "Pyodide 314.0.8 (MPL 2.0)": "https://github.com/pyodide/pyodide",
        "Python 3.14 (PSF)": "https://github.com/python/cpython",
        "NumPy 2.4.6 (BSD)": "https://github.com/numpy/numpy",
        "Shapely 2.1.2 (BSD)": "https://github.com/shapely/shapely",
        "GEOS, dans Shapely (LGPL 2.1)": "https://github.com/libgeos/geos",
        "fontTools 4.62.1 (MIT)": "https://github.com/fonttools/fonttools",
        "uharfbuzz 0.57.0 (Apache 2.0), avec HarfBuzz (MIT)": "https://github.com/harfbuzz/uharfbuzz",
    }
    textes = [
        "Kern-Lab embarque des logiciels libres, sans les modifier. Merci à ceux qui les font.\n\n"
        + "\n".join(f"{nom}\n  {adresse}" for nom, adresse in sources.items())
        + "\n\nLes fichiers exacts, leur adresse et leur empreinte sont dans source/moteur.json.\n"
        + "Pour changer l'un d'eux, GEOS compris : remplacer son fichier, puis lancer source/fabrique.py.\n"]
    ajoute = lambda titre, texte: textes.append(f"{'=' * 78}\n{titre}\n{'=' * 78}\n\n{texte.strip()}\n")  # noqa: E731
    ajoute("Kern Lab", lis(PURE, "LICENCE.txt", mode="r"))
    ajoute("Overshoot, la police d'essai, réduite à l'alphabet et sans son crénage", lis(DEPOT, "overshoot", "LICENCE.txt", mode="r"))
    for nom in sorted(os.listdir(os.path.join(ICI, "licences"))):
        ajoute(nom.removesuffix(".txt"), lis(ICI, "licences", nom, mode="r"))
    for roue in sorted(nom for nom in MOTEUR if nom.endswith(".whl")):
        with zipfile.ZipFile(os.path.join(CACHE, roue)) as archive:
            for nom in sorted(archive.namelist()):
                if ".dist-info/licenses/" in nom:
                    ajoute(f"{roue.split('-')[0]} : {nom.split('/licenses/')[1]}", archive.read(nom).decode("utf-8", "replace"))
    return "\n".join(textes)


def paquet(fichiers):
    """Tous les fichiers à la suite, précédés de leur liste, le tout en gzip."""
    liste = json.dumps([[nom, len(octets)] for nom, octets in fichiers.items()]).encode()
    return gzip.compress(struct.pack("<I", len(liste)) + liste + b"".join(fichiers.values()), 9, mtime=0)


def essais():
    """Overshoot, la police du bouton « Test » : cinq graisses, l'alphabet, les
    chiffres et les accents du français. Sans son crénage, qui vient déjà de
    Kern-Lab : on la goûte crue, puis cuite. Elle garde sa licence."""
    polices = {}
    for graisse in ("LightAir", "GentleBreeze", "FreshBreeze", "Gale", "Storm"):
        fonte = TTFont(os.path.join(DEPOT, "overshoot", "fonts", "otf", f"Overshoot-{graisse}.otf"), recalcTimestamp=False)
        choix = subset.Options()
        choix.layout_features, choix.name_IDs, choix.notdef_outline = [], ["*"], True
        coupe = subset.Subsetter(choix)
        coupe.populate(text="".join(map(chr, range(32, 127))) + "ÀÂÇÈÉÊËÎÏÔÙÛÜàâçèéêëîïôùûüŒœ’‘“”«»–—…")
        coupe.subset(fonte)
        if "GPOS" in fonte:  # vidée de son crénage, mais Kern-Lab croirait à des accents positionnés
            del fonte["GPOS"]
        sortie = io.BytesIO()
        fonte.save(sortie)
        polices[f"Overshoot-{graisse}.otf"] = sortie.getvalue()
    return polices


def police(graisse):
    """La police de la page, Escapement, réduite aux signes du français."""
    fonte = TTFont(os.path.join(DEPOT, "escapement", "fonts", "otf", f"Escapement-{graisse}.otf"), recalcTimestamp=False)
    choix = subset.Options()
    choix.flavor, choix.layout_features = "woff2", ["kern", "tnum", "mark", "ccmp"]
    coupe = subset.Subsetter(choix)
    coupe.populate(unicodes=[*range(32, 383), 0x2019, 0x2192, 0x2212, 0x2026])
    coupe.subset(fonte)
    fonte.flavor = "woff2"
    sortie = io.BytesIO()
    fonte.save(sortie)
    return base64.b64encode(sortie.getvalue()).decode()


def main():
    print("Kern-Lab front end")
    machine, textes = moteur(), licences()
    # Les licences voyagent aussi dans le paquet : le fichier unique les emporte.
    deux = {"moteur": paquet(machine), "outil": paquet({**outil(), "LICENCES.txt": textes.encode()})}
    ecris("LICENCES.txt", textes)
    noms = {nom: f"{nom}-{hashlib.sha256(octets).hexdigest()[:10]}.bin" for nom, octets in deux.items()}
    for ancien in os.listdir(SORTIE):
        if re.fullmatch(r"(moteur|outil)-[0-9a-f]{10}\.bin", ancien) and ancien not in noms.values():
            os.remove(os.path.join(SORTIE, ancien))
    for nom, octets in deux.items():
        ecris(noms[nom], octets)

    logo = re.sub(r"<\?xml.*?\?>|<!--.*?-->", "", lis(PURE, "logo", "logo-sombre.svg", mode="r"), flags=re.S).strip()
    page = lis(ICI, "page.html", mode="r")
    morceaux = {
        "STYLE": lis(ICI, "style.css", mode="r").replace("@@F4@@", police("Albula")).replace("@@F6@@", police("Rigi")),
        "LOGO": logo,
        "FOURNEAU": lis(ICI, "fourneau.js", mode="r"),
        "APPLI": lis(ICI, "sante.js", mode="r") + lis(ICI, "appli.js", mode="r"),
        "PAQUETS": json.dumps({nom: [noms[nom], len(deux[nom])] for nom in deux}),
    }
    for nom, contenu in morceaux.items():
        assert "</script" not in contenu, nom
        assert page.count(f"@@{nom}@@") == 1, nom
        page = page.replace(f"@@{nom}@@", contenu)
    ecris("index.html", page)

    for icone in ("icone-sombre.svg",):
        ecris("icone.svg", lis(PURE, "logo", icone))
    from PIL import Image
    grande = Image.open(os.path.join(PURE, "logo", "icone-sombre.png")).convert("RGBA")
    for taille in (180, 192, 512):
        sortie = io.BytesIO()
        fond = Image.new("RGBA", grande.size, grande.getpixel((grande.width // 2, 8)))
        fond.alpha_composite(grande)
        fond.convert("RGB").resize((taille, taille), Image.LANCZOS).save(sortie, "PNG", optimize=True)
        ecris(f"icone-{taille}.png", sortie.getvalue())
    ecris("kern-lab.webmanifest", json.dumps({
        "name": "Kern-Lab", "short_name": "Kern-Lab", "description": "Le crénage d'après le dessin des lettres. Tout se calcule dans l'appareil.",
        "lang": "fr", "start_url": "./", "scope": "./", "display": "standalone", "background_color": "#0e0e0d", "theme_color": "#0e0e0d",
        "icons": [{"src": f"icone-{t}.png", "sizes": f"{t}x{t}", "type": "image/png", "purpose": u} for t in (192, 512) for u in ("any", "maskable")],
    }, ensure_ascii=False, indent=1) + "\n")
    garde = ["./", "LICENCES.txt", "kern-lab.webmanifest", "icone.svg", "icone-180.png", "icone-192.png", "icone-512.png", *noms.values()]
    version = hashlib.sha256(page.encode()).hexdigest()[:10]
    ecris("sw.js", lis(ICI, "sw.js", mode="r").replace("@@VERSION@@", version).replace("@@GARDE@@", json.dumps(garde)))


if __name__ == "__main__":
    main()
