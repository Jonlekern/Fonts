# Waggis

**Une plaque émaillée, imprimée en trois passes.** La plaque noire se pose toute seule sous chaque mot. Les lettres y sont réservées en clair, le rouge tombe dedans, un peu à côté.

**Le Waggis** : la figure la plus connue du carnaval de Bâle, blouse bleue et gros nez. Les mots d'exemple sortent de la Fasnacht.

[Page de la police](https://jonlekern.github.io/Fonts/waggis/)

## La recette

**Le noir dessine, le rouge remplit, le papier fait la lumière.** Chaque lettre est décrite trait par trait, puis passée à l'encre : une plaque par couleur, posées un peu de travers, comme en sérigraphie.

- **Une égyptienne toute fondue.** Empattements épais, angles arrondis, comme de l'encre qui a coulé. Les minuscules sont des **petites capitales**.
- **La plaque se pose toute seule.** Chaque mot a sa plaque noire, avec deux bouts arrondis et deux vis. Tu n'as rien à faire : la plaque commence avant la première lettre et finit après la dernière. Avec l'option **ss01**, elle continue d'un mot à l'autre.
- **Trois couches.** **La plaque** noire. **La lettre**, réservée en clair, un peu plus grosse que le rouge. **L'aplat** rouge, qui tombe dedans, un peu trop haut et trop à gauche.
- **Les accents restent dans la plaque.** Rien ne dépasse. Une lettre accentuée est raccourcie, et son accent se loge au-dessus, dans la hauteur de la capitale.
- **Deux tirages par lettre.** Le bord de l'encre bave, jamais deux fois pareil. Chaque lettre et chaque chiffre existent en **deux tirages**. Quand une lettre revient dans un mot, elle prend l'autre.
- **Un crénage sur mesure.** Dans la plaque, les carreaux se suivent sans trou : chacun passe un peu sous le suivant. Le crénage rapproche les lettres sans jamais ouvrir la plaque. **91 316 paires** réglées, 319 caractères.

## Les fichiers

| Fichier | Quoi |
| --- | --- |
| `fonts/ttf/Waggis-Regular.ttf` | La fonte en couleur (COLR/CPAL) : toutes les plaques dans un seul fichier |
| `fonts/ttf/WaggisPlaque-Regular.ttf` | La plaque Plaque seule (la plaque noire) : celle du dessous |
| `fonts/ttf/WaggisLettre-Regular.ttf` | La plaque Lettre seule (la lettre claire) : celle du milieu |
| `fonts/ttf/WaggisAplat-Regular.ttf` | La plaque Aplat seule (le rouge) : celle du dessus |
| `fonts/woff2/` | Les mêmes, pour le web |
| `source/` | Le moteur : les lettres (`baton.py`, `lettres.py`, `pingu.py`, `globi.py`, `vreneli.py`), les plaques (`plaques.py`), le bord de l'encre (`bord.py`), l'espacement et le crénage (`espace.py`), la fabrique (`fabrique.py`), `build_all.py`, `tests/` |

319 caractères, 551 glyphes : chaque lettre et chaque chiffre a deux tirages. Toutes les fontes de la famille ont les mêmes chasses, le même crénage et les mêmes fonctions : les plaques tombent pile l'une sur l'autre.

## Choisir ses encres

1. **En couleur** : `Waggis-Regular`. La plaque prend la couleur du texte. La lettre (claire) et l'aplat (rouge) sont dans la palette de la fonte. Deux palettes : « Fond clair » et « Fond sombre ».
2. **En plaques** : 3 fontes à empiler, du dessous au dessus : `Waggis Plaque`, `Waggis Lettre`, `Waggis Aplat`. Même texte, même taille, même position, une couleur par plaque. Pour les logiciels qui ne lisent pas les fontes en couleur, ou pour choisir chaque encre.
3. **Sur un site** :

```css
@font-face { font-family: "Waggis"; src: url(Waggis-Regular.woff2) format("woff2"); }
/* la plaque suit color ; dans la palette : 0 = l'aplat, 1 = la lettre (la couleur du fond) */
@font-palette-values --mes-encres { font-family: "Waggis"; override-colors: 0 #e43324, 1 #f4f1ec; }
h1 { font-family: "Waggis"; color: #161513; font-palette: --mes-encres; }
```

## Les fonctions

- `calt` : les deux tirages. Une lettre prend son second tirage quand sa dernière apparition, dans les six signes d'avant, était au premier.
- `calt` : la plaque. Un bout de plaque se pose avant la première lettre de chaque mot et après la dernière.
- `ss01` « Plaque continue » : l'espace devient un morceau de plaque, la plaque ne s'arrête plus entre deux mots.
- `kern` : le crénage, 91 316 paires de caractères réglées.

Dans un navigateur, un interlettrage (`letter-spacing`) coupe ces fonctions : laisse-le à zéro.

## Fabriquer

```
python3 source/build_all.py
python3 -m pytest source/tests
```

Il faut Python 3 et les modules fontTools, shapely, numpy et brotli (plus uharfbuzz et pytest pour les contrôles). La première fabrication est longue ; les suivantes prennent une minute.

## Les contrôles

- fontbakery `check-universal`, fichier par fichier. La fonte en couleur : 0 erreur, 1 avertissement (le nombre de contours n'est pas celui d'une police ordinaire : c'est le dessin).
- Les plaques : les accents tapés seuls n'ont pas de plaque noire, et l'anneau et la virgule souscrite n'ont pas de rouge. Une plaque seule a donc des signes vides, et fontbakery les compte en erreur (1 pour Waggis Plaque, 1 pour Waggis Aplat, 0 pour Waggis Lettre). Aucun signe n'est vide sur toutes les plaques.
- Détecteur du dépôt (`outils/negative_creep.py`), sur les trois plaques : 0 fente, 0 écharde.

## Licence

Usage personnel gratuit. Usage commercial sur autorisation écrite : info@lafleurstudio.ch. Voir `LICENCE.txt`.
