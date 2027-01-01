"""
Le banc d'essai : l'œil face à ce qu'on peut faire tourner à côté de lui.

    python3 banc.py fontforge DOSSIER   le crénage automatique de FontForge sur chaque police de maître
    python3 banc.py juge DOSSIER        le tableau comparatif (après « entraine.py epreuve »)
    python3 banc.py outil DOSSIER       l'outil entier, mise au propre comprise, sur des polices jamais vues
    python3 banc.py rythme DOSSIER      les capitales déplacées : l'œil doit juger pareil

Tout le monde est jugé sur les mêmes paires, contre le crénage du dessinateur,
et passe par la même mise au propre que l'outil (rien sous 12 millièmes de
cadratin, arrondi à 5).

  aucun crénage         ne rien faire
  FontForge, calibré    font.autoKern, la séparation réglée pour que nn et HH
                        restent à zéro : ce que ferait un utilisateur soigneux,
                        sans rien savoir du dessinateur
  FontForge, au mieux   la séparation qui colle le plus au dessinateur, police
                        par police, en ne gardant au besoin que les
                        rapprochements : un réglage qu'on ne peut pas trouver en
                        vrai, c'est le plafond de FontForge
  consensus des lettres la moyenne de ce que les autres familles ont posé sur la
                        même paire de lettres, recopiée sans regarder le dessin
  l'œil, à l'aveugle    Kern Lab sur une famille qu'il n'a jamais vue,
                        réglé comme le maître médian
  l'œil, habitudes      le même, à qui l'on dit quelle part des paires ce
  connues               dessinateur crène, de combien, et quelle part du
                        creux il prend

FontForge règle son crénage par une « séparation » ; ses valeurs suivent la
séparation à l'unité près (une unité de séparation en plus, une unité de crénage
en plus), si bien qu'un seul passage suffit : on décale ensuite.
"""
import io
import json
import os
import pickle
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import numpy as np
from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entraine  # noqa: E402
from entraine import Jeu, affiche, bilan, comme_l_outil  # noqa: E402

ICI = os.path.dirname(os.path.abspath(__file__))
ILLISIBLE = 32767  # dans maitres.pkl : une paire que la police n'a pas laissé lire
COMME_AVANT = "2. avec la mise au propre, habitudes connues, jamais plus serré ni plus de paires que le maître (--comme-avant)"
ENTIER_SANS_GARDE_FOUS = "5. l'outil entier, sans les garde-fous du dépôt, à l'aveugle"
ENTIER = "6. l'outil entier, garde-fous compris, à l'aveugle"


# ---------------------------------------------------------------------------
# FontForge
# ---------------------------------------------------------------------------
def fontforge(travail):
    with open(os.path.join(travail, "polices.json"), encoding="utf-8") as entree:
        fiches = json.load(entree)
    with open(os.path.join(travail, "maitres.pkl"), "rb") as entree:
        fut_a_fut = {(p["fam"], p["ecr"], p["poids"], p["style"]): p["V"]["d"] for p in pickle.load(entree)}
    os.makedirs(os.path.join(travail, "fontforge"), exist_ok=True)

    def une(numero):
        fiche = fiches[numero]
        sortie = os.path.join(travail, "fontforge", f"{numero}.json")
        if os.path.exists(sortie):
            return None
        cle = (fiche["fam"], fiche["ecr"], fiche["poids"], fiche["style"])
        source = os.path.join(
            travail, "x", fiche["fam"], "package", "files",
            f"{fiche['fam']}-{fiche['ecr']}-{fiche['poids']}-{fiche['style']}.woff2",
        )
        try:
            police = TTFont(source)
            police.flavor = None  # FontForge lit mieux un fichier nu qu'un WOFF2
            nue = os.path.join(travail, "fontforge", f"{numero}." + ("otf" if "CFF " in police else "ttf"))
            police.save(nue)
            signes = os.path.join(travail, "fontforge", f"{numero}.txt")
            with io.open(signes, "w", encoding="utf-8") as fichier:
                fichier.write(fiche["chars"])
            separation = max(1, round(0.45 * fut_a_fut[cle]))
            passe = subprocess.run(
                ["fontforge", "-lang=py", "-script", os.path.join(ICI, "fontforge_crenage.py"), nue, sortie, str(separation), signes],
                capture_output=True,
                timeout=600,
            )
            os.remove(nue)
            os.remove(signes)
            return None if os.path.exists(sortie) else passe.stderr.decode(errors="replace")[-200:]
        except Exception as erreur:
            return repr(erreur)[:200]

    with ThreadPoolExecutor(os.cpu_count()) as fils:
        for numero, souci in enumerate(fils.map(une, range(len(fiches)))):
            if souci:
                print("raté", numero, fiches[numero]["fam"], souci, flush=True)
    print("polices passées par FontForge :", len([f for f in os.listdir(os.path.join(travail, "fontforge")) if f.endswith(".json")]))


