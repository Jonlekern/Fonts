# Masswerk

Des lettres en pierre gothique. Création de LaFleurStudio : 6 graisses, avec ou sans vitraux.

Masswerk, c'est le mot allemand pour le remplage, la dentelle de pierre dans les fenêtres gothiques. *Mass*, la mesure. *Werk*, l'ouvrage. En Suisse, on l'écrit avec deux s.

## D'où elle vient

L'idée est venue pendant une **balade nocturne autour de la cathédrale Saint-Guy, à Prague**.
La police en reprend les formes (chantier de 1344 à 1929) : ogives, trèfles, roses, pinacles à crochets, fleurons, piliers à moulure.
On a pris ces pièces une par une, et on en a fait un alphabet. Tout est dessiné à neuf, à la règle et au compas : que des droites et des arcs de cercle.

## Les deux familles

| Famille | Ce que c'est |
|---|---|
| `Masswerk` | La pierre seule, en une couleur. Elle marche partout : texte, gravure, tampon, vinyle |
| `Masswerk Vitrail` | La fonte en couleur (COLR/CPAL). La pierre prend la couleur du texte, le verre est dans la palette (une pour fond clair, une pour fond sombre) |

Mêmes largeurs, même crénage : on passe de l'une à l'autre sans que le texte bouge.

## Les six graisses, six saints

| Style | Graisse | Poids | Qui c'est |
|---|---|---|---|
| Veit | Ultra-fine | 200 | Saint Guy, martyr, mort vers l'an 300. La cathédrale porte son nom |
| Sigismund | Fine | 300 | Roi des Burgondes, mort en 524. Il fonde l'abbaye de Saint-Maurice, en Valais, en 515. Ses reliques arrivent à Prague au XIVe siècle |
| Ludmila | Légère | 350 | La grand-mère de Venceslas, morte en 921 |
| Wenzel | Normale | 400 | Saint Venceslas, duc de Bohême, patron du pays, mort en 935 (ou en 929) |
| Adalbert | Demi-grasse | 600 | Évêque de Prague, mort en 997 |
| Prokop | Grasse | 700 | Procope, fondateur du monastère de Sázava, mort en 1053 |

Dans les menus, chaque graisse a son nom : `Masswerk Veit`, `Masswerk Prokop`… La normale s'appelle juste `Masswerk`.

## La recette

- **Les couches** : la grosse pierre, puis la moulure creusée au milieu, puis la dentelle, puis le verre.
- **Chaque graisse est redessinée** : quand la pierre grossit, les lettres s'ouvrent, les rosaces se resserrent et les fleurs s'écartent.
- **L'espacement et le crénage sur mesure** : le blanc entre deux lettres est mesuré, graisse par graisse. Deux lettres ne se touchent jamais.

## OpenType

| Code | Effet |
|---|---|
| `ss01` | Sans fleurons : A, H, I et Y perdent leur bouquet, pour serrer les lignes |
| `tnum` | La même largeur pour tous les chiffres |

## Les fichiers

| Fichier | Ce que c'est |
|---|---|
| `Masswerk.zip` | Les 6 graisses des deux familles, en TTF + licence |
| `fonts/ttf/` | Pour installer sur un ordinateur |
| `fonts/woff2/` | Pour le web |
| `source/` | Le moteur : `formes.py` (droites, arcs, découpes), `atelier.py` (les pièces : ogive, trèfle, rosace, crochet, fleuron, socle), `graisses.py` (les six épaisseurs), `lettres.py`, `minuscules.py`, `chiffres.py`, `signes.py`, `jeu.py`, `espace.py` (espacement et crénage), `regles.py` (OpenType), `fabrique.py` |

## Refabriquer

```
pip install fonttools skia-pathops shapely numpy brotli uharfbuzz pytest
python3 source/build_all.py                          # les six graisses (ou : build_all.py Veit Prokop)
MASSWERK=Veit python3 -m pytest source/tests         # les contrôles, une graisse à la fois
```

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite : info@lafleurstudio.ch. Voir [`LICENCE.txt`](LICENCE.txt).
