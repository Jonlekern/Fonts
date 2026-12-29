# Échoppe

Gothique brisée de LaFleurStudio, **dessinée à neuf**, avec un outil d'établi à gauche de chaque capitale.

L'échoppe est le burin plat du graveur, et aussi la petite boutique. L'idée vient d'une enseigne d'outils d'orfèvre, vue à Vienne : devant chaque capitale, une pièce détachée. La police est rangée comme l'établi d'un orfèvre.

## La recette

- **Que des droites** : pas une seule courbe. Un seul trait de 114 unités, des bouts coupés en biais, des panses en coin.
- **52 outils**, deux par capitale. Chacun est une pièce détachée qui suit le bord de sa lettre, à 19 unités partout.
- **Ils alternent** : quand une capitale revient dans les six lettres qui suivent, elle prend l'autre outil. É, È, Ê comptent comme E, Ç comme C. C'est automatique (`calt`).
- **Une encre ou deux** : la version Couleur imprime l'outil à part. La lettre prend la couleur du texte, l'outil se change dans la palette.
- **Le crénage sur mesure** : le blanc entre deux lettres est mesuré bande par bande, outils compris. Deux encres ne se touchent jamais, et aucun outil ne mange l'espace entre deux mots.

## Les outils

| Lettre | Premier | Second |
|---|---|---|
| A | compas | foret |
| B | poinçon | triboulet |
| C | archet | tournevis |
| D | lime | brucelles |
| E | râteau | peigne |
| F | éclair | fil à plomb |
| G | vis | ressort |
| H | échelle | crémaillère |
| I | scie | aiguille |
| J | chaîne | balancier |
| K | tenaille | flèche |
| L | burin | crochet |
| M | ancre | fraise |
| N | niveau | ciseau |
| O | lune | loupe |
| P | bigorne | chalumeau |
| Q | soleil | cadran |
| R | clé | roue à rochet |
| S | rivet | spiral |
| T | équerre | trébuchet |
| U | bougie | sablier |
| V | échoppe | pinceau |
| W | brunissoir | serre-joint |
| X | lame de ressort | diamants |
| Y | calibre | cisaille |
| Z | mètre pliant | escalier |

Æ prend ceux du A, Œ et Ø ceux du O, Ł ceux du L, Ħ ceux du H, Þ ceux du B, Ð ceux du D, ẞ ceux du G.
Quand l'accent prend la place du compas (Â, Ã, Ä, Ā, Ă), la lettre garde toujours le foret.

## Les fonctions OpenType

| Fonction | Ce qu'elle fait |
|---|---|
| `calt` | Les outils alternent (active par défaut) |
| `ss01` | Capitales nues, sans outil |
| `ss02` | Les deux outils échangés |
| `ss03`, `hist` | Le s long à l'intérieur des mots |
| `ss04` | Le z courant, à la place du z gothique |
| `tnum` | Chiffres de tableau, tous de la même largeur |

## Les fichiers

| Fichier | Ce que c'est |
|---|---|
| `fonts/ttf/Echoppe-Regular.ttf` | Une encre |
| `fonts/ttf/EchoppeCouleur-Regular.ttf` | Deux encres (COLR/CPAL), palettes pour fond clair et fond sombre |
| `fonts/woff2/` | Les mêmes, pour le web |
| `source/` | Le moteur : `lettres.py`, `outils.py` (les 52 outils), `signes.py`, `jeu.py` (accents), `espace.py` (espacement et crénage), `regles.py` (OpenType), `fabrique.py` |

## Refabriquer

```
pip install fonttools shapely numpy brotli uharfbuzz pytest
python3 source/build_all.py
python3 -m pytest source/tests
```

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite : info@lafleurstudio.ch. Voir `LICENCE.txt`.