def valeurs_de_fontforge(travail, jeu):
    """Pour chaque exemple : la valeur de FontForge calibrée (nn et HH à zéro),
    en millièmes de cadratin, et si FontForge a donné une valeur à la paire."""
    valeur = np.zeros(jeu.n, np.float32)
    donnee = np.zeros(jeu.n, bool)
    for numero, fiche in enumerate(jeu.fiches):
        with open(os.path.join(travail, "fontforge", f"{numero}.json"), encoding="utf-8") as entree:
            paires = json.load(entree)["paires"]
        place = {signe: k for k, signe in enumerate(fiche["chars"])}
        table = np.zeros((len(place), len(place)), np.float32)
        presente = np.zeros(table.shape, bool)
        for paire, v in paires.items():
            table[place[paire[0]], place[paire[1]]] = v
            presente[place[paire[0]], place[paire[1]]] = True
        droits = ("nn", "HH") if fiche["ecr"] == "latin" else ("нн", "НН")
        table -= np.where(presente, (paires.get(droits[0], 0) + paires.get(droits[1], 0)) / 2, 0)
        de_la_police = jeu.police == numero
        valeur[de_la_police] = table[jeu.premier[de_la_police], jeu.second[de_la_police]] * 1000 / fiche["upm"]
        donnee[de_la_police] = presente[jeu.premier[de_la_police], jeu.second[de_la_police]]
    return valeur, donnee


def fontforge_au_mieux(jeu, valeur, donnee):
    """Police par police, le décalage (et le choix de ne garder que les
    rapprochements) qui colle le plus au dessinateur."""
    mieux = np.zeros(jeu.n, np.float32)
    pose = jeu.y * jeu.echelle
    for numero in range(len(jeu.fiches)):
        s = jeu.police == numero
        poids = jeu.poids[s] * jeu.vu[s] + 1e-12
        record = None
        for decalage in range(-60, 405, 5):
            for rapproche_seulement in (False, True):
                essai = valeur[s] + decalage
                if rapproche_seulement:
                    essai = np.minimum(essai, 0)
                essai = comme_l_outil(np.where(donnee[s], essai, 0))
                erreur = np.average(np.abs(essai - pose[s]), weights=poids)
                if record is None or erreur < record[0]:
                    record = (erreur, essai)
        mieux[s] = record[1]
    return mieux


# ---------------------------------------------------------------------------
# Le consensus des lettres
# ---------------------------------------------------------------------------
def consensus_des_lettres(jeu):
    """Pour chaque exemple : la moyenne de ce que les familles des autres plis
    ont posé sur la même paire de signes (en hauteurs d'x)."""
    tous = sorted({c for fiche in jeu.fiches for c in fiche["chars"]})
    rang = {c: k for k, c in enumerate(tous)}
    rangs = [np.array([rang[c] for c in fiche["chars"]]) for fiche in jeu.fiches]
    a = np.zeros(jeu.n, int)
    b = np.zeros(jeu.n, int)
    for numero in range(len(jeu.fiches)):
        s = jeu.police == numero
        a[s] = rangs[numero][jeu.premier[s]]
        b[s] = rangs[numero][jeu.second[s]]

    propose = np.zeros(jeu.n, np.float32)
    for pli in range(entraine.NB_PLIS):
        apprend = (jeu.pli != pli) & jeu.vu
        somme = np.zeros((len(tous), len(tous)))
        poids = np.zeros((len(tous), len(tous)))
        np.add.at(somme, (a[apprend], b[apprend]), jeu.y[apprend] * jeu.poids[apprend])
        np.add.at(poids, (a[apprend], b[apprend]), jeu.poids[apprend])
        moyenne = somme / np.maximum(poids, 1e-12)
        juge_sur = jeu.pli == pli
        propose[juge_sur] = moyenne[a[juge_sur], b[juge_sur]]
    return propose


