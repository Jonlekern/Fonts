# Cabine

Police d'enseigne de LaFleurStudio, **dessinée à neuf**, d'après l'enseigne lumineuse d'une cabine de photomaton trouvée à Budapest.

## La recette

- **Le vide en cheveu** : chaque lettre est une silhouette pleine (un bloc, un disque, un demi-disque). Le blanc intérieur est réduit à un trait fin de 18 unités. Le O est un disque fendu, le H un bloc avec deux entailles.
- **Le S** : un 8 tranché en biais, comme sur l'enseigne. Deux disques l'un sur l'autre, coupés par la même diagonale.
- **Le T** : deux pièces, comme sur l'enseigne. Une barre aux coins du bas arrondis, et le fût dessous, détaché d'un cheveu.
- **Le F** : la barre du milieu s'élargit un peu vers la droite, comme sur Slibard.
- **Tout en capitales** : les minuscules donnent les mêmes lettres que les capitales.
- **Deux curseurs** : Italique (`slnt`, de 0 à −14, soit 14° de pente) et Hauteur (`HAUT`, de −100 à 40 : la lettre fait de 55 % à 118 % de sa hauteur, sans changer de largeur).

## Les fichiers

| Fichier | Ce que c'est |
| --- | --- |
| `fonts/variable/Cabine[HAUT,slnt].ttf` | La variable, deux curseurs |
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
python3 source/planche.py essai.png "PHOTOS|VEVEY"
```

Le moteur est dans `source/` : `formes.py` (blocs, disques, cheveux), `lettres.py`, `signes.py`, `glyphes.py` (assemblage, crénage), `fabrique.py`. Les curseurs étirent et penchent le même tracé : tous les états ont les mêmes points. Conséquence : à Hauteur −100, les cheveux horizontaux sont plus fins que les verticaux.

## Licence

Usage personnel gratuit, usage commercial sur autorisation : [LICENCE.txt](LICENCE.txt). Contact : info@lafleurstudio.ch.
