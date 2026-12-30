# Pingu

**Étroite, haute, noire, avec un filet rouge.** Une seule graisse, des coins carrés. Le filet rouge court au milieu du trait, et ne tombe pas pile dans son lit.

**Pingu**, comme Pinguin. Les mots d'exemple suivent la parade des manchots du zoo de Zurich, qui sortent quand il fait moins de 10 °C.

[Page de la police](https://jonlekern.github.io/Fonts/pingu/)

## La recette

**Le noir dessine, le rouge remplit, le papier fait la lumière.** Chaque lettre est décrite trait par trait, puis passée à l'encre : une plaque par couleur, posées un peu de travers, comme en sérigraphie.

- **Étroite et haute.** Une seule graisse, des coins carrés. Le trait est si gras que les blancs intérieurs ne sont que des fentes. Les minuscules sont des **petites capitales**.
- **Le filet rouge.** **Le trait** noir porte un lit creusé en son milieu. **L'aplat**, c'est un filet rouge qui devrait tomber dedans. Il tombe un peu à côté : d'un bord il mord sur le noir, de l'autre il laisse du papier.
- **Des lettres refaites pour elle.** Avec un trait aussi gras, les lettres à plusieurs traits se bouchent. M, W, G et Œ sont redessinées, plus larges, d'un seul fil continu.
- **Deux tirages par lettre.** Le bord de l'encre bave, jamais deux fois pareil. Chaque lettre et chaque chiffre existent en **deux tirages**. Quand une lettre revient dans un mot, elle prend l'autre.
- **Un crénage sur mesure.** Le blanc entre deux lettres est mesuré sur l'encre, bande par bande, puis comparé au blanc entre deux fûts droits. Ce qui paraît trop loin est rapproché, sans que deux encres se touchent. **51 531 paires** réglées.
- **Chiffres et accents.** **319 caractères** : les langues d'Europe en alphabet latin. Les points et les tout petits signes (©, ®, ™) sont trop petits pour porter un filet : ils restent noirs.

## Les fichiers

| Fichier | Quoi |
| --- | --- |
| `fonts/ttf/Pingu-Regular.ttf` | La fonte en couleur (COLR/CPAL) : toutes les plaques dans un seul fichier |
| `fonts/ttf/PinguAplat-Regular.ttf` | La plaque Aplat seule (le rouge) : celle du dessous |
| `fonts/ttf/PinguTrait-Regular.ttf` | La plaque Trait seule (le noir) : celle du dessus |
| `fonts/woff2/` | Les mêmes, pour le web |
| `source/` | Le moteur : les lettres (`baton.py`, `lettres.py`, `pingu.py`, `globi.py`, `vreneli.py`), les plaques (`plaques.py`), le bord de l'encre (`bord.py`), l'espacement et le crénage (`espace.py`), la fabrique (`fabrique.py`), `build_all.py`, `tests/` |

319 caractères, 546 glyphes : chaque lettre et chaque chiffre a deux tirages. Toutes les fontes de la famille ont les mêmes chasses, le même crénage et les mêmes fonctions : les plaques tombent pile l'une sur l'autre.

## Choisir ses encres

1. **En couleur** : `Pingu-Regular`. Le trait prend la couleur du texte. L'aplat (rouge) est dans la palette de la fonte.
2. **En plaques** : 2 fontes à empiler, du dessous au dessus : `Pingu Aplat`, `Pingu Trait`. Même texte, même taille, même position, une couleur par plaque. Pour les logiciels qui ne lisent pas les fontes en couleur, ou pour choisir chaque encre.
3. **Sur un site** :

```css
@font-face { font-family: "Pingu"; src: url(Pingu-Regular.woff2) format("woff2"); }
/* le trait suit color ; dans la palette : 0 = l'aplat */
@font-palette-values --mes-encres { font-family: "Pingu"; override-colors: 0 #ff8a1f; }
h1 { font-family: "Pingu"; color: #0f2a44; font-palette: --mes-encres; }
```

## Les fonctions

- `calt` : les deux tirages. Une lettre prend son second tirage quand sa dernière apparition, dans les six signes d'avant, était au premier.
- `kern` : le crénage, 51 531 paires de caractères réglées.

Dans un navigateur, un interlettrage (`letter-spacing`) coupe ces fonctions : laisse-le à zéro.

## Fabriquer

```
python3 source/build_all.py
python3 -m pytest source/tests
```

Il faut Python 3 et les modules fontTools, shapely, numpy et brotli (plus uharfbuzz et pytest pour les contrôles). La première fabrication est longue ; les suivantes prennent une minute.

## Les contrôles

- fontbakery `check-universal`, fichier par fichier. La fonte en couleur : 0 erreur, 1 avertissement (le nombre de contours n'est pas celui d'une police ordinaire : c'est le dessin).
- Les plaques : les points et les tout petits signes n'ont pas de filet rouge. Une plaque seule a donc des signes vides, et fontbakery les compte en erreur (2 pour Pingu Aplat, 0 pour Pingu Trait). Aucun signe n'est vide sur toutes les plaques.
- Détecteur du dépôt (`outils/negative_creep.py`), sur les deux plaques : 0 fente, 0 écharde.

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite : info@lafleurstudio.ch. Voir `LICENCE.txt`.
