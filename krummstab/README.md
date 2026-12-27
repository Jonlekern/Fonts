# Krummstab

Gothique allemande de LaFleurStudio, **dessinée à neuf**, à la plume large, avec un curseur qui la tord.

Le Krummstab est la crosse de l'évêque, l'emblème de Bâle. Les capitales de la police s'enroulent comme elle.

## La recette

- **Une seule plume** : 112 unités de large, 15 d'épaisseur, tenue à 40°. Toute l'encre vient d'elle : les pleins quand elle descend, les déliés quand elle glisse sur sa tranche, les losanges quand elle se pose.
- **Un squelette par lettre** : on ne dessine pas le contour, on dessine le geste. La plume l'écrit ensuite.
- **La torsion** (`TORS`, de 0 à 100) : le squelette se plie, puis la plume le réécrit. Les pleins et les déliés gardent leur épaisseur à toutes les positions. La largeur des lettres et le crénage ne changent pas : la mise en page reste en place.
- **Trois capitales par lettre** :
  - au début d'une phrase, une crosse en haut, une en bas, des épines sur le dos et un petit losange entre les deux. Les rondes (C, E, G, O, Q, Œ, Ø) n'ont que la crosse du bas ;
  - dans la phrase, plus d'épines, et une seule crosse au plus ;
  - dans un mot tout en capitales, plus de crosse.

  Le choix est automatique (`calt`). Il tient compte de la ponctuation, des guillemets et des abréviations courantes (« M. », « Dr. », « z. B. »).
- **Le petit e** : sur ä, ö et ü, le tréma est un petit e, comme dans l'écriture allemande d'autrefois. `ss01` remet les deux points. Ils reviennent seuls quand la langue du texte est indiquée (espagnol, catalan, portugais, turc, azéri, néerlandais, finnois, estonien, hongrois, slovaque).
- **Onze croix**, à la même plume : ✝ ✞ ✟ ☨ ☦ ☩ ♰ ✢ ✚ † ‡.
- **Le crénage sur mesure** : le blanc entre deux lettres est mesuré bande par bande, aux trois positions du curseur. Chaque paire vise le même blanc moyen, et deux encres ne se touchent jamais. Les lettres accentuées ont leurs propres exceptions. L'espace entre deux mots s'élargit quand une crosse passe dedans.

## Les fonctions OpenType

| Fonction | Ce qu'elle fait |
|---|---|
| `calt` | Les trois capitales (active par défaut) |
| `liga` | ch et ck collés (active par défaut) |
| `ss01` | Deux points sur ä, ö, ü |
| `ss02` | Formes de manuscrit : a à deux étages, hampes fourchues, C, E, G brisés |
| `ss03`, `hist` | Le s long à l'intérieur des mots |
| `ss04` | Capitales à épines partout |
| `ss05` | Capitales sans crosse |
| `tnum` | Chiffres de tableau, tous de la même largeur |

## Les fichiers

| Fichier | Ce que c'est |
|---|---|
| `fonts/variable/Krummstab[TORS].ttf` | La variable, un curseur |
| `fonts/ttf/Krummstab-Regular.ttf` | Torsion 0 |
| `fonts/ttf/Krummstab-Krumm.ttf` | Torsion 50 |
| `fonts/ttf/Krummstab-GanzKrumm.ttf` | Torsion 100 |
| `fonts/woff2/` | Les mêmes, pour le web |
| `source/` | Le moteur : `plume.py` (la plume et la torsion), `contour.py` (l'encre), `minuscules.py`, `capitales.py`, `signes.py`, `jeu.py` (accents), `espace.py` (espacement et crénage), `regles.py` (OpenType), `fabrique.py` |

## Refabriquer

```
pip install fonttools shapely numpy scipy brotli uharfbuzz pytest
python3 source/build_all.py
python3 -m pytest source/tests
```

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite : info@lafleurstudio.ch. Voir `LICENCE.txt`.