# ---------------------------------------------------------------------------
# Le tableau
# ---------------------------------------------------------------------------
def juge(travail):
    jeu = Jeu(travail)
    toutes = np.arange(jeu.n)
    with np.load(os.path.join(travail, "epreuve.npz")) as epreuve:
        aveugle, informe = epreuve["aveugle"], epreuve["informe"]

    lignes = {"aucun crénage": np.zeros(jeu.n)}
    if os.path.isdir(os.path.join(travail, "fontforge")):
        valeur, donnee = valeurs_de_fontforge(travail, jeu)
        lignes["FontForge, calibré"] = comme_l_outil(np.where(donnee, valeur, 0))
        lignes["FontForge, calibré, rapproche seulement"] = comme_l_outil(np.where(donnee, np.minimum(valeur, 0), 0))
        lignes["FontForge, au mieux"] = fontforge_au_mieux(jeu, valeur, donnee)
    lignes["consensus des lettres"] = comme_l_outil(consensus_des_lettres(jeu) * jeu.echelle)
    lignes["l'œil, à l'aveugle"] = comme_l_outil(aveugle * jeu.echelle)
    lignes["l'œil, habitudes connues"] = comme_l_outil(informe * jeu.echelle)

    resultats = {}
    for nom, propose in lignes.items():
        resultats[nom] = bilan(jeu, toutes, propose)
        affiche(nom, resultats[nom])

    # le détail par type de paire, pour l'œil à l'aveugle
    casses = ("minuscule", "capitale", "chiffre", "ponctuation")
    detail = {}
    pose = jeu.y * jeu.echelle
    for bloc in range(16):
        s = (jeu.bloc == bloc) & jeu.vu
        if s.sum() < 1000:
            continue
        detail[f"{casses[bloc // 4]} puis {casses[bloc % 4]}"] = dict(
            correlation=entraine.correlation(lignes["l'œil, à l'aveugle"][s], pose[s], jeu.poids[s]),
            erreur=float(np.average(np.abs(lignes["l'œil, à l'aveugle"][s] - pose[s]), weights=jeu.poids[s])),
            sans_crenage=float(np.average(np.abs(pose[s]), weights=jeu.poids[s])),
        )
    with open(os.path.join(travail, "banc.json"), "w", encoding="utf-8") as sortie:
        json.dump(dict(resultats=resultats, par_type_de_paire=detail), sortie, ensure_ascii=False, indent=1)


