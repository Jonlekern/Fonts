# FeAu

Des capitales en fer noir et or. Création de LaFleurStudio, 3 graisses, en couleur, en une seule couleur, ou en plaques à empiler.

Fe, c'est le symbole du fer. Au, celui de l'or. Sa sœur, [Fe₃C](../fe3c/), vient elle aussi d'une porte de Prague, mais sans or.

## D'où elle vient

Elle est **inspirée d'un grand portail baroque**, à Prague : longues barres fines, volutes au bout plein, lyres, anneaux ovales, colliers d'or, pousses de feuilles et coquille dorées.
On a pris ces pièces une par une, et on en a fait un alphabet. Tout est dessiné à neuf.

## Les quatre familles

| Famille | Ce que c'est |
|---|---|
| `FeAu` | La fonte en couleur. Le fer prend la couleur du texte, l'or est dans la palette (une pour fond clair, une pour fond sombre) |
| `FeAu Uni` | Une seule couleur : le fer s'écarte un peu autour de l'ornement. Pour un tampon, une gravure, un vinyle |
| `FeAu Fer` | La plaque du fer, à mettre dessous |
| `FeAu Or` | La plaque de l'or, à mettre dessus. Les lettres sans or y laissent leur place vide : c'est voulu |

Mêmes largeurs, même crénage : on passe de l'une à l'autre sans que le texte bouge.

## La recette

- **Deux dessins, une seule hauteur** : les majuscules tapent les lettres dorées, les minuscules tapent les mêmes lettres sans l'or, plus calmes.
- **L'épaisseur** : 34, 46 ou 63 unités. Les volutes, les colliers et les feuilles changent avec elle.
- **Le pied droit** : quand un A ou un R touche presque sa voisine (`RA`, `LA`, `AA`), la volute de ce côté disparaît toute seule.
- **Le crénage sur mesure** : le blanc entre deux lettres est mesuré, graisse par graisse.

## OpenType

| Code | Effet |
|---|---|
| `ss01` | Tout en lettres nues, même les majuscules et les chiffres |
| `tnum` | La même largeur pour tous les chiffres |

## Les graisses

| Style | Poids | Fer |
|---|---|---|
| Light | 300 | 34 |
| Regular | 400 | 46 |
| Bold | 700 | 63 |

## Les fichiers

| Fichier | Ce que c'est |
|---|---|
| `FeAu.zip` | Les 3 graisses des quatre familles, en TTF + licence |
| `fonts/ttf/` | Pour installer sur un ordinateur (448 glyphes par graisse) |
| `fonts/woff2/` | Pour le web |
| `source/` | Le moteur : `formes.py` (la barre qu'on plie), `atelier.py` (les pièces : crosse, lyre, bague, feuille, coquille), `lettres.py` (les lettres), `signes.py` (chiffres, ponctuation, signes, accents), `jeu.py`, `espace.py` (espacement et crénage), `regles.py` (OpenType), `fabrique.py` |

## Refabriquer

```
pip install fonttools skia-pathops shapely numpy brotli uharfbuzz pytest
python3 source/build_all.py
python3 -m pytest source/tests
```

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite : info@lafleurstudio.ch. Voir [`LICENCE.txt`](LICENCE.txt).
