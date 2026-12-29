# Fe₃C

Des capitales en fer forgé. Création de LaFleurStudio, 3 graisses, avec ou sans rivets. Dans les menus, elle s'appelle `Fe3C`, et `Fe3C Lisse` sans les rivets.

Fe₃C, c'est le carbure de fer : trois atomes de fer pour un de carbone. Les métallurgistes l'appellent cémentite. C'est ce composé, très dur, qui durcit l'acier.

## D'où elle vient

Elle est **inspirée d'une grille en fer forgé**, sur une porte à Prague : barres plates, cornes, pointes, volutes, anneaux l'un dans l'autre, rivets.
On a pris ces pièces une par une, et on en a fait un alphabet. Tout est dessiné à neuf.

![La porte de Prague, dessinée](porte.svg)

Le dessin de la porte sort du même moteur que les lettres : `python3 source/porte.py`.

## La recette

- **Deux dessins, une seule hauteur** : les majuscules tapent les lettres forgées, les minuscules tapent les lettres simples.
- **Une seule pièce** : chaque lettre tient d'un bloc, comme une vraie grille.
- **Les rivets** : là où deux fers se croisent, un trou.
- **La version Lisse** : les mêmes lettres sans les trous, à la même largeur. On passe de l'une à l'autre sans que le texte bouge.
- **L'épaisseur** : 38, 54 ou 74 unités. Les volutes et les pointes changent avec elle.
- **Le pied court** : quand deux pieds se font face (`RA`, `MA`), le premier se raccourcit tout seul.
- **Le crénage sur mesure** : le blanc entre deux lettres est mesuré, graisse par graisse, même entre une forgée et une simple.

## OpenType

| Code | Effet |
|---|---|
| `ss01` | Tout en lettres simples, même les majuscules |
| `tnum` | La même largeur pour tous les chiffres |

## Les graisses

| Style | Poids | Fer |
|---|---|---|
| Light | 300 | 38 |
| Regular | 400 | 54 |
| Bold | 700 | 74 |

## Les fichiers

| Fichier | Ce que c'est |
|---|---|
| `Fe3C.zip` | Les 3 graisses, avec et sans rivets, en TTF + licence |
| `fonts/ttf/` | Pour installer sur un ordinateur (384 glyphes par graisse) |
| `fonts/woff2/` | Pour le web |
| `source/` | Le moteur : `formes.py` (la barre qu'on plie), `lettres.py` (les lettres), `signes.py` (chiffres, ponctuation, signes, accents), `jeu.py`, `espace.py` (espacement et crénage), `regles.py` (OpenType), `fabrique.py`, `porte.py` (le dessin de la porte) |

## Refabriquer

```
pip install fonttools skia-pathops shapely numpy brotli uharfbuzz pytest
python3 source/build_all.py
python3 -m pytest source/tests
```

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite : info@lafleurstudio.ch. Voir [`LICENCE.txt`](LICENCE.txt).