# ---------------------------------------------------------------------------
# L'outil entier
# ---------------------------------------------------------------------------
def _une_police_par_l_outil(tache):
    """Le crénage que l'outil écrirait pour une police de maître, à côté de
    celui du dessinateur. Rend, par réglage, les valeurs proposées (millièmes
    de cadratin) à chaque étape de l'outil."""
    travail, maitre, fiche = tache
    sys.path.insert(0, os.path.join(ICI, ".."))
    import encre
    import kern_lab as outil_entier
    from modele import Modele

    modele = Modele(os.path.join(travail, "modele_passe1.npz"))
    vue, pose = maitre["V"], maitre["K"]
    unite = maitre["upm"] / 1000
    source = os.path.join(
        travail, "x", fiche["fam"], "package", "files",
        f"{fiche['fam']}-{fiche['ecr']}-{fiche['poids']}-{fiche['style']}.woff2",
    )
    de_l_encre = encre.Encre(vue, TTFont(source).getGlyphSet())
    bloc = vue["cat"][:, None] * 4 + vue["cat"][None, :]
    jugees = (pose != ILLISIBLE) & np.array(fiche["vu"])[bloc]  # les paires lisibles des blocs que le dessinateur a travaillés

    sortie = dict(pose=pose[jugees] / unite)
    sortie["0. aucun crénage"] = np.zeros(int(jugees.sum()))
    medianes = modele.habitudes(50, 50)
    # un dessinateur qui n'a presque pas créné de creux : on lui prête la profondeur du maître médian
    connues = (fiche["part"], fiche["ampleur"], medianes[2] if fiche["profondeur"] is None else fiche["profondeur"])
    for reglage, (part, ampleur, profondeur) in (("à l'aveugle", medianes), ("habitudes connues", connues)):
        brut = outil_entier.juge(vue, modele, part, ampleur, profondeur)
        propre = outil_entier.met_au_propre(brut, vue, vue["chars"], unite, outil_entier.garde_corps_pour(profondeur))
        if reglage == "habitudes connues":
            # Le réglage « --comme-avant » de l'outil : les mêmes habitudes, et
            # jamais plus serré que le maître ni plus de paires, type de paire
            # par type de paire.
            lisible = np.where(pose == ILLISIBLE, 0, pose)
            comme_avant = outil_entier.met_au_propre(
                brut, vue, vue["chars"], unite, outil_entier.garde_corps_pour(profondeur),
                outil_entier.plafond_de(lisible, vue["cat"], unite), outil_entier.quota_de(lisible, vue["cat"]),
            )
            sortie[COMME_AVANT] = comme_avant[jugees] / unite
        par_la_foret, _, _ = outil_entier.ecarte_ce_qui_se_cogne(
            propre, vue, vue["chars"], de_l_encre, modele, part, ampleur, unite, accents=False
        )
        ecarte, ecartees, _ = outil_entier.ecarte_ce_qui_se_cogne(
            propre, vue, vue["chars"], de_l_encre, modele, part, ampleur, unite
        )
        sortie[f"1. le jugement seul, {reglage}"] = comme_l_outil(brut[jugees] / unite)
        sortie[f"2. avec la mise au propre, {reglage}"] = propre[jugees] / unite
        sortie[f"3. en écartant ce que la forêt dit d'écarter, {reglage}"] = par_la_foret[jugees] / unite
        sortie[f"4. en écartant aussi les accents qui cognent, {reglage}"] = ecarte[jugees] / unite
        # les paires que l'outil a écartées : qu'en avait fait le maître ?
        sortie[f"écartées, {reglage}"] = [
            (vue["chars"][i] + vue["chars"][j], float(pose[i, j] / unite), float(ecarte[i, j] / unite), un_accent)
            for i, j, un_accent in ecartees
            if jugees[i, j]
        ]

    # Enfin le vrai outil, de bout en bout, sur une copie du fichier : il juge
    # tous les signes de la police (pas seulement l'alphabet lu chez les
    # maîtres), écrit, se relit. Une fois sans les deux garde-fous du dépôt,
    # une fois avec.
    dossier = tempfile.mkdtemp(dir=travail)
    copie = os.path.join(dossier, "copie.ttf")
    try:
        for etape, garde_fous in ((ENTIER_SANS_GARDE_FOUS, False), (ENTIER, True)):
            police = TTFont(source)
            police.flavor = None
            police.save(copie)
            # La copie porte le crénage de son maître : sans table rase, l'outil en
            # garderait les écarts, et le banc noterait une réponse soufflée.
            compte_rendu = outil_entier.crene(copie, modele, garde_fous=garde_fous, table_rase=True)
            police = TTFont(copie)
            numero = police.getReverseGlyphMap()
            places = [numero[nom] for nom in vue["noms"]]
            ecrit = outil_entier.ancien_crenage(police)[np.ix_(places, places)]
            sortie[etape] = ecrit[jugees] / unite
        sortie["compte rendu"] = compte_rendu
    except (outil_entier.PasPourMoi, ValueError) as raison:
        sortie["refus"] = str(raison)
    except Exception as plantage:  # un plantage de l'outil : on le compte, on ne le cache pas
        sortie["plantage"] = f"{fiche['fam']}-{fiche['ecr']}-{fiche['poids']}-{fiche['style']} : {plantage!r}"
    finally:
        shutil.rmtree(dossier, ignore_errors=True)
    if ENTIER not in sortie:
        sortie.pop(ENTIER_SANS_GARDE_FOUS, None)
    return sortie


