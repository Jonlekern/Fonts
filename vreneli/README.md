# Vreneli

**Des capitales au pinceau plat, avec leur ombre.** Rouges, penchées, tracées d'un seul jet. L'ombre noire est portée en bas à droite, décollée de la lettre.

**Le Vreneli** : la pièce d'or suisse de 20 francs, frappée de 1897 à 1949. Et la fille de la chanson, celle du Guggisberg.

[Page de la police](https://jonlekern.github.io/Fonts/vreneli/)

## La recette

**Le noir dessine, le rouge remplit, le papier fait la lumière.** Chaque lettre est décrite trait par trait, puis passée à l'encre : une plaque par couleur, posées un peu de travers, comme en sérigraphie.

- **Au pinceau plat.** Des capitales tracées d'un seul jet, le pinceau tenu en biais : pleins en descendant, déliés à plat, bouts taillés par le pinceau. Puis toute la lettre penche.
- **L'ombre portée.** **L'aplat** rouge, c'est la lettre. **Le trait** noir, c'est son ombre : en bas à droite, décollée, avec un filet de papier entre les deux. L'ombre passe dessous : le rouge de la lettre suivante la recouvre.
- **Les lettres dansent.** Chaque lettre monte ou descend un peu, et tourne un peu. Avec les **deux tirages**, une lettre qui revient dans un mot ne danse pas pareil.
- **Les petites capitales.** Elles reprennent les mêmes tracés, avec un pinceau presque aussi large : elles sont plus noires que les grandes. Quelques lettres sont retracées pour elles.
- **Un crénage sur mesure.** Une lettre penchée laisse un grand blanc sous son épaule. Le crénage le mesure sur l'encre, et glisse la lettre suivante dessous, sans que deux rouges se touchent. **32 060 paires** réglées.
- **Chiffres et accents.** **319 caractères** : les langues d'Europe en alphabet latin. Chiffres, ponctuation, accents : tout est tracé au même pinceau.

## Les fichiers

| Fichier | Quoi |
| --- | --- |
| `fonts/ttf/Vreneli-Regular.ttf` | La fonte en couleur (COLR/CPAL) : toutes les plaques dans un seul fichier |
| `fonts/ttf/VreneliTrait-Regular.ttf` | La plaque Trait seule (le noir) : celle du dessous |
| `fonts/ttf/VreneliAplat-Regular.ttf` | La plaque Aplat seule (le rouge) : celle du dessus |
| `fonts/woff2/` | Les mêmes, pour le web |
| `source/` | Le moteur : les lettres (`baton.py`, `lettres.py`, `pingu.py`, `globi.py`, `vreneli.py`), les plaques (`plaques.py`), le bord de l'encre (`bord.py`), l'espacement et le crénage (`espace.py`), la fabrique (`fabrique.py`), `build_all.py`, `tests/` |

319 caractères, 546 glyphes : chaque lettre et chaque chiffre a deux tirages. Toutes les fontes de la famille ont les mêmes chasses, le même crénage et les mêmes fonctions : les plaques tombent pile l'une sur l'autre.

## Choisir ses encres

1. **En couleur** : `Vreneli-Regular`. Le trait prend la couleur du texte. L'aplat (rouge) est dans la palette de la fonte.
2. **En plaques** : 2 fontes à empiler, du dessous au dessus : `Vreneli Trait`, `Vreneli Aplat`. Même texte, même taille, même position, une couleur par plaque. Pour les logiciels qui ne lisent pas les fontes en couleur, ou pour choisir chaque encre.
3. **Sur un site** :

```css
@font-face { font-family: "Vreneli"; src: url(Vreneli-Regular.woff2) format("woff2"); }
/* le trait suit color ; dans la palette : 0 = l'aplat */
@font-palette-values --mes-encres { font-family: "Vreneli"; override-colors: 0 #cfa52c; }
h1 { font-family: "Vreneli"; color: #161513; font-palette: --mes-encres; }
```

## Les fonctions

- `calt` : les deux tirages. Une lettre prend son second tirage quand sa dernière apparition, dans les six signes d'avant, était au premier.
- `kern` : le crénage, 32 060 paires de caractères réglées.

Dans un navigateur, un interlettrage (`letter-spacing`) coupe ces fonctions : laisse-le à zéro.

## Fabriquer

```
python3 source/build_all.py
python3 -m pytest source/tests
```

Il faut Python 3 et les modules fontTools, shapely, numpy et brotli (plus uharfbuzz et pytest pour les contrôles). La première fabrication est longue ; les suivantes prennent une minute.

## Les contrôles

- fontbakery `check-universal`, fichier par fichier. La fonte en couleur : 0 erreur, 1 avertissement (le nombre de contours n'est pas celui d'une police ordinaire : c'est le dessin).
- Les plaques : 0 erreur, 1 avertissement pour Vreneli Aplat, 3 pour Vreneli Trait (une ombre n'a pas les proportions d'une lettre).
- Détecteur du dépôt (`outils/negative_creep.py`), sur les deux plaques : 0 fente, 0 écharde.

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite : info@lafleurstudio.ch. Voir `LICENCE.txt`.
