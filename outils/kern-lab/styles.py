"""
Les styles de Kern Lab : trois habitudes de crénage qui portent un nom.

    python3 outils/kern-lab/kern_lab.py --styles
    python3 outils/kern-lab/kern_lab.py --style franc police.otf

Un style tient dans un petit fichier, styles/NOM.json, qu'on peut écrire à la
main :

    {
      "en_bref": "peu de paires, de grandes valeurs, du fond",
      "part": 0.109,
      "ampleur": 0.076,
      "profondeur": 0.449,
      "plafond": 150,
      "source": "d'où il vient"
    }

  part        la part des paires qu'on crène (0.109 : 10,9 % des paires)
  ampleur     de combien on les crène en moyenne, en hauteurs d'x
  profondeur  la part du creux qu'on prend sous la barre d'un T, contre le
              flanc d'un V (0.449 : 45 % du creux)
  plafond     facultatif : on ne serre jamais plus que ça, en millièmes de
              cadratin (150 ou -150, c'est pareil)
  en_bref, source   facultatifs : ce que fait le style, et d'où il vient

Ce sont les trois habitudes que l'œil reçoit (voir modele.py), écrites en
clair au lieu d'être réglées une à une avec --minutie, --vigueur et
--profondeur. Le style dit combien de paires, de combien et jusqu'où ; où
créner, c'est l'œil qui le voit.

Les styles livrés viennent du crénage des maîtres et de lui seul (voir
entrainement/entraine.py, « styles »). Pour fabriquer le sien à partir de
polices déjà crénées : nouveau_style.py.
"""
import json
import math
import os
import re
from typing import NamedTuple, Optional

ICI = os.path.dirname(os.path.abspath(__file__))
DOSSIER = os.path.join(ICI, "styles")
NOM_PERMIS = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
# Chaque habitude, ce qu'elle peut valoir au plus, et comment le dire à qui s'est trompé.
HABITUDES = (
    ("part", 1.0, "c'est une part des paires, entre 0 et 1 (0.30 pour 30 %)"),
    ("ampleur", 1.0, "c'est une ampleur moyenne en hauteurs d'x, entre 0 et 1 (les maîtres vont de 0.02 à 0.19)"),
    ("profondeur", 2.0, "c'est une part du creux, entre 0 et 2 (0.33 pour un tiers du creux)"),
)


class Style(NamedTuple):
    nom: str
    en_bref: str
    part: float
    ampleur: float
    profondeur: float
    plafond: Optional[float] = None  # millièmes de cadratin, toujours un rapprochement (−110) ; None : pas de plafond
    source: str = ""


def _est_un_nombre(valeur):
    return isinstance(valeur, (int, float)) and not isinstance(valeur, bool) and math.isfinite(valeur)


def verifie(style):
    """Rend le style, plafond mis en rapprochement, ou lève ValueError en disant ce qui ne va pas."""
    for habitude, maximum, ce_que_c_est in HABITUDES:
        valeur = getattr(style, habitude)
        if not _est_un_nombre(valeur) or not 0 < valeur <= maximum:
            raise ValueError(f"style « {style.nom} » : {habitude} vaut {valeur!r}, or {ce_que_c_est}")
    if style.plafond is not None and not _est_un_nombre(style.plafond):
        raise ValueError(
            f"style « {style.nom} » : plafond vaut {style.plafond!r}, or c'est un nombre de millièmes de cadratin (110 : jamais plus serré que −110)"
        )
    return style._replace(
        part=float(style.part),
        ampleur=float(style.ampleur),
        profondeur=float(style.profondeur),
        plafond=None if style.plafond is None else -abs(float(style.plafond)),
    )


def noms():
    """Les noms des styles rangés dans le dossier de l'outil."""
    if not os.path.isdir(DOSSIER):
        return []
    return sorted(fichier[:-5] for fichier in os.listdir(DOSSIER) if fichier.endswith(".json"))


def lis(nom_ou_chemin):
    """Le style de ce nom (dans le dossier de l'outil), ou celui du fichier donné."""
    range_ici = os.path.join(DOSSIER, nom_ou_chemin + ".json")
    if os.sep not in nom_ou_chemin and os.path.isfile(range_ici):
        chemin = range_ici
    elif os.path.isfile(nom_ou_chemin):
        chemin = nom_ou_chemin
    else:
        raise ValueError(
            f"style inconnu : « {nom_ou_chemin} ». Styles connus : {', '.join(noms()) or 'aucun'} "
            "(on peut aussi donner le chemin d'un fichier de style)"
        )
    fichier = os.path.basename(chemin)
    try:
        with open(chemin, encoding="utf-8") as ouvert:
            contenu = json.load(ouvert)
    except (OSError, ValueError) as erreur:
        raise ValueError(f"{fichier} ne se lit pas comme un style ({erreur})") from None
    if not isinstance(contenu, dict):
        raise ValueError(f"{fichier} ne se lit pas comme un style (on attend ses habitudes entre accolades)")
    nom = os.path.splitext(fichier)[0]
    manquantes = [habitude for habitude, _, _ in HABITUDES if habitude not in contenu]
    if manquantes:
        raise ValueError(f"style « {nom} » ({fichier}) : il manque {', '.join(manquantes)}")
    return verifie(
        Style(
            nom,
            str(contenu.get("en_bref", "")),
            contenu["part"],
            contenu["ampleur"],
            contenu["profondeur"],
            contenu.get("plafond"),
            str(contenu.get("source", "")),
        )
    )


def connus():
    """Tous les styles du dossier de l'outil, par ordre alphabétique."""
    return [lis(nom) for nom in noms()]


def ecris(style, remplace=False, dossier=None):
    """Range le style dans le dossier de l'outil (ou dans `dossier`) et rend
    le chemin du fichier. Un style du même nom n'est remplacé que si on le demande."""
    if not NOM_PERMIS.fullmatch(style.nom):
        raise ValueError(
            f"« {style.nom} » ne peut pas nommer un style : des minuscules sans accent, des chiffres et des traits d'union (mon-style)"
        )
    style = verifie(style)
    dossier = DOSSIER if dossier is None else dossier
    chemin = os.path.join(dossier, style.nom + ".json")
    if os.path.exists(chemin) and not remplace:
        raise ValueError(f"le style « {style.nom} » existe déjà ({chemin})")
    contenu = dict(en_bref=style.en_bref, part=style.part, ampleur=style.ampleur, profondeur=style.profondeur)
    if style.plafond is not None:
        contenu["plafond"] = style.plafond
    if style.source:
        contenu["source"] = style.source
    os.makedirs(dossier, exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as ouvert:
        json.dump(contenu, ouvert, ensure_ascii=False, indent=2)
        ouvert.write("\n")
    return chemin