def outil(travail):
    """L'outil entier sur les polices de la première passe, avec l'œil que
    « entraine.py epreuve » a gardé de cette passe : il ne les a jamais vues.

    Ce banc répond à deux questions. La mise au propre de l'outil (mêmes
    flancs même crénage, la lettre accentuée qui suit sa lettre nue, les
    chiffres tabulaires laissés en colonnes, le garde-corps) rapproche-t-elle
    des maîtres, ou en éloigne-t-elle ? Et les paires que l'outil écarte parce
    qu'elles se cognent, les maîtres les écartent-ils aussi ? Ici toutes les
    paires comptent, chaque police pèse autant qu'une autre.
    """
    with open(os.path.join(travail, "polices.json"), encoding="utf-8") as entree:
        fiches = [f for f in json.load(entree) if f["pli"] == 0]
    with open(os.path.join(travail, "maitres.pkl"), "rb") as entree:
        maitres = {(p["fam"], p["ecr"], p["poids"], p["style"]): p for p in pickle.load(entree)}
    taches = [(travail, maitres[(f["fam"], f["ecr"], f["poids"], f["style"])], f) for f in fiches]
    with ProcessPoolExecutor() as fils:
        resultats = list(fils.map(_une_police_par_l_outil, taches))

    bilans = {}
    refus = [r["refus"] for r in resultats if "refus" in r]
    plantages = [r["plantage"] for r in resultats if "plantage" in r]
    crenees_par_l_outil = [r for r in resultats if ENTIER in r]
    etapes = [(nom, nom, resultats) for nom in sorted({n for r in resultats for n in r if n[0].isdigit() and n[0] < "5"})]
    # L'outil entier refuse quelques polices : pour comparer, on redonne les
    # étapes d'avant sur les seules polices qu'il a crénées.
    memes = "sur les polices que l'outil entier a crénées"
    etapes += [
        (f"0. aucun crénage, {memes}", "0. aucun crénage", crenees_par_l_outil),
        (f"4. en écartant aussi les accents qui cognent, à l'aveugle, {memes}",
         "4. en écartant aussi les accents qui cognent, à l'aveugle", crenees_par_l_outil),
        (ENTIER_SANS_GARDE_FOUS, ENTIER_SANS_GARDE_FOUS, crenees_par_l_outil),
        (ENTIER, ENTIER, crenees_par_l_outil),
    ]
    for nom, cle, retenues in etapes:
        erreurs, erreurs_crenees, correlations = [], [], []
        for r in retenues:
            pose, propose = r["pose"], r[cle]
            erreurs.append(np.abs(propose - pose).mean())
            if (pose != 0).any():
                erreurs_crenees.append(np.abs(propose - pose)[pose != 0].mean())
            correlations.append(entraine.correlation(propose, pose, np.ones(len(pose))))
        bilans[nom] = dict(
            polices=len(retenues),
            erreur=float(np.mean(erreurs)),
            erreur_paires_crenees=float(np.mean(erreurs_crenees)),
            correlation_par_police=float(np.nanmedian(correlations)),
            crenages_profonds=entraine.crenages_profonds(
                [(r["pose"], np.asarray(r[cle]), np.ones(len(r["pose"]))) for r in retenues]
            ),
        )
        print(
            f"{nom:112s} {len(retenues):3d} polices | erreur {bilans[nom]['erreur']:5.2f} | paires crénées "
            f"{bilans[nom]['erreur_paires_crenees']:5.2f} | corrélation par police {bilans[nom]['correlation_par_police']:.3f}",
            flush=True,
        )
        entraine.affiche_les_profonds(bilans[nom]["crenages_profonds"])
    bilans["l'outil entier"] = dict(
        polices_crenees=len(crenees_par_l_outil),
        refus={raison: refus.count(raison) for raison in sorted(set(refus))},
        plantages=plantages,
        garde_fous={
            nom: float(np.median([
                int(ligne.split(" : ")[1].split()[0])
                for r in resultats if "compte rendu" in r
                for ligne in r["compte rendu"]["garde_fous"] if ligne.startswith(nom + " : ") and "paires" in ligne
            ] or [0]))
            for nom in ("apostrophes", "collisions")
        },
    )
    print("l'outil entier :", bilans["l'outil entier"], flush=True)

    for reglage in ("à l'aveugle", "habitudes connues"):
        for raison, garde in (("la forêt", lambda paire: not paire[3]), ("un accent qui cogne", lambda paire: paire[3])):
            ecartees = [paire for r in resultats for paire in r[f"écartées, {reglage}"] if garde(paire)]
            if not ecartees:
                continue
            par_paire = {}
            for signes, du_maitre, _, _ in ecartees:
                total, aussi = par_paire.get(signes, (0, 0))
                par_paire[signes] = (total + 1, aussi + (du_maitre >= entraine.ZONE_MORTE))
            frequentes = sorted(par_paire.items(), key=lambda p: -p[1][0])[:40]
            du_maitre = np.array([paire[1] for paire in ecartees])
            b = bilans[f"écartées par {raison}, {reglage}"] = dict(
                paires=len(ecartees),
                polices_concernees=sum(
                    1 for r in resultats if any(garde(paire) for paire in r[f"écartées, {reglage}"])
                ),
                que_le_maitre_avait_ecartees=float((du_maitre >= entraine.ZONE_MORTE).mean()),
                que_le_maitre_avait_rapprochees=float((du_maitre <= -entraine.ZONE_MORTE).mean()),
                ecartement_median_de_l_outil=float(np.median([paire[2] for paire in ecartees])),
                ecartement_median_du_maitre=float(
                    np.median(du_maitre[du_maitre >= entraine.ZONE_MORTE]) if (du_maitre >= entraine.ZONE_MORTE).any() else 0
                ),
                les_plus_frequentes={signes: f"{aussi} sur {total}" for signes, (total, aussi) in frequentes},
            )
            print(
                f"paires écartées par {raison}, {reglage} : {b['paires']} dans {b['polices_concernees']} polices | "
                f"le maître les avait écartées lui aussi : {100 * b['que_le_maitre_avait_ecartees']:.0f} % | "
                f"rapprochées : {100 * b['que_le_maitre_avait_rapprochees']:.0f} % | écartement médian : "
                f"{b['ecartement_median_de_l_outil']:.0f} (l'outil), {b['ecartement_median_du_maitre']:.0f} (le maître)"
            )
            print("   " + "  ".join(f"{signes} {compte}" for signes, compte in b["les_plus_frequentes"].items()))
    with open(os.path.join(travail, "banc_outil.json"), "w", encoding="utf-8") as sortie:
        json.dump(bilans, sortie, ensure_ascii=False, indent=1)


