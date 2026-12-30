# Alti Dante

**Des lettres trempées dans l'encre.** Le bas plonge dans le noir, la ligne d'encre ondule. Des points noirs montent dans le rouge, des points rouges percent le noir.

**L'Alti Dante**, la « vieille tante » : une figure du carnaval de Bâle, en dame d'autrefois. Les mots d'exemple sortent de la Fasnacht.

[Page de la police](https://jonlekern.github.io/Fonts/alti-dante/)

## La recette

**Le noir dessine, le rouge remplit, le papier fait la lumière.** Chaque lettre est décrite trait par trait, puis passée à l'encre : une plaque par couleur, posées un peu de travers, comme en sérigraphie.

- **Un bâton massif.** Large, avec des ronds un peu carrés : beaucoup de surface pour l'encre. Les minuscules sont des **petites capitales**.
- **Trempée dans le noir.** **L'aplat** rouge, c'est toute la lettre. **Le trait** noir n'en couvre que le bas, comme si on l'avait trempée. La ligne d'encre ondule.
- **Les points.** Des points noirs montent dans le rouge, de plus en plus rares. Des points rouges percent le noir. C'est une trame faite à la main.
- **Deux tirages par lettre.** Le bord de l'encre bave, les points changent de place. Chaque lettre et chaque chiffre existent en **deux tirages**. Quand une lettre revient dans un mot, elle prend l'autre.
- **Un crénage sur mesure.** Le blanc entre deux lettres est mesuré sur l'encre, bande par bande, puis comparé au blanc entre deux fûts droits. Ce qui paraît trop loin est rapproché, sans que deux encres se touchent. **68 602 paires** réglées.
- **Les accents.** **319 caractères** : les langues d'Europe en alphabet latin. Les accents restent rouges : ils sont trop haut pour toucher l'encre noire.

## Les fichiers

| Fichier | Quoi |
| --- | --- |
| `fonts/ttf/AltiDante-Regular.ttf` | La fonte en couleur (COLR/CPAL) : toutes les plaques dans un seul fichier |
| `fonts/ttf/AltiDanteAplat-Regular.ttf` | La plaque Aplat seule (le rouge) : celle du dessous |
| `fonts/ttf/AltiDanteTrait-Regular.ttf` | La plaque Trait seule (le noir) : celle du dessus |
| `fonts/woff2/` | Les mêmes, pour le web |
| `source/` | Le moteur : les lettres (`baton.py`, `lettres.py`, `pingu.py`, `globi.py`, `vreneli.py`), les plaques (`plaques.py`), le bord de l'encre (`bord.py`), l'espacement et le crénage (`espace.py`), la fabrique (`fabrique.py`), `build_all.py`, `tests/` |

319 caractères, 546 glyphes : chaque lettre et chaque chiffre a deux tirages. Toutes les fontes de la famille ont les mêmes chasses, le même crénage et les mêmes fonctions : les plaques tombent pile l'une sur l'autre.

## Choisir ses encres

1. **En couleur** : `AltiDante-Regular`. Le trait prend la couleur du texte. L'aplat (rouge) est dans la palette de la fonte.
2. **En plaques** : 2 fontes à empiler, du dessous au dessus : `Alti Dante Aplat`, `Alti Dante Trait`. Même texte, même taille, même position, une couleur par plaque. Pour les logiciels qui ne lisent pas les fontes en couleur, ou pour choisir chaque encre.
3. **Sur un site** :

```css
@font-face { font-family: "Alti Dante"; src: url(AltiDante-Regular.woff2) format("woff2"); }
/* le trait suit color ; dans la palette : 0 = l'aplat */
@font-palette-values --mes-encres { font-family: "Alti Dante"; override-colors: 0 #b78fd6; }
h1 { font-family: "Alti Dante"; color: #3b1f4a; font-palette: --mes-encres; }
```

## Les fonctions

- `calt` : les deux tirages. Une lettre prend son second tirage quand sa dernière apparition, dans les six signes d'avant, était au premier.
- `kern` : le crénage, 68 602 paires de caractères réglées.

Dans un navigateur, un interlettrage (`letter-spacing`) coupe ces fonctions : laisse-le à zéro.

## Fabriquer

```
python3 source/build_all.py
python3 -m pytest source/tests
```

Il faut Python 3 et les modules fontTools, shapely, numpy et brotli (plus uharfbuzz et pytest pour les contrôles). La première fabrication est longue ; les suivantes prennent une minute.

## Les contrôles

- fontbakery `check-universal`, fichier par fichier. La fonte en couleur : 0 erreur, 1 avertissement (le nombre de contours n'est pas celui d'une police ordinaire : c'est le dessin).
- Les plaques : les signes hauts (guillemets, apostrophes, °, ª, º, ™, accents seuls) ne touchent pas l'encre noire. Une plaque seule a donc des signes vides, et fontbakery les compte en erreur (2 pour Alti Dante Trait, 0 pour Alti Dante Aplat). Aucun signe n'est vide sur toutes les plaques.
- Détecteur du dépôt (`outils/negative_creep.py`), sur les deux plaques : 0 fente, 0 écharde.

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite : info@lafleurstudio.ch. Voir `LICENCE.txt`.
