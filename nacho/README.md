# Nacho

Police d'enseigne de LaFleurStudio, **dessinée à neuf**, d'après une enseigne lumineuse de six lettres.

## La recette

- **Rien que des droites** : les lettres ont l'air découpées au cutter dans du papier noir. Pas une courbe dans toute la police.
- **Six lettres relevées** : M, A, N, C, H et O sont mesurées sur la photo de l'enseigne, sommet par sommet (8 à 16 sommets par lettre). Les autres lettres, les chiffres et les signes sont dessinés sur les mêmes règles.
- **Les règles** : des fûts très noirs (200 à 290 unités pour 700 de haut) qui s'évasent vers le pied ; des hauts et des bas qui penchent de quelques degrés ; des vides en coin (triangles, fentes) ; un bec en haut à droite du N et du H.
- **Le crénage sur mesure** : entre deux lettres de l'enseigne, le blanc moyen (mesuré par tranches de 20 unités, chaque tranche plafonnée à 90) vaut toujours 81 à 85, et les encres ne s'approchent jamais à moins de 36. Chaque paire de la police est réglée pour retrouver ce blanc moyen de 83, sans descendre sous 36 ; deux fûts droits ne s'écartent pas de plus de 62. Les chiffres gardent leur chasse fixe.
- **Le O** : c'est le C refermé, avec une étoile à huit branches au milieu. L'étoile sert aussi d'astérisque.
- **Deux découpes par lettre** : chaque minuscule est la capitale découpée une deuxième fois, tournée de 2 à 4,5° et chaque sommet déplacé de quelques unités.
- **La règle de la danse** : sur l'enseigne, une lettre sur deux est haute et l'autre courte (M 705, A 682, N 708, C 688, H 714, O 695). La police fait pareil : dans un mot, la première lettre est haute (714), la deuxième courte (682), la troisième haute, et ainsi de suite. Un espace, un chiffre ou un signe remet le compte à zéro. Chaque lettre existe donc en deux tailles ; M, N, H en hautes et A, C, O en courtes sont celles de l'enseigne. C'est la fonction OpenType `calt`, active par défaut ; on la coupe avec `font-feature-settings: "calt" 0`.
- **Deux diablotins** : dessinés à neuf, sur les accolades `{` et `}`.
- **Cinq curseurs** :
  - Italique (`slnt`, de 0 à −12, soit 12° de pente) ;
  - Hauteur (`HAUT`, de −100 à 40 : la lettre fait de 55 % à 118 % de sa hauteur, sans changer de largeur) ;
  - Tremble (`TREM`, 0 à 100) : chaque sommet part dans une direction au hasard, jusqu'à 34 unités ;
  - Danse (`DANS`, 0 à 100) : chaque lettre penche jusqu'à 11° d'un côté ou de l'autre et saute ou descend jusqu'à 60 unités ;
  - Griffes (`GRIF`, 0 à 100) : un sommet sur deux s'écarte du centre de la lettre, l'autre s'en rapproche.

## Les fichiers

| Fichier | Ce que c'est |
|---|---|
| `fonts/variable/Nacho[DANS,GRIF,HAUT,TREM,slnt].ttf` | La variable, cinq curseurs |
| `fonts/ttf/Nacho-Regular.ttf`, `Nacho-Italic.ttf` | Les deux fixes |
| `fonts/woff2/` | Les mêmes, pour le web |
| `source/` | Le moteur : `lettres.py` (les polygones), `signes.py`, `glyphes.py`, `fabrique.py` |

## Refabriquer

```
pip install fonttools skia-pathops brotli
python3 source/build_all.py
python3 -m pytest source/tests
```

Les curseurs déplacent les sommets du même tracé : tous les états ont les mêmes points. Les trois sauvages sont calculés sur la lettre droite, à hauteur normale, et s'ajoutent tels quels aux autres curseurs. Le hasard est fixé par le nom du glyphe : le résultat est toujours le même.

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite : info@lafleurstudio.ch. Voir `LICENCE.txt`.
