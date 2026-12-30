# Nachtlicht

Une ampoule dans chaque lettre, et de vraies ombres. Création de LaFleurStudio : 4 éclairages à la place des graisses, en une couleur ou en couleur.

Nachtlicht, c'est l'allemand pour veilleuse. *Nacht*, la nuit. *Licht*, la lumière.

## D'où elle vient

D'une **lampe de café en laiton**, où les ampoules sont cachées entre des plaques de métal : on voit surtout la lumière qui s'échappe et les ombres. Et d'une **porte vitrée**, tout en rectangles.
On a gardé le principe : une boîte, une ampoule, et la lettre au milieu, comme un mur.

## Les deux familles

| Famille | Ce que c'est |
|---|---|
| `Nachtlicht` | Une seule couleur, celle du texte. La lettre et la lumière sont des trous dans la boîte. Pour une encre foncée sur un fond clair |
| `Nachtlicht Couleur` | La fonte en couleur (COLR/CPAL) : la lumière en cinq tons, la nuit, le cadre, la lettre, le cœur de l'ampoule. 5 palettes : Verre, Laiton, Givre, Cerise, Craie (pour les fonds sombres) |

Mêmes largeurs : on passe de l'une à l'autre sans que le texte bouge.

## Les quatre éclairages

| Style | Ce que c'est |
|---|---|
| Lustre | Chaque lettre a son ampoule. Trois places par lettre : une lettre qui revient change de lumière toute seule |
| Plafonnier | La lumière vient d'en haut |
| Veilleuse | La lumière vient d'en bas |
| Éteinte | La lettre seule. À prendre en dessous de 30 pixels |

Dans les menus, Lustre s'appelle juste `Nachtlicht` ; les autres : `Nachtlicht Plafonnier`, `Nachtlicht Veilleuse`, `Nachtlicht Eteinte`.

## La recette

- **Que des angles droits** : la lettre, ses accents, la boîte. Toutes les diagonales viennent de l'ampoule.
- **Des ombres calculées** : chaque bord de la lettre projette son ombre, exactement. Ce qui reste éclairé est découpé en rayons.
- **Un mur de lampes** : à un interligne de 1, l'air entre deux lignes est le même qu'entre deux lettres.
- **Que des capitales** : les minuscules donnent les mêmes, en commençant par une autre lumière.
- **Deux boîtes sans lettre** : `■` éteinte, `□` allumée.

## OpenType

| Code | Effet |
|---|---|
| `calt` | Une lettre qui revient change de lumière (Lustre). Actif tout seul |
| `kern` | Les espaces fines de la typographie française, avant ; : ! ? » et après « |
| `locl` | Le i turc garde son point |

## Les fichiers

| Fichier | Ce que c'est |
|---|---|
| `Nachtlicht.zip` | Les 4 éclairages des deux familles, en TTF + licence |
| `fonts/ttf/` | Pour installer sur un ordinateur |
| `fonts/woff2/` | Pour le web |
| `source/` | Le moteur : `formes.py` (les lettres en rectangles), `lumiere.py` (ombres, rayons, halo), `places.py` (cherche où poser l'ampoule, écrit `places.json`), `jeu.py` (le jeu de caractères), `fabrique.py` (contours, couleurs, OpenType) |

## Refabriquer

```
pip install fonttools shapely numpy brotli uharfbuzz pytest
python3 source/build_all.py          # les huit fichiers
python3 -m pytest source/tests       # les contrôles
python3 source/places.py             # seulement si on change une lettre
```

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite : info@lafleurstudio.ch. Voir [`LICENCE.txt`](LICENCE.txt).
