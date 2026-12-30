# Mutz

**Une sérigraphie à deux encres, dans une fonte.** Rouge dedans, cerné de noir, un reflet de papier par lettre. Les deux plaques ne tombent pas pile l'une sur l'autre : c'est fait exprès.

**« Mutz »**, c'est l'ours, en bernois. Les mots d'exemple viennent de sa fosse, à Berne.

[Page de la police](https://jonlekern.github.io/Fonts/mutz/)

## La recette

**Le noir dessine, le rouge remplit, le papier fait la lumière.** Chaque lettre est décrite trait par trait, puis passée à l'encre : une plaque par couleur, posées un peu de travers, comme en sérigraphie.

- **Un bâton rond et gras.** Des capitales de réclame : bouts un peu évasés, O presque rond, S à l'échine en diagonale. Les minuscules sont des **petites capitales**.
- **Deux plaques.** **L'aplat** rouge remplit la lettre. **Le trait** noir la cerne, plus gras en bas et à droite : c'est l'ombre. L'aplat est posé un peu trop haut, un peu trop à gauche : il déborde d'un côté, il laisse du papier de l'autre.
- **Le reflet.** Dans le rouge, le papier reste nu par endroits : un trait et un point, du côté de la lumière. Pas d'encre blanche : c'est un trou dans la plaque.
- **Deux tirages par lettre.** Le bord de l'encre bave, jamais deux fois pareil. Chaque lettre et chaque chiffre existent en **deux tirages**. Quand une lettre revient dans un mot, elle prend l'autre.
- **Un crénage sur mesure.** Le blanc entre deux lettres est mesuré sur l'encre, bande par bande, puis comparé au blanc entre deux fûts droits. Ce qui paraît trop loin est rapproché, sans que deux encres se touchent. **47 297 paires** réglées.
- **Les accents.** **319 caractères** : les langues d'Europe en alphabet latin. Chaque accent est dessiné dans le même bâton, puis posé sur sa lettre.

## Les fichiers

| Fichier | Quoi |
| --- | --- |
| `fonts/ttf/Mutz-Regular.ttf` | La fonte en couleur (COLR/CPAL) : toutes les plaques dans un seul fichier |
| `fonts/ttf/MutzAplat-Regular.ttf` | La plaque Aplat seule (le rouge) : celle du dessous |
| `fonts/ttf/MutzTrait-Regular.ttf` | La plaque Trait seule (le noir) : celle du dessus |
| `fonts/woff2/` | Les mêmes, pour le web |
| `source/` | Le moteur : les lettres (`baton.py`, `lettres.py`, `pingu.py`, `globi.py`, `vreneli.py`), les plaques (`plaques.py`), le bord de l'encre (`bord.py`), l'espacement et le crénage (`espace.py`), la fabrique (`fabrique.py`), `build_all.py`, `tests/` |

319 caractères, 546 glyphes : chaque lettre et chaque chiffre a deux tirages. Toutes les fontes de la famille ont les mêmes chasses, le même crénage et les mêmes fonctions : les plaques tombent pile l'une sur l'autre.

## Choisir ses encres

1. **En couleur** : `Mutz-Regular`. Le trait prend la couleur du texte. L'aplat (rouge) est dans la palette de la fonte.
2. **En plaques** : 2 fontes à empiler, du dessous au dessus : `Mutz Aplat`, `Mutz Trait`. Même texte, même taille, même position, une couleur par plaque. Pour les logiciels qui ne lisent pas les fontes en couleur, ou pour choisir chaque encre.
3. **Sur un site** :

```css
@font-face { font-family: "Mutz"; src: url(Mutz-Regular.woff2) format("woff2"); }
/* le trait suit color ; dans la palette : 0 = l'aplat */
@font-palette-values --mes-encres { font-family: "Mutz"; override-colors: 0 #f7c600; }
h1 { font-family: "Mutz"; color: #161513; font-palette: --mes-encres; }
```

## Les fonctions

- `calt` : les deux tirages. Une lettre prend son second tirage quand sa dernière apparition, dans les six signes d'avant, était au premier.
- `kern` : le crénage, 47 297 paires de caractères réglées.

Dans un navigateur, un interlettrage (`letter-spacing`) coupe ces fonctions : laisse-le à zéro.

## Fabriquer

```
python3 source/build_all.py
python3 -m pytest source/tests
```

Il faut Python 3 et les modules fontTools, shapely, numpy et brotli (plus uharfbuzz et pytest pour les contrôles). La première fabrication est longue ; les suivantes prennent une minute.

## Les contrôles

- fontbakery `check-universal`, fichier par fichier. La fonte en couleur : 0 erreur, 1 avertissement (le nombre de contours n'est pas celui d'une police ordinaire : c'est le dessin).
- Les plaques : 0 erreur, 1 avertissement chacune, le même.
- Détecteur du dépôt (`outils/negative_creep.py`), sur les deux plaques : 0 fente, 0 écharde.

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite : info@lafleurstudio.ch. Voir `LICENCE.txt`.
