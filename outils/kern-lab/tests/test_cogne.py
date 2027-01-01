"""La forêt de ce qui se cogne est la moyenne de plusieurs forêts.

    python3 -m pytest outils/kern-lab/tests -q

Une seule forêt tranche les cas limites au hasard de son tirage : d'une graine
à l'autre, elle n'écarte pas les mêmes paires. On en apprend donc plusieurs, et
leur avis est la moyenne des leurs (entrainement/cogne.py). Ici on vérifie que
la forêt rangée dans le modèle dit bien cette moyenne, sur de petites forêts
apprises pour l'occasion. Il faut LightGBM, comme pour tout l'entraînement :
sans lui, ces essais sont sautés.
"""
import os
import shutil
import sys

import numpy as np
import pytest

lgb = pytest.importorskip("lightgbm")

ICI = os.path.dirname(os.path.abspath(__file__))
KERN_LAB = os.path.normpath(os.path.join(ICI, ".."))
sys.path.insert(0, KERN_LAB)
sys.path.insert(0, os.path.join(KERN_LAB, "entrainement"))
sys.dont_write_bytecode = True
import cogne  # noqa: E402
import modele  # noqa: E402
import oeil  # noqa: E402

TRAITS = oeil.NB_TRAITS + 2  # ce que la forêt regarde : les traits de la paire, la part et l'ampleur


def exemples(nombre=800, graine=0):
    """Des paires inventées : des traits tirés au hasard, et une réponse qui en dépend."""
    hasard = np.random.default_rng(graine)
    X = hasard.normal(size=(nombre, TRAITS)).astype(np.float32)
    ecartee = X[:, 0] + 0.5 * X[:, 1] * X[:, 2] + hasard.normal(scale=0.5, size=nombre) > 0
    return X, ecartee, np.ones(nombre)


def petite_foret(X, ecartee, feuilles, arbres, graine):
    reglages = dict(
        objective="binary", num_leaves=feuilles, min_data_in_leaf=5, bagging_fraction=0.7, bagging_freq=1,
        feature_fraction=0.7, num_threads=1, verbose=-1, seed=graine,
    )
    return lgb.train(reglages, lgb.Dataset(X, ecartee.astype(int)), num_boost_round=arbres)


@pytest.fixture(scope="module")
def trois_forets():
    """Trois forêts qui n'ont ni le même nombre d'arbres, ni des arbres de la même taille."""
    X, ecartee, _ = exemples()
    return X, [petite_foret(X, ecartee, feuilles, arbres, graine) for graine, (feuilles, arbres) in enumerate([(7, 12), (15, 9), (4, 15)])]


def test_la_moyenne_de_plusieurs_forets_rend_la_moyenne_de_leurs_avis(trois_forets):
    X, forets = trois_forets
    moyenne = modele.Foret(*modele.moyenne_de_forets([modele.depuis_lightgbm(f.model_to_string()) for f in forets]))
    attendu = np.mean([f.predict(X, raw_score=True) for f in forets], axis=0)
    assert moyenne.nb_arbres == 12 + 9 + 15
    assert moyenne.somme(X) == pytest.approx(attendu, abs=1e-5)
    # … et ce n'est l'avis d'aucune des trois
    assert all(np.abs(f.predict(X, raw_score=True) - attendu).max() > 0.1 for f in forets)


def test_la_moyenne_d_une_seule_foret_est_cette_foret(trois_forets):
    X, forets = trois_forets
    seule = modele.depuis_lightgbm(forets[0].model_to_string())
    assert modele.Foret(*modele.moyenne_de_forets([seule])).somme(X) == pytest.approx(modele.Foret(*seule).somme(X), abs=1e-9)


def test_la_foret_s_apprend_avec_plusieurs_graines(monkeypatch):
    monkeypatch.setattr(cogne, "ARBRES", 15)
    X, ecartee, poids = exemples()
    forets = cogne.apprend(X, ecartee, poids)
    assert len(forets) == len(cogne.GRAINES) > 1
    avis = [f.predict(X) for f in forets]
    assert all(np.abs(avis[0] - autre).max() > 0.01 for autre in avis[1:]), "deux graines ont donné la même forêt"


def test_l_avis_de_l_entrainement_est_celui_du_modele_range(tmp_path, monkeypatch):
    """Ce que cogne.py mesure dans ses cinq passes est ce que l'outil lira dans modele.npz."""
    monkeypatch.setattr(cogne, "ARBRES", 15)
    X, ecartee, poids = exemples()
    forets = cogne.apprend(X, ecartee, poids)
    chemin = shutil.copyfile(os.path.join(KERN_LAB, "modele.npz"), str(tmp_path / "modele.npz"))
    cogne.range_la_foret(chemin, forets, len(X))
    relu = modele.Modele(chemin)
    part, ampleur = 0.2, 0.05
    memes_habitudes = np.hstack([X[:, : oeil.NB_TRAITS], np.tile(np.float32([part, ampleur]), (len(X), 1))])
    assert relu.ecarterait(X[:, : oeil.NB_TRAITS], part, ampleur) == pytest.approx(cogne.avis(forets, memes_habitudes), abs=1e-5)
    assert relu.infos["paires_qui_se_cognent"] == len(X)
    assert relu.forets[modele.FORET_DE_CE_QUI_SE_COGNE].nb_arbres == 15 * len(cogne.GRAINES)
