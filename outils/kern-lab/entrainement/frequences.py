"""
La fréquence des paires de signes dans les textes, pour le bilan seulement :
« texte courant » pèse chaque paire par sa fréquence dans huit langues
(français, anglais, allemand, espagnol, italien, portugais, néerlandais, russe).
Ce n'est pas un trait du modèle : l'œil ne sait pas quelles paires sont
fréquentes.

    python3 frequences.py DOSSIER      écrit DOSSIER/frequences.json

Demande le module wordfreq (pip install wordfreq). Si le fichier n'existe pas,
entraine.py s'en passe et la mesure « texte courant » ne veut rien dire.
"""
import collections
import json
import os
import sys

import numpy as np

LANGUES = ("fr", "en", "de", "es", "it", "pt", "nl", "ru")
OUVRANTS = "«“‘([{¿¡"
FERMANTS = ".,;:!?»”)]}…"
LIAISONS = "-–—’'\"/"
APRES_UN_MOT = {".": 0.09, ",": 0.10}  # part des mots suivis d'un point, d'une virgule


def fabrique(travail):
    from wordfreq import top_n_list, word_frequency

    dans_les_mots = collections.Counter()
    debuts = collections.Counter()
    premieres = collections.Counter()
    dernieres = collections.Counter()
    for langue in LANGUES:
        paires = collections.Counter()
        debut = collections.Counter()
        premiere = collections.Counter()
        derniere = collections.Counter()
        for mot in top_n_list(langue, 60000):
            if not mot.isalpha() or len(mot) < 2:
                continue
            p = word_frequency(mot, langue)
            premiere[mot[0]] += p
            derniere[mot[-1]] += p
            debut[mot[:2]] += p
            for k in range(len(mot) - 1):
                paires[mot[k: k + 2]] += p
        for source, cible in (
            (paires, dans_les_mots),
            (debut, debuts),
            (premiere, premieres),
            (derniere, dernieres),
        ):
            total = sum(source.values())
            for cle, valeur in source.items():
                cible[cle] += valeur / total / len(LANGUES)

    arrondi = lambda compte: {k: float(f"{v:.3g}") for k, v in compte.items() if v > 2e-7}  # noqa: E731
    with open(os.path.join(travail, "frequences.json"), "w", encoding="utf-8") as sortie:
        json.dump(
            dict(big=arrondi(dans_les_mots), init=arrondi(debuts), first=arrondi(premieres), last=arrondi(dernieres)),
            sortie,
            ensure_ascii=False,
        )


def frequence(a, b, tables):
    """Une estimation de la fréquence de la paire « ab » dans un texte."""
    a_min, b_min = a.lower(), b.lower()
    a_lettre, b_lettre = a.isalpha(), b.isalpha()
    a_cap, b_cap = a_lettre and a != a_min, b_lettre and b != b_min

    if a_lettre and b_lettre:
        f = tables["big"].get(a_min + b_min, 0.0)
        if not a_cap and not b_cap:
            return 0.75 * f
        if a_cap and not b_cap:  # une capitale en tête de mot
            return 0.15 * 0.12 * tables["init"].get(a_min + b_min, 0.0)
        if a_cap and b_cap:  # un mot tout en capitales
            return 0.75 * 0.02 * f
        return 1e-7  # minuscule puis capitale
    if a_lettre and (b in FERMANTS or b in LIAISONS):
        suite = APRES_UN_MOT.get(b, 0.02 if b in LIAISONS else 0.01)
        return 0.15 * tables["last"].get(a_min, 0.0) * suite * (0.03 if a_cap else 1)
    if b_lettre and (a in OUVRANTS or a in LIAISONS):
        avant = 0.02 if a in LIAISONS else 0.01
        return 0.15 * tables["first"].get(b_min, 0.0) * avant * (0.12 if b_cap else 1)

    a_chiffre, b_chiffre = a.isdigit(), b.isdigit()
    if a_chiffre and b_chiffre:
        return 1e-4
    if (a_chiffre or b_chiffre) and not (a_lettre or b_lettre):
        return 1e-5
    if a_chiffre or b_chiffre:
        return 1e-6
    if not a_lettre and not b_lettre:
        return 1e-5
    return 1e-7


def table(signes, tables):
    return np.array([[frequence(a, b, tables) for b in signes] for a in signes], dtype=np.float32)


if __name__ == "__main__":
    fabrique(sys.argv[1])
    print("écrit :", os.path.join(sys.argv[1], "frequences.json"))
