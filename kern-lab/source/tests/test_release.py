"""La page de release dit ce qui a été mesuré, et le fichier publié est bien celui que donnent ses sources."""
import importlib.util
import os
import re

ICI = os.path.dirname(os.path.abspath(__file__))
RELEASE = os.path.join(ICI, "..", "..", "release")
chemin = importlib.util.spec_from_file_location("page_de_release", os.path.join(RELEASE, "source", "page.py"))
release = importlib.util.module_from_spec(chemin)
chemin.loader.exec_module(release)


def publiee():
    with open(os.path.join(RELEASE, "index.html"), encoding="utf-8") as f:
        return f.read()


def test_la_page_publiee_sort_de_ses_sources():
    assert publiee() == release.page()


def test_rien_n_est_reste_a_remplir():
    assert not re.search(r"\{\{|@@", publiee())


def test_le_tableau_dit_la_meme_chose_que_la_version_pure():
    with open(os.path.join(ICI, "..", "..", "..", "outils", "kern-lab", "README.md"), encoding="utf-8") as f:
        readme = f.read()
    noms = dict(ff_calibre="FontForge, calibré", ff_mieux="FontForge, au mieux", consensus="Consensus des lettres", aveugle="**Kern Lab, à l'aveugle**", informe="Kern Lab, habitudes connues")
    for cle, nom in noms.items():
        b = release.M["banc"][cle]
        ligne = next(l for l in readme.splitlines() if l.startswith(f"| {nom} |")).replace("*", "")
        for v, n in ((b["correlation"], 3), (b["erreur"], 2), (b["erreur_paires_crenees"], 2), (b["erreur_texte_courant"], 2), (100 * b["crenees_a_tort"], 1), (100 * b["oubliees"], 1)):
            assert f"| {release.fr(v, n)} " in ligne, (nom, release.fr(v, n), ligne)


def test_les_liens_internes_menent_quelque_part():
    page = publiee()
    for ancre in re.findall(r'href="#([^"]+)"', page):
        assert f'id="{ancre}"' in page, ancre
    for lien in re.findall(r'(?:href|src)="(\.\.?/[^"#]*|[a-z]+\.webp)"', page):
        assert os.path.exists(os.path.join(RELEASE, lien)), lien
