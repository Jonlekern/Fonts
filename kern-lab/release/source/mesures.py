#!/usr/bin/env python3
"""Les chiffres et les figures de la page de release, recalculés depuis l'épreuve.

    python3 kern-lab/release/source/mesures.py TRAVAIL

TRAVAIL est le dossier de l'entraînement (outils/kern-lab/entrainement), une fois
l'épreuve et FontForge passés. Écrit mesures.json à côté de ce fichier. Rien
n'est recopié à la main : la page lit ce fichier.
"""
import json
import os
import sys

import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
PURE = os.path.join(ICI, "..", "..", "..", "outils", "kern-lab")
sys.path[:0] = [os.path.join(PURE, "entrainement"), PURE, os.path.dirname(PURE)]
import banc  # noqa: E402
import entraine  # noqa: E402

TIRAGES = 4000


def sommes(groupe, nombre, a, b, p):
    """Ce qu'il faut garder de chaque groupe pour refaire une erreur moyenne et une corrélation."""
    return np.stack([np.bincount(groupe, p * v, nombre) for v in (np.ones_like(a), a, b, a * a, b * b, a * b, np.abs(a - b))])


def resume(s):
    n, a, b, aa, bb, ab, e = s
    with np.errstate(invalid="ignore", divide="ignore"):
        return e / n, (ab / n - a * b / n**2) / np.sqrt((aa / n - (a / n) ** 2) * (bb / n - (b / n) ** 2))


def bornes(v):
    return [round(float(x), 3) for x in np.percentile(v, (2.5, 97.5))]


def mediane(v, p, q):
    o = np.argsort(v)
    c = np.cumsum(p[o])
    return float(v[o][min(len(v) - 1, np.searchsorted(c, q * c[-1]))])


def main(travail):
    jeu = entraine.Jeu(travail)
    toutes, pose = np.arange(jeu.n), (jeu.y * jeu.echelle).astype(float)
    with np.load(os.path.join(travail, "epreuve.npz")) as f:
        brut, informe = f["aveugle"] * jeu.echelle, f["informe"] * jeu.echelle
    valeur, donnee = banc.valeurs_de_fontforge(travail, jeu)
    lignes = {
        "rien": np.zeros(jeu.n),
        "ff_calibre": entraine.comme_l_outil(np.where(donnee, valeur, 0)),
        "ff_mieux": banc.fontforge_au_mieux(jeu, valeur, donnee),
        "consensus": entraine.comme_l_outil(banc.consensus_des_lettres(jeu) * jeu.echelle),
        "aveugle": entraine.comme_l_outil(brut),
        "informe": entraine.comme_l_outil(informe),
    }
    fiches = jeu.fiches
    noms = sorted({f["groupe"] for f in fiches})
    rang = np.array([noms.index(f["groupe"]) for f in fiches])
    poids = (jeu.poids * jeu.vu).astype(float)
    hasard = np.random.default_rng(20270102)
    tirages = hasard.multinomial(len(noms), np.full(len(noms), 1 / len(noms)), TIRAGES)  # des familles entières, sœurs ensemble

    sortie = dict(banc={}, paires=int(jeu.n), polices=len(fiches), familles=len({f["fam"] for f in fiches}), groupes=len(noms), tirages=TIRAGES)
    par_police, refaits = {}, {}
    for nom, v in lignes.items():
        b = entraine.bilan(jeu, toutes, v)
        b.pop("crenages_profonds")
        s = sommes(rang[jeu.police], len(noms), v, pose, poids)
        e, r = resume(s @ tirages.T)
        refaits[nom] = e
        par_police[nom] = resume(sommes(jeu.police, len(fiches), v, pose, poids))
        assert abs(resume(s.sum(axis=1))[0] - b["erreur"]) < 1e-3
        sortie["banc"][nom] = {k: (None if x != x else round(x, 6)) for k, x in b.items()} | dict(ic_erreur=bornes(e), ic_correlation=None if nom == "rien" else bornes(r))
    sortie["ecarts"] = {f"{a} - {b}": dict(moyenne=round(sortie["banc"][a]["erreur"] - sortie["banc"][b]["erreur"], 3), ic=bornes(refaits[a] - refaits[b]))
                        for a, b in (("aveugle", "rien"), ("aveugle", "consensus"), ("aveugle", "ff_mieux"), ("informe", "aveugle"))}

    # police par police
    rien, notre, lettres = (par_police[k][0] for k in ("rien", "aveugle", "consensus"))
    accord = par_police["aveugle"][1]
    sortie["par_police"] = dict(
        mieux_que_rien=int((notre < rien).sum()), pire_que_rien=int((notre > rien).sum()), mieux_que_consensus=int((notre < lettres).sum()),
        points=[[round(float(a), 2), round(float(b), 2)] for a, b in zip(rien, notre)],
        noms=[f"{f['fam']} {f['poids']}{' italique' if f['style'] == 'italic' else ''}{' cyrillique' if f['ecr'] != 'latin' else ''}" for f in fiches],
        accord=np.histogram(accord[np.isfinite(accord)], np.arange(-0.2, 1.0001, 0.05))[0].tolist(), accord_bornes=[-0.2, 1.0, 0.05], sans_accord=int((~np.isfinite(accord)).sum()))
    sortie["par_lot"] = [dict(polices=int((np.array([f["pli"] for f in fiches]) == k).sum()), **{c: round(entraine.bilan(jeu, np.where(jeu.pli == k)[0], lignes["aveugle"][jeu.pli == k])[c], 3) for c in ("erreur", "correlation")}) for k in range(5)]

    # dessinateur contre Kern-Lab, toutes les paires crénées des blocs travaillés
    garde = jeu.vu & (pose != 0)
    bords_x, bords_y = np.arange(-205, 66, 10), np.arange(-205, 66, 10)
    carte = np.histogram2d(pose[garde], brut[garde], [bords_x, bords_y], weights=jeu.poids[garde])[0]
    quartiles = []
    for bas in bords_x[:-1]:
        s = garde & (pose >= bas) & (pose < bas + 10)
        if s.sum() > 300:
            quartiles.append([float(bas + 5)] + [round(mediane(brut[s], jeu.poids[s], q), 1) for q in (.25, .5, .75)] + [int(s.sum())])
    sortie["carte"] = dict(x0=-205, pas=10, n=len(bords_x) - 1, poids=[[round(float(v / carte.max()), 4) for v in l] for l in carte], quartiles=quartiles, paires=int(garde.sum()),
                           dehors=int((garde & ((pose < -205) | (pose >= 65) | (brut < -205) | (brut >= 65))).sum()))

    with open(os.path.join(ICI, "mesures.json"), "w", encoding="utf-8") as f:
        json.dump(sortie, f, ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[1])
