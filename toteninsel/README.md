# Toteninsel

Une grotesque Bauhaus, pliée dans un ruban. Création de LaFleurStudio, 5 graisses.

*Die Toteninsel* (« L'île des morts ») est le tableau le plus connu du peintre bâlois Arnold Böcklin. L'original de 1904 porte le nom du peintre, celle-ci porte le nom du tableau.

## D'où elle vient

Elle est **inspirée d'Arnold Böcklin**, un caractère Art nouveau de la fonderie Otto Weisert (Stuttgart, 1904), vu sur une enseigne à Prague, et **du Bauhaus**.
De la première, elle garde une idée : le trait qui s'enroule, puis passe devant la lettre. Du second, elle prend la règle, le compas, l'épaisseur unique et l'alphabet unique.
Aucun contour n'est repris : tout est dessiné à neuf.

## La recette

- **Le ruban** : il part de la tête de la lettre, fait demi-tour et redescend à 30 degrés. Il passe devant la hampe.
- **La fente** : un blanc de chaque côté du ruban, là où il croise. De 17 unités (Thin) à 29 (Black).
- **Une seule épaisseur** par graisse : 20, 46, 72, 100 et 128 unités.
- **Des droites et des arcs de cercle**, rien d'autre.
- **Un seul alphabet** : les minuscules tapent les capitales. H, M, N et W ont leur forme de minuscule.
- **Le crénage sur mesure** : le blanc entre deux lettres est mesuré bande par bande, graisse par graisse.

`tnum` donne la même largeur à tous les chiffres.

## Les graisses

| Style | Poids | Ruban |
|---|---|---|
| Thin | 100 | 20 |
| Light | 300 | 46 |
| Regular | 400 | 72 |
| Bold | 700 | 100 |
| Black | 900 | 128 |

## Les fichiers

| Fichier | Ce que c'est |
|---|---|
| `Toteninsel.zip` | Les 5 graisses en TTF + licence |
| `fonts/ttf/` | Pour installer sur un ordinateur (234 glyphes par graisse) |
| `fonts/woff2/` | Pour le web |
| `source/` | Le moteur : `formes.py` (le ruban), `lettres.py` (lettres et chiffres), `signes.py` (ponctuation, signes, accents), `jeu.py`, `espace.py` (espacement et crénage), `regles.py` (OpenType), `fabrique.py` |

## Refabriquer

```
pip install fonttools skia-pathops shapely numpy brotli uharfbuzz pytest
python3 source/build_all.py
python3 -m pytest source/tests
```

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite : info@lafleurstudio.ch. Voir [`LICENCE.txt`](LICENCE.txt).
