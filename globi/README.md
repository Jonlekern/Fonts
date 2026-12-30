# Globi

**Une pastille par lettre.** Rouge, avec son croissant d'ombre noir et son reflet de papier. Les pastilles dansent un peu : aucune n'est posée droite.

**Globi** : le perroquet des livres d'enfants suisses, né en 1932. Les mots d'exemple lui vont comme un béret.

[Page de la police](https://jonlekern.github.io/Fonts/globi/)

## La recette

**Le noir dessine, le rouge remplit, le papier fait la lumière.** Chaque lettre est décrite trait par trait, puis passée à l'encre : une plaque par couleur, posées un peu de travers, comme en sérigraphie.

- **Une pastille par signe.** Chaque signe vit dans une pastille : une grande pour les capitales, les chiffres et les signes, une petite pour les minuscules. La lettre, au trait rond, est posée dedans.
- **Le croissant et le reflet.** **L'aplat** rouge, c'est la pastille. **Le trait** noir, c'est la lettre, et le croissant d'ombre en bas à droite. Le reflet, c'est du papier : un arc et un point troués dans la pastille.
- **Les pastilles dansent.** Chaque pastille monte, descend et tourne un peu. Le reflet change de place, le croissant aussi. Avec les **deux tirages**, une lettre qui revient dans un mot n'est jamais la même.
- **La coquille.** Une option (**ss01**) change le O en coquille : une spirale à la place du rond.
- **Une chasse par taille.** Toutes les grandes pastilles ont la même chasse, toutes les petites aussi : les chiffres tombent en colonnes. Seul le blanc entre une grande et une petite est réglé.
- **Les accents.** **319 caractères** : les langues d'Europe en alphabet latin. L'accent se loge dans la pastille, au-dessus d'une lettre un peu raccourcie.

## Les fichiers

| Fichier | Quoi |
| --- | --- |
| `fonts/ttf/Globi-Regular.ttf` | La fonte en couleur (COLR/CPAL) : toutes les plaques dans un seul fichier |
| `fonts/ttf/GlobiAplat-Regular.ttf` | La plaque Aplat seule (le rouge) : celle du dessous |
| `fonts/ttf/GlobiTrait-Regular.ttf` | La plaque Trait seule (le noir) : celle du dessus |
| `fonts/woff2/` | Les mêmes, pour le web |
| `source/` | Le moteur : les lettres (`baton.py`, `lettres.py`, `pingu.py`, `globi.py`, `vreneli.py`), les plaques (`plaques.py`), le bord de l'encre (`bord.py`), l'espacement et le crénage (`espace.py`), la fabrique (`fabrique.py`), `build_all.py`, `tests/` |

319 caractères, 548 glyphes : chaque lettre et chaque chiffre a deux tirages. Toutes les fontes de la famille ont les mêmes chasses, le même crénage et les mêmes fonctions : les plaques tombent pile l'une sur l'autre.

## Choisir ses encres

1. **En couleur** : `Globi-Regular`. Le trait prend la couleur du texte. L'aplat (rouge) est dans la palette de la fonte.
2. **En plaques** : 2 fontes à empiler, du dessous au dessus : `Globi Aplat`, `Globi Trait`. Même texte, même taille, même position, une couleur par plaque. Pour les logiciels qui ne lisent pas les fontes en couleur, ou pour choisir chaque encre.
3. **Sur un site** :

```css
@font-face { font-family: "Globi"; src: url(Globi-Regular.woff2) format("woff2"); }
/* le trait suit color ; dans la palette : 0 = l'aplat */
@font-palette-values --mes-encres { font-family: "Globi"; override-colors: 0 #2f77d1; }
h1 { font-family: "Globi"; color: #161513; font-palette: --mes-encres; }
```

## Les fonctions

- `calt` : les deux tirages. Une lettre prend son second tirage quand sa dernière apparition, dans les six signes d'avant, était au premier.
- `ss01` « Coquille » : le O devient une coquille en spirale.
- `kern` : le crénage, 20 056 paires de caractères réglées.

Dans un navigateur, un interlettrage (`letter-spacing`) coupe ces fonctions : laisse-le à zéro.

## Fabriquer

```
python3 source/build_all.py
python3 -m pytest source/tests
```

Il faut Python 3 et les modules fontTools, shapely, numpy et brotli (plus uharfbuzz et pytest pour les contrôles). La première fabrication est longue ; les suivantes prennent une minute.

## Les contrôles

- fontbakery `check-universal`, fichier par fichier. La fonte en couleur : 0 erreur, 1 avertissement (le nombre de contours n'est pas celui d'une police ordinaire : c'est le dessin).
- Les plaques : les accents tapés seuls n'ont pas de pastille. Une plaque seule a donc des signes vides, et fontbakery les compte en erreur (1 pour Globi Aplat, 0 pour Globi Trait). Aucun signe n'est vide sur toutes les plaques.
- Détecteur du dépôt (`outils/negative_creep.py`), sur les deux plaques : 0 fente, 0 écharde.

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite : info@lafleurstudio.ch. Voir `LICENCE.txt`.