# ---------------------------------------------------------------------------
# Les capitales déplacées
# ---------------------------------------------------------------------------
# De combien on déplace les capitales, de chaque côté, en fûts à fûts (le blanc entre deux n).
CAPITALES_DEPLACEES = (
    ("telles quelles", 0.0),
    ("écartées d'un demi fût à fût", 0.5),
    ("resserrées d'un quart de fût à fût", -0.25),
)
TYPES_DE_PAIRES = {  # casse du premier signe × 4 + casse du second (0 minuscule, 1 capitale, 2 chiffre, 3 ponctuation)
    "capitale puis capitale": (5,),
    "capitale puis minuscule": (4,),
    "minuscule puis capitale": (1,),
    "capitale et ponctuation": (7, 13),
    "sans capitale": (0, 2, 3, 8, 10, 11, 12, 14, 15),
}


def ecarte_les_capitales(police, pas):
    """Écarte toutes les capitales d'une police de `pas` unités de chaque côté
    (les resserre si `pas` est négatif). Leur dessin ne change pas : c'est leur
    approche qui bouge, comme si le dessinateur les avait espacées autrement."""
    if "glyf" not in police:
        raise ValueError("le banc ne sait déplacer que des contours TrueType")
    oeil = entraine.oeil
    contours, chasses = police["glyf"], police["hmtx"]
    capitales = {nom for code, nom in police.getBestCmap().items() if oeil.casse(chr(code)) == oeil.CAPITALE}
    for nom in police.getGlyphOrder():
        glyphe = contours[nom]
        if glyphe.isComposite():
            # Un composant qui est lui-même une capitale se déplace avec elle : dans une capitale
            # (É), c'est l'accent qu'il faut faire suivre ; ailleurs, c'est elle qu'on retient.
            for composant in glyphe.components:
                suit_deja = composant.glyphName in capitales
                if hasattr(composant, "x") and suit_deja != (nom in capitales):
                    composant.x += pas if nom in capitales else -pas
        elif nom in capitales and glyphe.numberOfContours > 0:
            glyphe.coordinates.translate((pas, 0))
    for nom in capitales:
        contours[nom].recalcBounds(contours)
        chasse, approche = chasses[nom]
        chasses[nom] = (chasse + 2 * pas, approche + pas)


