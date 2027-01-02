# Quand le dessin d'Overshoot change : le reporter dans ШКВАЛ sans toucher au reste.
#
#   python3 shkval/source/reporter.py      corrige les 18 OTF sur place
#
# Ensuite : python3 outils/breed.py --woff2 shkval, puis python3 outils/breed.py (version, page, zip).
#
# Pourquoi pas build_all.py : depuis la fabrication, les fichiers livrés ont reçu leur crénage et leurs espaces.
# Tout refabriquer les effacerait. Ici, la fabrique redessine ШКВАЛ dans un dossier à part, à partir des fichiers Overshoot du moment,
# et seuls les dessins qui ont changé passent dans les fichiers livrés. La chasse, le crénage, les espaces et les noms restent.
# Si une retouche a mangé le blanc entre deux signes (la jambe du & contre le А), ce blanc est rendu, avec la même règle qu'Overshoot.
import importlib.util, os, shutil, sys, tempfile
from fontTools.ttLib import TTFont

ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from mesures import GRAISSES, NOMS
from fabrique import construit

plan = importlib.util.spec_from_file_location('retouches_overshoot', os.path.join(ICI, '..', '..', 'overshoot', 'source', 'retouches.py'))
overshoot = importlib.util.module_from_spec(plan); plan.loader.exec_module(overshoot)
LIVRES = os.path.join(ICI, '..', 'fonts', 'otf')


def reporter(nom, neuf, essai):
    livre = os.path.join(LIVRES, nom); f, n = TTFont(livre), TTFont(neuf); a, b = f.getGlyphSet(), n.getGlyphSet(); fait = {}
    for g in n.getGlyphOrder():
        if g not in a: raise SystemExit(f'{nom} : {g} manque dans le fichier livré')
        if f['hmtx'][g][0] != n['hmtx'][g][0]: raise SystemExit(f'{nom} : la chasse de {g} a changé, il faut refabriquer la police')
        dessin = overshoot.lire(b, g)
        if overshoot.lire(a, g) != dessin: fait[g] = dessin
    if not fait: return [], 0
    for g, dessin in fait.items(): overshoot.ecrire(f, g, dessin)
    sortie = os.path.join(essai, 'retouche-' + nom); f.save(sortie)
    paires = overshoot.desserrer(livre, sortie, fait); shutil.copyfile(sortie, livre)
    return list(fait), len(paires)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as essai:
        for d in ('otf', 'woff2'): os.makedirs(os.path.join(essai, d))
        for g, n in zip(GRAISSES, NOMS):
            for it in (False, True):
                construit(g, it, essai); nom = f'SHKVAL-{n}{"Italic" if it else ""}.otf'
                fait, paires = reporter(nom, os.path.join(essai, 'otf', nom), essai)
                print(f'{nom:28} {len(fait)} signes reportés, {paires} paires desserrées')
