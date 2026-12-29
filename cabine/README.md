# Cabine

Police d'enseigne de LaFleurStudio, **dessinée à neuf**, d'après l'enseigne lumineuse d'une cabine de photomaton trouvée à Budapest.

## La recette

- **Deux pièces et une bande** : sur l'enseigne, aucune lettre n'a de vide à l'intérieur. Chacune est faite de deux pièces pleines (bloc, disque, demi-disque, triangle) séparées par une bande. Les cinq lettres de l'enseigne (P, H, O, T, S) sont mesurées sur la photo ; les autres suivent la même règle.
- **Les mesures** : fût de 245 unités pour 700 de haut ; bande de 28 à 58 unités selon la lettre sur l'enseigne, 44 pour le reste de l'alphabet ; le O est un vrai cercle fendu au milieu ; le S est un 8 tranché en biais.
- **Le F** : la barre du milieu s'élargit un peu vers la droite, comme sur Slibard.
- **Tout en capitales** : les minuscules donnent les mêmes lettres que les capitales.
- **Cinq curseurs** :
  - Italique (`slnt`, de 0 à −14, soit 14° de pente) ;
  - Hauteur (`HAUT`, de −100 à 40 : la lettre fait de 55 % à 118 % de sa hauteur, sans changer de largeur) ;
  - Bande (`BAND`, 0 à 100) : une bande noire traverse le mot à mi-hauteur ;
  - Rotation (`TOUR`, 0 à 100) : un seul morceau de chaque lettre tourne, jusqu'à 24° ;
  - Angles (`ANGL`, 0 à 100) : chaque morceau prend un angle au hasard, de 6 à 17°, d'un côté ou de l'autre.

## Les fichiers

| Fichier | Ce que c'est |
| --- | --- |
| `fonts/variable/Cabine[ANGL,BAND,HAUT,TOUR,slnt].ttf` | La variable, cinq curseurs |
| `fonts/ttf/Cabine-Regular.ttf` | Droite, hauteur normale |
| `fonts/ttf/Cabine-Italic.ttf` | Penchée de 14°, hauteur normale |
| `fonts/woff2/` | Les mêmes pour le web |

## Les caractères

203 glyphes : capitales A–Z, Æ Œ Ø Ð Þ Ł Đ Ħ ẞ, chiffres de chasse fixe, ponctuation, signes, monnaies, capitales accentuées (Europe de l'Ouest, du Nord et une bonne partie de l'Europe centrale ; pas Ď, Ľ, Ť). Crénage par familles, réglé sur le blanc réel entre deux lettres.

## La fabriquer

```
pip install fonttools skia-pathops brotli pillow
python3 source/build_all.py            # la variable + Regular + Italic
python3 -m pytest source/tests -q      # les contrôles
python3 source/planche.py essai.png "PHOTOS|NYUGATI"
```

Le moteur est dans `source/` : `formes.py` (blocs, disques, cheveux), `lettres.py`, `signes.py`, `glyphes.py` (assemblage, crénage), `fabrique.py`. Les curseurs déplacent les points du même tracé : tous les états ont les mêmes points. Conséquences : à Hauteur −100, les bandes horizontales sont plus fines que les verticales ; les glitchs sont calculés sur la lettre droite, à hauteur normale, et s'ajoutent tels quels aux autres curseurs.

## Licence

Usage personnel gratuit, usage commercial sur autorisation : [LICENCE.txt](LICENCE.txt). Contact : info@lafleurstudio.ch.