def _une_police_aux_capitales_deplacees(tache):
    """Ce que l'œil propose pour les paires d'une police, ses capitales telles
    quelles puis déplacées : par cas, les valeurs en hauteurs d'x."""
    travail, fiche, premier, second, habitudes = tache
    oeil = entraine.oeil
    modele = entraine.le_modele.Modele(os.path.join(travail, "modele_passe1.npz"))
    source = os.path.join(
        travail, "x", fiche["fam"], "package", "files",
        f"{fiche['fam']}-{fiche['ecr']}-{fiche['poids']}-{fiche['style']}.woff2",
    )
    fut_a_fut = oeil.regarde(TTFont(source), fiche["chars"])["d"]
    sortie = {}
    for cas, part in CAPITALES_DEPLACEES:
        police = TTFont(source)
        ecarte_les_capitales(police, round(part * fut_a_fut))
        vue = oeil.regarde(police, fiche["chars"])
        rang = np.array([vue["chars"].index(caractere) for caractere in fiche["chars"]])
        i, j = rang[premier], rang[second]
        traits = np.zeros((len(i), oeil.NB_TRAITS), np.float32)
        for un in np.unique(i):
            lignes = np.where(i == un)[0]
            traits[lignes] = oeil.traits(vue, int(un))[j[lignes]]
        sortie[cas] = modele.juge(traits, *habitudes).astype(np.float32)
    return sortie


def rythme(travail):
    """Les capitales déplacées.

    Un crénage se compte depuis l'approche : si un dessinateur écarte ou
    resserre toutes ses capitales d'un même pas, le bon crénage ne bouge pas.
    On le fait donc aux polices de la première passe, que l'œil de cette passe
    n'a jamais vues, et on lui demande de les juger à l'aveugle : il doit
    proposer la même chose, et rester aussi près du maître.
    """
    jeu = Jeu(travail)
    apprises = np.unique(jeu.police[(jeu.pli != 0) & jeu.vu])
    habitudes = jeu.habitudes_medianes(apprises)
    du_pli = jeu.pli == 0
    lignes_de = {int(p): np.where(jeu.police == p)[0] for p in np.unique(jeu.police[du_pli])}
    taches = [(travail, jeu.fiches[p], jeu.premier[l], jeu.second[l], habitudes) for p, l in lignes_de.items()]
    with ProcessPoolExecutor() as fils:
        resultats = list(fils.map(_une_police_aux_capitales_deplacees, taches))

    pose = jeu.y * jeu.echelle
    poids = jeu.poids * jeu.vu
    bilans = {}
    print(f"les capitales déplacées : {len(lignes_de)} polices jamais vues, à l'aveugle | écart moyen avec le maître, en millièmes")
    print(f"{'':36s}{'toutes':>8s}" + "".join(f"{nom:>26s}" for nom in TYPES_DE_PAIRES) + "   capitales rapprochées entre elles")
    for cas, _ in CAPITALES_DEPLACEES:
        propose = np.zeros(jeu.n, np.float32)
        for lignes, resultat in zip(lignes_de.values(), resultats):
            propose[lignes] = resultat[cas]
        propose = comme_l_outil(propose * jeu.echelle)
        erreur = np.abs(propose - pose)
        entre_capitales = du_pli & (jeu.bloc == 5) & (poids > 0)
        bilans[cas] = dict(
            erreur=float(np.average(erreur[du_pli], weights=poids[du_pli])),
            par_type_de_paire={
                nom: float(np.average(erreur[du_pli & np.isin(jeu.bloc, blocs)], weights=poids[du_pli & np.isin(jeu.bloc, blocs)]))
                for nom, blocs in TYPES_DE_PAIRES.items()
            },
            capitales_rapprochees_entre_elles=float(np.average(propose[entre_capitales] < 0, weights=poids[entre_capitales])),
        )
        b = bilans[cas]
        print(
            f"{cas:36s}{b['erreur']:8.2f}" + "".join(f"{valeur:26.2f}" for valeur in b["par_type_de_paire"].values())
            + f"{100 * b['capitales_rapprochees_entre_elles']:12.0f} %",
            flush=True,
        )
    print(f"{'aucun crénage':36s}{np.average(np.abs(pose)[du_pli], weights=poids[du_pli]):8.2f}" + "".join(
        f"{np.average(np.abs(pose)[du_pli & np.isin(jeu.bloc, blocs)], weights=poids[du_pli & np.isin(jeu.bloc, blocs)]):26.2f}"
        for blocs in TYPES_DE_PAIRES.values()
    ))
    with open(os.path.join(travail, "banc_rythme.json"), "w", encoding="utf-8") as sortie:
        json.dump(bilans, sortie, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    {"fontforge": fontforge, "juge": juge, "outil": outil, "rythme": rythme}[sys.argv[1]](sys.argv[2])
