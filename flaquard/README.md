# Flaquard

Overshoot devenue liquide. Chaque lettre d'**Overshoot Storm** fond et se tord, comme du chrome qui coule. Rien n'est redessiné à la main : trois règles, appliquées à chaque lettre.

[Page de la police](https://jonlekern.github.io/Fonts/flaquard/)

## La recette

- **Une courbe souple** : le contour de chaque lettre est remplacé par des points posés à intervalle régulier (un tous les 24 unités, plus serré sur les petits contours). La courbe passe entre les points : plus d'angle vif, plus de droite.
- **La Fonte** : on lisse les points le long du contour, les coins fondent. Les petits contours (trous des lettres, points, accents) fondent moins.
- **Le Remous** : chaque point est déplacé par quatre grandes ondes de travers (700 à 1400 unités), tirées au hasard pour la lettre. Si un tirage fait se recouper la lettre avec le Remous à fond, on en tire un autre.
- **Deux tirages par lettre** : chaque lettre et chaque chiffre existent deux fois. Dans un mot, les deux alternent (fonction `calt`). Une lettre et ses accents gardent le même tirage.
- **Espacement et crénage** : ceux d'Overshoot Storm, repris tels quels.

## Les curseurs

| Curseur | Code | De | À | Départ |
| --- | --- | --- | --- | --- |
| Remous | `REMO` | 35 | 100 | 35 |
| Fonte | `FOND` | 0 (coins durs) | 100 (tout mou) | 100 |
| Italique | `slnt` | 0 | −12 (12°) | 0 |

Le Remous commence à 35 : il n'y a pas de version sage, la sage c'est Overshoot.

## Les fichiers

| Fichier | Quoi |
| --- | --- |
| `fonts/variable/Flaquard[FOND,REMO,slnt].ttf` | La variable, trois curseurs |
| `fonts/ttf/Flaquard-Regular.ttf`, `Flaquard-Italic.ttf` | Les fixes (Remous 35, Fonte 100) |
| `fonts/woff2/` | Les mêmes, pour le web |
| `source/` | Le moteur : `remous.py` (les règles), `fabrique.py` (la police), `build_all.py`, `tests/` |

552 glyphes : les 321 d'Overshoot, plus le deuxième tirage des lettres et des chiffres.

## Fabriquer

```
python3 source/build_all.py
python3 -m pytest source/tests
```

Il faut `overshoot/fonts/otf/Overshoot-Storm.otf` à côté (dans ce dépôt), et les modules fontTools, numpy et shapely.

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite : info@lafleurstudio.ch. Voir `LICENCE.txt`.
