# Doublure

Des capitales évasées, fendues en deux par un filet. Police d'enseigne de LaFleurStudio, **d'après une enseigne de boutique vue à Vienne**.

La doublure est le tissu cousu à l'intérieur d'un manteau. Ici, c'est chaque trait gras qui est doublé.

## La recette

- **L'enseigne** : ses lettres ont été redressées, mesurées et reprises au plus près. Ce dessin-là n'est pas de LaFleurStudio. Le reste de l'alphabet, les chiffres, les signes et les accents sont dessinés avec la même règle.
- **Le filet** : un trait gras est fait de deux lames séparées par 28 unités de blanc. Un trait maigre est une seule lame. Le filet traverse toute la lettre.
- **Les lunes** : dans les rondes, la lame de dehors devient un croissant (O, C, D, G, B, P, R, 3, 5, 6, 8, 9, 0).
- **Les bouts** : pas d'empattement. Chaque lame s'ouvre à ses deux bouts, coupés à plat.
- **Le crénage sur mesure** : le blanc entre deux lettres est mesuré bande par bande. Il fait en général trois fois le filet, pour qu'on ne les confonde pas.

Tout en capitales : les minuscules tapent les capitales. Faite pour les grandes tailles : sous 30 px, le filet se referme.

`tnum` donne la même largeur à tous les chiffres.

## Les fichiers

| Fichier | Ce que c'est |
|---|---|
| `Doublure.zip` | La police en TTF + licence |
| `fonts/ttf/Doublure-Regular.ttf` | Pour installer sur un ordinateur (234 glyphes) |
| `fonts/woff2/Doublure-Regular.woff2` | Pour le web |
| `source/` | Le moteur : `formes.py` (les briques), `capitales.py`, `chiffres.py`, `signes.py` (ponctuation, signes, accents), `jeu.py`, `espace.py` (espacement et crénage), `regles.py` (OpenType), `fabrique.py` |

## Refabriquer

```
pip install fonttools skia-pathops shapely numpy brotli uharfbuzz pytest
python3 source/build_all.py
python3 -m pytest source/tests
```

## Licence

Doublure est distribuée sous **SIL Open Font License 1.1** (voir [`OFL.txt`](OFL.txt)).
Libre et gratuite, y compris pour un usage commercial. La police ne peut pas être vendue seule, et la licence doit l'accompagner.
